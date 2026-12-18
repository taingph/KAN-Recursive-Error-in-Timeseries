"""Pilot GĐ4 (docs/phase4_method.md). Dùng src/preprocess.py (điền nhân quả, log + min-max, mask, 6 fold), lịch mùa + triều.
  Stage A — lựa chọn thiết kế: L ∈ {7, 15} × mục tiêu {mức, sai phân}; Ridge, MLP, KAN-bspline; đệ quy; 2 seed.
  Stage B — cấu hình đã chọn: phân rã 5 kênh (src/decompose.py) cho Ridge, MLP, KAN-{bspline, rbf, cheb},
            KAN-bspline + phạt độ cong (2 mức λ); Direct MIMO làm mốc; 5 seed đệ quy, 3 seed Direct.
Chọn mô hình/dừng sớm theo MSE ROLLOUT 30 bước trên val (quy trình bắt buộc, GĐ2 mục 3.2).
Usage: uv run --no-project --with pandas --with openpyxl --with numpy --with torch python pilots/p4_pilot.py
         <xlsx> <out-dir> A <fold>             |   ... B <fold> <L> <diff 0/1> <lam1> <lam2>
Mỗi dòng log của một run kết thúc bằng "(Ns)" -> theo dõi: pilots/progress.ps1 -Log <log> -Total <n>
"""
import sys, os, time, copy, numpy as np, pandas as pd, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'src'), HERE]
from preprocess import folds, fold_indices, build, Scaler
from kan_family import KAN, mlp
from decompose import windows_at, decompose, mmse, bias_share, ensemble_split, probe_auc, knn_ratio, sparse_frac
from phase3_evidence import exo

torch.set_num_threads(4)
H = 30
T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)


def fold_data(xlsx, fname, L):
    f = next(f for f in folds(None) if f['name'] == fname); D = build(xlsx, f); X, M, dates = D['X'], D['M'], D['dates']
    tr, va, te, i_tr = fold_indices(dates, f, L, H)
    sc = Scaler(D['cols']).fit(X[:i_tr], M[:i_tr]); Z = sc.transform(X)
    sd = np.array([X[:i_tr][M[:i_tr, j], j].std() for j in range(X.shape[1])])
    return dict(X=X, M=M, Z=Z, sc=sc, sd=sd, CAL=exo(dates, np.arange(len(dates)), 'year+tide'), tr=tr, va=va, te=te, L=L)


def inputs(d, idx): return torch.cat([T(windows_at(d['Z'], idx, d['L'])).flip(1).flatten(1), T(d['CAL'][idx])], 1)


def rec_step(net, diff):
    return lambda w, c: net(torch.cat([w.flip(1).flatten(1), c], 1)) + (w[:, -1] if diff else 0)


def rollout(step, d, idx):
    hat = T(windows_at(d['Z'], idx, d['L'])); P = []
    with torch.no_grad():
        for h in range(H):
            p = step(hat, T(d['CAL'][idx + h])); P.append(p); hat = torch.cat([hat[:, 1:], p[:, None]], 1)
    return torch.stack(P, 1).numpy()


def direct_pred(net, d, idx, diff):
    with torch.no_grad():
        return (net(inputs(d, idx)).view(len(idx), H, -1) + (T(d['Z'][idx - 1])[:, None] if diff else 0)).numpy()


def truth(d, idx):
    j = idx[:, None] + np.arange(H); return d['Z'][j], d['M'][j]


def val_score(d, pred_fn):
    Tt, Mk = truth(d, d['va']); return float(mmse(pred_fn(d['va']) - Tt, Mk).mean())


def train(net, d, kind, diff, lam=0.0, reg='curvature', lr=3e-3, wd=1e-4, max_ep=4000, every=10, patience=40):
    tr = d['tr']; A = inputs(d, tr)
    if kind == 'rec': Y, Mk, base = T(d['Z'][tr]), T(d['M'][tr]), (T(d['Z'][tr - 1]) if diff else 0)
    else:
        Yn, Mn = truth(d, tr); Y, Mk = T(Yn).flatten(1), T(Mn).flatten(1)
        base = T(d['Z'][tr - 1]).repeat(1, H) if diff else 0
    pred = (lambda idx: rollout(rec_step(net, diff), d, idx)) if kind == 'rec' else (lambda idx: direct_pred(net, d, idx, diff))
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=wd); best, state, bad, ep = 1e9, None, 0, 0
    va = d['va']; A1, Y1, M1 = inputs(d, va), T(d['Z'][va]), T(d['M'][va]); b1 = T(d['Z'][va - 1]) if diff else 0
    best1, state1, bad1 = 1e9, None, 0  # checkpoint tốt nhất theo MSE 1 bước val (chỉ để so sánh tiêu chí chọn, mô hình 'rec')
    for ep in range(max_ep):
        net.train(); opt.zero_grad()
        loss = (((net(A) + base - Y) ** 2) * Mk).sum() / Mk.sum()
        if lam: loss = loss + lam * getattr(net, reg)()
        loss.backward(); opt.step()
        if ep % every == 0:
            net.eval(); v = val_score(d, pred)
            if kind == 'rec':
                with torch.no_grad(): v1 = ((((net(A1) + b1 - Y1) ** 2) * M1).sum() / M1.sum()).item()
                if v1 < best1 - 1e-6: best1, state1, bad1 = v1, {k: x.clone() for k, x in net.state_dict().items()}, 0
                else: bad1 += 1
            else: bad1 = patience + 1
            if v < best - 1e-6: best, state, bad = v, {k: x.clone() for k, x in net.state_dict().items()}, 0
            else: bad += 1
            if bad > patience and bad1 > patience: break  # dừng khi cả hai tiêu chí đã hết kiên nhẫn
    net.load_state_dict(state); net.eval(); net.state1 = state1; return best, ep


class Ridge(torch.nn.Module):
    """Ridge theo từng cột đầu ra, chỉ học trên mục tiêu quan sát; λ chọn theo MSE rollout val."""
    def __init__(s, W): super().__init__(); s.W = T(W)
    def forward(s, x): return x @ s.W[:-1] + s.W[-1]


def fit_ridge(d, kind, diff, lams=(1e-2, 1e-1, 1, 10, 100)):
    tr = d['tr']; A = np.c_[inputs(d, tr).numpy(), np.ones(len(tr))]
    if kind == 'rec': Y, Mk = d['Z'][tr] - (d['Z'][tr - 1] if diff else 0), d['M'][tr]
    else:
        Yn, Mn = truth(d, tr); Y = (Yn - (d['Z'][tr - 1][:, None] if diff else 0)).reshape(len(tr), -1); Mk = Mn.reshape(len(tr), -1)
    best = None
    for lam in lams:
        W = np.stack([np.linalg.solve(A[Mk[:, j]].T @ A[Mk[:, j]] + lam * np.eye(A.shape[1]), A[Mk[:, j]].T @ Y[Mk[:, j], j])
                      for j in range(Y.shape[1])], 1)
        net = Ridge(W)
        v = val_score(d, (lambda idx: rollout(rec_step(net, diff), d, idx)) if kind == 'rec' else (lambda idx: direct_pred(net, d, idx, diff)))
        if best is None or v < best[0]: best = (v, net)
    return best[1], best[0]


def rmse_orig(d, Pz, idx):
    """RMSE theo std-train của giá trị gốc, chỉ trên ô quan sát, trung bình các biến (quy ước GĐ3) -> (H,)."""
    n, m = len(idx), Pz.shape[-1]; j = idx[:, None] + np.arange(H)
    P = d['sc'].inverse(Pz.reshape(-1, m)).reshape(n, H, m)
    return np.sqrt(np.nanmean(np.where(d['M'][j], ((P - d['X'][j]) / d['sd']) ** 2, np.nan), 0)).mean(1)


def make(name, i, o):
    if name == 'MLP': return mlp(i, 64, o)
    basis = name.split('-')[1]
    return KAN(i, 8, o, basis, G={'bspline': 5, 'bspline_tanh': 5, 'rbf': 8, 'cheb': 7}[basis])  # cùng 8 hàm basis/cạnh


def stage_a(xlsx, out, fold):
    rows = []; t0 = time.time()
    for L in [7, 15]:
        d = fold_data(xlsx, fold, L); te = d['te']; m = d['Z'].shape[1]; i = L * m + d['CAL'].shape[1]
        rows.append(dict(fold=fold, L=L, diff=-1, model='Persistence', seed=-1,
                         **{f'h{h + 1}': v for h, v in enumerate(rmse_orig(d, np.repeat(d['Z'][te - 1][:, None], H, 1), te))}))
        for diff in [0, 1]:
            net, v = fit_ridge(d, 'rec', diff)
            rows.append(dict(fold=fold, L=L, diff=diff, model='Ridge', seed=-1, val_roll=v,
                             **{f'h{h + 1}': x for h, x in enumerate(rmse_orig(d, rollout(rec_step(net, diff), d, te), te))}))
            for name in ['MLP', 'KAN-bspline']:
                for seed in [0, 1]:
                    torch.manual_seed(seed); net = make(name, i, m); v, ep = train(net, d, 'rec', diff)
                    r = rmse_orig(d, rollout(rec_step(net, diff), d, te), te)
                    curv = net.curvature().item() if name != 'MLP' else np.nan
                    rows.append(dict(fold=fold, L=L, diff=diff, model=name, seed=seed, val_roll=v, epochs=ep, curv=curv,
                                     params=sum(p.numel() for p in net.parameters()), **{f'h{h + 1}': x for h, x in enumerate(r)}))
                    print(f'A {fold} L={L} diff={diff} {name} s{seed} val={v:.4f} h1={r[0]:.3f} h14={r[13]:.3f} h30={r[29]:.3f} '
                          f'ep={ep} curv={curv:.3g}  ({time.time() - t0:.0f}s)', flush=True)
            pd.DataFrame(rows).to_csv(f'{out}/p4A_{fold}.csv', index=False)
    print('done', round(time.time() - t0))


def stage_b(xlsx, out, fold, L, diff, lams, only_pen=False, reg='curvature', label=''):
    """only_pen: chỉ chạy nhánh KAN-bspline+phạt (stage P), ghi p4P{label}_*. reg: 'curvature' (tag +pen) hoặc 'l15' (LipKAN, tag +l15_)."""
    d = fold_data(xlsx, fold, L); te = d['te']; m = d['Z'].shape[1]; i = L * m + d['CAL'].shape[1]; t0 = time.time()
    Tt, Mk = truth(d, te); Wtr = windows_at(d['Z'], d['tr'], L)
    rows, ood, ens, cf = [], [], [], []; P_rec, P_dir, EPS, STEP = {}, {}, {}, {}
    specs = [('Ridge', 'rec', 0, [-1])] + [(n, 'rec', 0, range(5)) for n in ['MLP', 'KAN-bspline', 'KAN-rbf', 'KAN-cheb']] + \
            [('KAN-bspline', 'rec', lam, range(5)) for lam in lams] + \
            [('Ridge', 'dir', 0, [-1])] + [(n, 'dir', 0, range(3)) for n in ['MLP', 'KAN-bspline', 'KAN-rbf', 'KAN-cheb']]
    pre = 'p4B'
    if only_pen: specs, pre = [('KAN-bspline', 'rec', lam, range(5)) for lam in lams], 'p4P' + label
    for name, kind, lam, seeds in specs:
        tag = name + ((f'+pen{lam:g}' if reg == 'curvature' else f'+l15_{lam:g}') if lam else '')
        for seed in seeds:
            if name == 'Ridge': net, v = fit_ridge(d, kind, diff); ep = 0
            else:
                torch.manual_seed(seed); net = make(name, i, m if kind == 'rec' else m * H); v, ep = train(net, d, kind, diff, lam, reg)
            curv = net.curvature().item() if name.startswith('KAN') else np.nan
            base = dict(fold=fold, L=L, diff=diff, model=tag, strategy=kind, seed=seed, val_roll=v, epochs=ep, curv=curv,
                        params=sum(p.numel() for p in net.parameters()))
            if kind == 'dir':
                P = direct_pred(net, d, te, diff); P_dir.setdefault(tag, []).append(P)
                rows += [dict(base, h=h + 1, rmse=r, mse_e=e) for h, (r, e) in enumerate(zip(rmse_orig(d, P, te), mmse(P - Tt, Mk)))]
            else:
                # checkpoint chọn theo rollout (chuẩn) và, với mô hình gốc, checkpoint chọn theo MSE 1 bước để so tiêu chí chọn
                ckpts = [(tag, None)] + ([(tag + '@1step', net.state1)] if name in ('MLP', 'KAN-bspline') and not lam else [])
                for tg, st in ckpts:
                    if st is not None: net = copy.deepcopy(net); net.load_state_dict(st); net.eval()  # STEP giữ bản rollout
                    step = rec_step(net, diff); r = decompose(step, d['Z'], d['CAL'], te, L, H)
                    P = r['e'] + Tt; P_rec.setdefault(tg, []).append(P)
                    if st is None: EPS[(tg, seed)] = r['eps']; STEP[(tg, seed)] = step
                    cols = {f'mse_{k}': mmse(r[k], Mk) for k in ['e', 'eps', 'odd', 'even', 'jd', 'elin']}
                    cols.update({f'bias_{k}': bias_share(r[k], Mk) for k in ['e', 'eps', 'even']})
                    b = dict(base, model=tg, curv=net.curvature().item() if name.startswith('KAN') else np.nan)
                    rows += [dict(b, h=h + 1, rmse=x, **{k: c[h] for k, c in cols.items()}) for h, x in enumerate(rmse_orig(d, P, te))]
                    for hk, S in r['states'].items():
                        A = windows_at(d['Z'], te + hk, L)
                        ood.append(dict(fold=fold, model=tg, seed=seed, h=hk, probe_auc=probe_auc(A, S), knn_ratio=knn_ratio(Wtr, A, S),
                                        sparse_true=sparse_frac(Wtr, A), sparse_roll=sparse_frac(Wtr, S)))
            print(f'B {fold} {kind} {tag} s{seed} val={v:.4f} rmse h1={rows[-H]["rmse"]:.3f} h14={rows[-H + 13]["rmse"]:.3f} '
                  f'h30={rows[-1]["rmse"]:.3f} ep={ep}  ({time.time() - t0:.0f}s)', flush=True)
        pd.DataFrame(rows).to_csv(f'{out}/{pre}_{fold}.csv', index=False); pd.DataFrame(ood).to_csv(f'{out}/{pre}_ood_{fold}.csv', index=False)
    # kênh 4: tách MSE trung bình seed = MSE(trung bình seed) + phương sai giữa seed
    for kind, PP in [('rec', P_rec), ('dir', P_dir)]:
        for tag, Ps in PP.items():
            if len(Ps) < 2: continue
            a, b, ev = ensemble_split(np.stack(Ps), Tt, Mk)
            ens += [dict(fold=fold, model=tag, strategy=kind, h=h + 1, mse_mean=a[h], mse_of_mean=b[h], ev=ev[h]) for h in range(H)]
    if only_pen:
        pd.DataFrame(ens).to_csv(f'{out}/{pre}_ens_{fold}.csv', index=False); print('done', round(time.time() - t0)); return
    # phản thực tế: lan truyền tuyến tính của mô hình A với sai số 1 bước của mô hình B (cùng seed)
    for a_, b_ in [('KAN-bspline', 'MLP'), ('MLP', 'KAN-bspline'), ('KAN-bspline', 'KAN-bspline'), ('MLP', 'MLP')]:
        for seed in range(5):
            r = decompose(STEP[(a_, seed)], d['Z'], d['CAL'], te, L, H, eps_override=EPS[(b_, seed)], keep=())
            cf += [dict(fold=fold, prop=a_, eps_of=b_, seed=seed, h=h + 1, mse_elin=x) for h, x in enumerate(mmse(r['elin'], Mk))]
    pd.DataFrame(ens).to_csv(f'{out}/p4B_ens_{fold}.csv', index=False); pd.DataFrame(cf).to_csv(f'{out}/p4B_cf_{fold}.csv', index=False)
    print('done', round(time.time() - t0))


if __name__ == '__main__':
    a = sys.argv
    if a[3] == 'A': stage_a(a[1], a[2], a[4])
    elif a[3] == 'P':  # ... P <fold> <L> <diff> <curvature|l15> <label> <lam...>
        stage_b(a[1], a[2], a[4], int(a[5]), int(a[6]), [float(x) for x in a[9:]], only_pen=True, reg=a[7], label=a[8])
    else: stage_b(a[1], a[2], a[4], int(a[5]), int(a[6]), [float(x) for x in a[7:9]])
