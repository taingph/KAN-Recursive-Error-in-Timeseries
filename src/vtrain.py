"""Huấn luyện S mạng cùng kiến trúc trong MỘT tensor (torch.func.vmap) — GĐ6, docs/phase6_plan_risks.md mục 2.
Tương đương toán học với S lần `fit` độc lập của pilots/p5_pilot.py:
  - Adam là phép toán theo từng phần tử, loss tổng = Σ_s loss_s nên gradient của mỗi mô hình không trộn với mô hình khác;
  - weight decay coupled của Adam (grad += wd·θ) ≡ cộng (wd/2)·‖θ‖² vào loss, nên wd (và λ phạt) được khác nhau theo mô hình;
  - dừng sớm theo MSE rollout 30 bước val, kiên nhẫn tính riêng từng mô hình; mô hình đã dừng vẫn được tính tiếp
    (lãng phí, không ảnh hưởng kết quả vì checkpoint của nó bị khóa).
Sau khi huấn luyện, `unstack` nạp checkpoint tốt nhất vào từng mạng riêng, rồi đánh giá bằng mã một mô hình có sẵn
(rollout, decompose, rmse_orig) — phần đánh giá không bị viết lại.
Self-check: uv run --no-project --with pandas --with openpyxl --with numpy --with torch --with scipy python src/vtrain.py <xlsx>
"""
import copy, numpy as np, torch, torch.nn as nn
from torch.func import stack_module_state, functional_call, vmap


class _Call(nn.Module):
    """Bọc mạng để functional_call gọi được cả forward lẫn hàm phạt (curvature, l15)."""
    def __init__(s, net): super().__init__(); s.net = net
    def forward(s, x, what='f'): return s.net(x) if what == 'f' else getattr(s.net, what)()


class Stack:
    def __init__(s, nets):
        mods = [_Call(n) for n in nets]; p, b = stack_module_state(mods)
        s.p = {k: v.detach().clone().requires_grad_() for k, v in p.items()}; s.b = b
        s.base = copy.deepcopy(mods[0]).to('meta'); s.S = len(nets)

    def f(s, x, per_model=False):
        """x (n, i) dùng chung, hoặc (S, n, i) riêng từng mô hình -> (S, n, o)."""
        g = lambda p, b, x: functional_call(s.base, (p, b), (x,))
        return vmap(g, in_dims=(0, 0, 0 if per_model else None), randomness='different')(s.p, s.b, x)

    def reg(s, what):
        return vmap(lambda p, b: functional_call(s.base, (p, b), (None, what)), randomness='different')(s.p, s.b)

    def step(s, w, c):
        """Bước đệ quy (mục tiêu sai phân): w (S, n, L, m) cũ -> mới, c (n, k) -> (S, n, m). Cùng quy ước với p4_pilot.rec_step."""
        x = torch.cat([w.flip(2).flatten(2), c.expand(s.S, -1, -1)], 2)
        return s.f(x, per_model=True) + w[:, :, -1]

    def unstack(s, nets, state):
        for j, n in enumerate(nets):
            n.load_state_dict({k[4:]: v[j].detach().clone() for k, v in {**state, **s.b}.items()}); n.eval()
        return nets


def vfit(st, loss_fn, val_fn, wd, lr=3e-3, max_ep=4000, every=10, patience=40, steps=1):
    """loss_fn(st, ep) -> (S,), val_fn(st) -> (S,) không grad. wd: (S,) tensor. steps: số bước Adam mỗi epoch (mini-batch).
    Trả (best (S,), epoch dừng (S,), state). Cờ train/eval (dropout) nằm trên st.base."""
    S = st.S; opt = torch.optim.Adam(list(st.p.values()), lr=lr); dev = wd.device
    best = torch.full((S,), float('inf'), device=dev); bad = torch.zeros(S, dtype=torch.long, device=dev)
    stop = torch.full((S,), -1, device=dev); active = torch.ones(S, dtype=torch.bool, device=dev)
    state = {k: v.detach().clone() for k, v in st.p.items()}
    for ep in range(max_ep):
        st.base.train()
        for _ in range(steps):
            opt.zero_grad(); l = loss_fn(st, ep) + wd / 2 * sum(v.pow(2).flatten(1).sum(1) for v in st.p.values())
            l.sum().backward(); opt.step()
        if ep % every == 0:
            st.base.eval()
            with torch.no_grad(): v = val_fn(st)
            imp = active & (v < best - 1e-6)
            best = torch.where(imp, v, best); bad = torch.where(imp, 0, bad + active.long())
            for k in state: state[k][imp] = st.p[k].detach()[imp]
            done = active & (bad > patience); stop[done] = ep; active &= ~done
            if not active.any(): break
    stop[active] = ep
    return best, stop, state


# ---- loss / val dựng sẵn, cùng định nghĩa với p5_pilot (one_step, k_step) và p4_pilot (val_score) ----
def one_step(A, Y, Mk, B, lam=None, reg='curvature', w=None, bs=None):
    """Loss 1 bước (hoặc MIMO). lam (S,): hệ số phạt theo mô hình. w (S, n): trọng số gốc train theo mô hình (block bootstrap, A8).
    bs: mini-batch (A6) — mỗi lần gọi lấy lô kế tiếp của một hoán vị chung cho cả stack; vfit(steps=⌈n/bs⌉)."""
    S_ = dict(perm=None, pos=len(A))
    def f(st, ep):
        a, y, mk, b, ww = A, Y, Mk, B, w
        if bs:
            if S_['pos'] >= len(A): S_['perm'], S_['pos'] = torch.randperm(len(A), device=A.device), 0
            j = S_['perm'][S_['pos']:S_['pos'] + bs]; S_['pos'] += bs; a, y, mk, b = A[j], Y[j], Mk[j], B[j]
            ww = None if w is None else w[:, j]
        se = ((st.f(a) + b - y) ** 2) * mk
        l = se.sum((1, 2)) / mk.sum() if ww is None else (se * ww[:, :, None]).sum((1, 2)) / (mk * ww[:, :, None]).sum((1, 2))
        return l + lam * st.reg(reg) if lam is not None else l
    return f


def k_step(W0, Zt, Mk, C, K):
    """Rollout loss (tf ≡ 0): unroll K bước từ cửa sổ thật; TB qua K bước của MSE trên ô quan sát. W0 (n,L,m); Zt, Mk (n,K,m)."""
    def f(st, ep):
        w, l = W0.expand(st.S, -1, -1, -1), 0.
        for k in range(K):
            y = st.step(w, C[:, k]); l = l + (((y - Zt[:, k]) ** 2) * Mk[:, k]).sum((1, 2)) / Mk[:, k].sum()
            w = torch.cat([w[:, :, 1:], y[:, :, None]], 2)
        return l / K
    return f


def rollout_val(W0, C, Tt, Mk, H=30):
    """MSE rollout H bước trên val (thang Z, ô quan sát) cho từng mô hình. W0 (n,L,m); C (n,H,k); Tt, Mk (n,H,m)."""
    def f(st):
        w, se = W0.expand(st.S, -1, -1, -1), 0.
        for h in range(H):
            y = st.step(w, C[:, h]); se = se + (((y - Tt[:, h]) ** 2) * Mk[:, h]).sum((1, 2))
            w = torch.cat([w[:, :, 1:], y[:, :, None]], 2)
        return se / Mk.sum()
    return f


def direct_val(A, B, Tt, Mk):
    """MIMO: đầu ra (n, H·m) + mức cuối. A (n,i); B (n,m); Tt, Mk (n,H,m)."""
    def f(st):
        P = st.f(A).view(st.S, len(A), Tt.shape[1], -1) + B[:, None]
        return (((P - Tt) ** 2) * Mk).sum((1, 2, 3)) / Mk.sum()
    return f


def _self_check(xlsx):
    """vfit trên 3 seed (wd khác nhau, có phạt độ cong) phải khớp 3 lần fit độc lập của p5_pilot (val, epoch, dự báo test)."""
    import os, sys
    here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(here, '..', 'pilots')]
    from p4_pilot import fold_data, make, inputs, rollout, rec_step, truth, T
    from p5_pilot import fit, one_step_d
    from decompose import windows_at
    torch.set_num_threads(4); d = fold_data(xlsx, '2022H2', 15); m = d['Z'].shape[1]; i = 15 * m + d['CAL'].shape[1]
    kw = dict(max_ep=120, patience=3); wds = [1e-4, 1e-2, 1e-4]; lams = [0., 0., 10.]
    ref = []
    for s, (w, lam) in enumerate(zip(wds, lams)):
        torch.manual_seed(s); net = make('KAN-bspline', i, m); v, ep = fit(net, d, one_step_d(d, lam=lam), wd=w, **kw)
        ref.append((v, ep, rollout(rec_step(net, 1), d, d['te'])))
    nets = []
    for s in range(3): torch.manual_seed(s); nets.append(make('KAN-bspline', i, m))
    st = Stack(nets); tr, va = d['tr'], d['va']; Tv, Mv = truth(d, va)
    loss = one_step(inputs(d, tr), T(d['Z'][tr]), T(d['M'][tr]), T(d['Z'][tr - 1]), lam=torch.tensor(lams))
    val = rollout_val(T(windows_at(d['Z'], va, 15)), T(d['CAL'][va[:, None] + np.arange(30)]), T(Tv), T(Mv))
    best, stop, state = vfit(st, loss, val, torch.tensor(wds), **kw); st.unstack(nets, state)
    for s in range(3):
        P = rollout(rec_step(nets[s], 1), d, d['te'])
        print(s, best[s].item(), ref[s][0], stop[s].item(), ref[s][1], np.abs(P - ref[s][2]).max())
        assert abs(best[s].item() - ref[s][0]) < 1e-3 * ref[s][0] and stop[s].item() == ref[s][1], (s, best[s].item(), stop[s].item(), ref[s][:2])
        assert np.abs(P - ref[s][2]).max() < 1e-3, ('dự báo test lệch', s, np.abs(P - ref[s][2]).max())
    print('vtrain self-check OK', [(round(r[0], 5), r[1]) for r in ref])


if __name__ == '__main__':
    import sys; _self_check(sys.argv[1])
