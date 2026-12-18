"""Pilot GĐ5 (docs/phase5_experiment_design.md): khả thi + thời gian chạy + độ mạnh kiểm định. Dùng lại p4_pilot.
  C <xlsx> <out>                 — baseline tất định trên 6 fold: Persistence, seasonal-naive (triều p=15, năm p=365),
                                   Persistence+lịch, VAR(p) OLS (p chọn theo rollout val), Ridge đệ quy/MIMO.  (~vài phút)
  T <xlsx> <out> <fold> <seed..> — mỗi phương pháp 1 lần huấn luyện / seed: đo thời gian, h1/h14/h30, lưu loss theo gốc (npz)
                                   để tính DM; in DM-HLN cho các cặp chính.
Cấu hình chuẩn GĐ4: sai phân, L = 15, lịch mùa + triều, dừng sớm theo MSE rollout 30 bước val.
Usage: uv run --no-project --with pandas --with openpyxl --with numpy --with torch --with scipy python pilots/p5_pilot.py ...
Theo dõi: pilots/progress.ps1 -Log <log> -Total <số run>
"""
import sys, os, time, copy, types, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'src'), HERE]
from p4_pilot import H, T, fold_data, inputs, rec_step, rollout, direct_pred, truth, val_score, fit_ridge, rmse_orig, make
from decompose import windows_at
from preprocess import folds

L0 = 15


class GRUNet(nn.Module):
    """GRU 1 bước trên cửa sổ L ngày (cũ -> mới) + lịch của ngày dự báo ở đầu ra. Cùng giao diện F(s, c) để phân rã được."""
    def __init__(s, L, m, c, hid=56):
        super().__init__(); s.L, s.m = L, m; s.gru = nn.GRU(m, hid, batch_first=True); s.head = nn.Linear(hid + c, m)
    def forward(s, x):
        w = x[:, :s.L * s.m].reshape(-1, s.L, s.m).flip(1); _, h = s.gru(w)
        return s.head(torch.cat([h[0], x[:, s.L * s.m:]], 1))


def fit(net, d, loss_fn, lr=3e-3, wd=1e-4, max_ep=4000, every=10, patience=40):
    """Vòng huấn luyện chung: full-batch Adam (weight_decay = L2 coupled ≡ + wd/2·‖θ‖²), dừng sớm theo MSE rollout val."""
    pred = lambda idx: rollout(rec_step(net, 1), d, idx)
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=wd); best, state, bad = 1e9, None, 0
    for ep in range(max_ep):
        net.train(); opt.zero_grad(); loss_fn(net, ep).backward(); opt.step()
        if ep % every == 0:
            net.eval(); v = val_score(d, pred)
            if v < best - 1e-6: best, state, bad = v, copy.deepcopy(net.state_dict()), 0
            else: bad += 1
            if bad > patience: break
    net.load_state_dict(state); net.eval(); return best, ep


def one_step(A, Y, Mk, base, lam=0., reg='curvature'):
    def f(net, ep):
        l = (((net(A) + base - Y) ** 2) * Mk).sum() / Mk.sum()
        return l + lam * getattr(net, reg)() if lam else l
    return f


def one_step_d(d, **kw):
    tr = d['tr']; return one_step(inputs(d, tr), T(d['Z'][tr]), T(d['M'][tr]), T(d['Z'][tr - 1]), **kw)


def k_step(d, K, tf=lambda ep: 0.):
    """Rollout loss (tf ≡ 0) hoặc scheduled sampling: ở mỗi bước, đầu vào bước sau = giá trị thật với xác suất tf(ep)
    (Bernoulli theo từng mẫu, từng bước — biến thể 'P' của Teutsch & Mäder 2022), ngược lại = dự báo (giữ gradient)."""
    tr = d['tr']; W0 = T(windows_at(d['Z'], tr, d['L'])); j = tr[:, None] + np.arange(K)
    Zt, Mk, C = T(d['Z'][j]), T(d['M'][j]), T(d['CAL'][j])
    def f(net, ep):
        step, w, l, p = rec_step(net, 1), W0, 0., tf(ep)
        for k in range(K):
            y = step(w, C[:, k]); l = l + (((y - Zt[:, k]) ** 2) * Mk[:, k]).sum() / Mk[:, k].sum()
            nxt = torch.where(torch.rand(len(y), 1) < p, Zt[:, k], y) if p > 0 else y
            w = torch.cat([w[:, 1:], nxt[:, None]], 1)
        return l / K
    return f


def noisy_step(d, sig):
    """Thêm nhiễu Gauss N(0, sig²) vào cửa sổ đầu vào khi học 1 bước (mô phỏng đầu vào là dự báo có sai số); lịch không nhiễu.
    Mục tiêu vẫn là mức thật ngày kế tiếp, nên mạng phải học cả cách sửa nhiễu ở ngày gần nhất."""
    tr = d['tr']; A, Y, Mk, B = inputs(d, tr), T(d['Z'][tr]), T(d['M'][tr]), T(d['Z'][tr - 1]); m = Y.shape[1]; Lm = d['L'] * m
    def f(net, ep):
        e = torch.randn(len(A), Lm) * sig  # cột 0..m-1 của A là ngày gần nhất (cửa sổ đã lật)
        return (((net(torch.cat([A[:, :Lm] + e, A[:, Lm:]], 1)) + B + e[:, :m] - Y) ** 2) * Mk).sum() / Mk.sum()
    return f


def dropkan(net, p):
    """Dropout theo cạnh cho KAN (kiểu DropKAN): tắt ngẫu nhiên từng hàm cạnh φ_oi khi học, chia (1−p); tắt khi eval."""
    def fwd(s, x):
        e = F.silu(x).unsqueeze(-2) * s.base.weight + torch.einsum('...ij,oij->...oi', s.phi(x), s.coef)
        if s.training: e = e * (torch.rand_like(e) > p) / (1 - p)
        return e.sum(-1)
    for l in (net.l1, net.l2): l.forward = types.MethodType(fwd, l)
    return net


def dad(net, d, K=14, N=3, seed=0):
    """DaD (Venkatraman et al. 2015): F0 = 1 bước; mỗi vòng rollout F_{n-1} K bước từ mọi gốc train, gộp cặp (ŝ_k, x_{t+k}),
    huấn luyện tiếp (warm start); chọn F_n theo rollout val. Rút gọn chi phí: mỗi vòng chỉ lấy ngẫu nhiên |tr| cặp mới."""
    tr = d['tr']; rng = np.random.default_rng(seed)
    A, Y, Mk, B = [inputs(d, tr)], [T(d['Z'][tr])], [T(d['M'][tr])], [T(d['Z'][tr - 1])]
    v, ep = fit(net, d, one_step(A[0], Y[0], Mk[0], B[0])); best = (v, copy.deepcopy(net.state_dict())); eps = ep
    for n in range(N):
        hat = T(windows_at(d['Z'], tr, d['L'])); a, y, mk, b = [], [], [], []
        with torch.no_grad():
            for k in range(K):
                if k:
                    a.append(torch.cat([hat.flip(1).flatten(1), T(d['CAL'][tr + k])], 1)); y.append(T(d['Z'][tr + k]))
                    mk.append(T(d['M'][tr + k])); b.append(hat[:, -1])
                p = rec_step(net, 1)(hat, T(d['CAL'][tr + k])); hat = torch.cat([hat[:, 1:], p[:, None]], 1)
        pick = torch.tensor(rng.choice((K - 1) * len(tr), len(tr), replace=False))
        for lst, new in zip([A, Y, Mk, B], [a, y, mk, b]): lst.append(torch.cat(new)[pick])
        v, ep = fit(net, d, one_step(torch.cat(A), torch.cat(Y), torch.cat(Mk), torch.cat(B))); eps += ep
        if v < best[0]: best = (v, copy.deepcopy(net.state_dict()))
    net.load_state_dict(best[1]); return best[0], eps


def loss_orig(d, P, idx):
    """Loss theo gốc cho DM: bình phương sai số theo std-train của giá trị gốc, TB các biến trên ô quan sát -> (n, H)."""
    n, m = len(idx), P.shape[-1]; j = idx[:, None] + np.arange(H)
    X = d['sc'].inverse(P.reshape(-1, m)).reshape(n, H, m)
    return np.nanmean(np.where(d['M'][j], ((X - d['X'][j]) / d['sd']) ** 2, np.nan), 2)


def dm_hln(dl, h):
    """Diebold–Mariano với hiệu chỉnh Harvey–Leybourne–Newbold (1997). dl: chuỗi chênh lệch loss theo gốc liên tiếp.
    Phương sai dài hạn Newey–West (Bartlett), băng thông h (gốc chồng lấn ít nhất h−1 ngày). Trả (t, p hai phía)."""
    dl = dl[~np.isnan(dl)]; n = len(dl); u = dl - dl.mean()
    lrv = u @ u / n + 2 * sum((1 - k / (h + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, h + 1))
    t = dl.mean() / np.sqrt(lrv / n) * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return t, 2 * stats.t.sf(abs(t), n - 1)


def methods(i, m):
    """(tên, hàm tạo mạng, hàm huấn luyện(net, d, seed) -> (val, epochs))"""
    K = lambda n: lambda: make(n, i, m)
    std = lambda **kw: (lambda net, d, s: fit(net, d, one_step_d(d, **kw)))
    wd = lambda w: (lambda net, d, s: fit(net, d, one_step_d(d), wd=w))
    seq = lambda Kk, tf=lambda ep: 0.: (lambda net, d, s: fit(net, d, k_step(d, Kk, tf)))
    return [('MLP', K('MLP'), std()), ('MLP+wd1e-2', K('MLP'), wd(1e-2)),
            ('GRU', lambda: GRUNet(L0, m, i - L0 * m), std()),
            ('KAN-bspline', K('KAN-bspline'), std()), ('KAN-bspline_tanh', K('KAN-bspline_tanh'), std()),
            ('KAN+curv10', K('KAN-bspline'), std(lam=10.)), ('KAN+wd1e-2', K('KAN-bspline'), wd(1e-2)),
            ('KAN+wd1e-1', K('KAN-bspline'), wd(1e-1)),
            ('KAN+roll7', K('KAN-bspline'), seq(7)), ('KAN+roll14', K('KAN-bspline'), seq(14)),
            ('KAN+ss14', K('KAN-bspline'), seq(14, lambda ep: min(1., ep / 1000))),  # CL-ITF-P: tỷ lệ teacher forcing tăng 0 -> 1
            ('KAN+dad14', K('KAN-bspline'), lambda net, d, s: dad(net, d, 14, 3, s)),
            ('KAN+curv10+roll7', K('KAN-bspline'), lambda net, d, s: fit(net, d, lambda n_, e: k_step(d, 7)(n_, e) + 10 * n_.curvature())),
            ('KAN+noise0.05', K('KAN-bspline'), lambda net, d, s: fit(net, d, noisy_step(d, 0.05))),
            ('KAN+noise0.15', K('KAN-bspline'), lambda net, d, s: fit(net, d, noisy_step(d, 0.15))),
            ('KAN+drop0.1', lambda: dropkan(make('KAN-bspline', i, m), 0.1), std()),
            ('KAN+drop0.3', lambda: dropkan(make('KAN-bspline', i, m), 0.3), std())]


def stage_t(xlsx, out, fold, seeds, only=None, pre='p5T'):
    d = fold_data(xlsx, fold, L0); te = d['te']; m = d['Z'].shape[1]; i = L0 * m + d['CAL'].shape[1]; t0 = time.time()
    rows, LOSS = [], {}
    Pp = np.repeat(d['Z'][te - 1][:, None], H, 1); LOSS['Persistence'] = loss_orig(d, Pp, te)
    net, v = fit_ridge(d, 'rec', 1); LOSS['Ridge'] = loss_orig(d, rollout(rec_step(net, 1), d, te), te)
    for seed in seeds:
        for name, mk, tr_fn in [x for x in methods(i, m) if not only or any(x[0].startswith(o) for o in only)]:
            torch.manual_seed(seed); net = mk(); t1 = time.time(); v, ep = tr_fn(net, d, seed); dt = time.time() - t1
            P = rollout(rec_step(net, 1), d, te); r = rmse_orig(d, P, te); LOSS[f'{name}/s{seed}'] = loss_orig(d, P, te)
            curv = net.curvature().item() if hasattr(net, 'curvature') else np.nan
            rows.append(dict(fold=fold, model=name, seed=seed, val_roll=v, epochs=ep, sec=dt, sec_per_ep=dt / (ep + 1), curv=curv,
                             params=sum(p.numel() for p in net.parameters()), **{f'h{h + 1}': x for h, x in enumerate(r)}))
            print(f'T {fold} {name} s{seed} val={v:.4f} h1={r[0]:.3f} h14={r[13]:.3f} h30={r[29]:.3f} h1-30={r.mean():.3f} '
                  f'ep={ep} train={dt:.0f}s  ({time.time() - t0:.0f}s)', flush=True)
            pd.DataFrame(rows).to_csv(f'{out}/{pre}_{fold}.csv', index=False)
            np.savez_compressed(f'{out}/{pre}_loss_{fold}.npz', **{k.replace('/', '__'): x for k, x in LOSS.items()})
    print('done', round(time.time() - t0))


def stage_c(xlsx, out):
    """Baseline tất định, 6 fold. VAR(p): OLS (λ = 1e-6) trên sai phân + lịch (VARX), p chọn theo rollout val."""
    rows = []; t0 = time.time()
    for f in folds(None):
        d = fold_data(xlsx, f['name'], L0); te = d['te']; Z = d['Z']; tr_end = d['tr'].max() + H
        add = lambda name, P, **kw: rows.append(dict(fold=f['name'], model=name, **kw, **{f'h{h + 1}': x for h, x in enumerate(rmse_orig(d, P, te))}))
        add('Persistence', np.repeat(Z[te - 1][:, None], H, 1))
        for p in [15, 365]:  # seasonal-naive: x̂[t+j] = x[t+j − p·⌈(j+1)/p⌉]
            add(f'SNaive{p}', Z[te[:, None] + np.arange(H) - p * ((np.arange(H) // p) + 1)])
        # Persistence + lịch: x̂[t+j] = x[t−1] + s(t+j) − s(t−1), s = hồi quy mức (Z) theo 6 đặc trưng lịch trên ô quan sát train
        C1 = np.c_[d['CAL'], np.ones(len(Z))]; S = np.zeros_like(Z)
        for c in range(Z.shape[1]):
            ok = d['M'][:tr_end, c]; b = np.linalg.lstsq(C1[:tr_end][ok], Z[:tr_end][ok, c], rcond=None)[0]; S[:, c] = C1 @ b
        add('Persistence+lich', Z[te - 1][:, None] + S[te[:, None] + np.arange(H)] - S[te - 1][:, None])
        var = []
        for p in [1, 2, 3, 5, 7, 10, 15]:
            dp = fold_data(xlsx, f['name'], p); net, v = fit_ridge(dp, 'rec', 1, lams=(1e-6,)); var.append((v, p, net, dp))
        v, p, net, dp = min(var, key=lambda x: x[0]); add('VAR-OLS', rollout(rec_step(net, 1), dp, te), p=p, val_roll=v)
        net, v = fit_ridge(d, 'rec', 1); add('Ridge', rollout(rec_step(net, 1), d, te), val_roll=v)
        net, v = fit_ridge(d, 'dir', 1); add('Ridge-MIMO', direct_pred(net, d, te, 1), val_roll=v)
        print(f['name'], f'({time.time() - t0:.0f}s)', flush=True)
    R = pd.DataFrame(rows); R.to_csv(f'{out}/p5C.csv', index=False); hc = [f'h{h}' for h in range(1, H + 1)]
    R['h1-30'] = R[hc].mean(1); print(R.groupby('model')[['h1', 'h7', 'h14', 'h30', 'h1-30']].mean().round(3).sort_values('h1-30').to_string())
    print(R.pivot(index='model', columns='fold', values='h1-30').round(3).to_string()); print(R[R.model == 'VAR-OLS'][['fold', 'p']].to_string())


if __name__ == '__main__':
    torch.set_num_threads(4); a = sys.argv
    if a[1] == 'C': stage_c(a[2], a[3])
    elif a[1] == 'N': stage_t(a[2], a[3], a[4], [int(a[5])], only=a[6].split(','), pre='p5N')  # N <xlsx> <out> <fold> <seed> <tiền tố tên,...>
    else: stage_t(a[2], a[3], a[4], [int(s) for s in a[5:]])
