"""Pilot gate (phase 1): is error accumulation a real problem for recursive KAN on PA2 (raw water)?
Compares Ridge / MLP / KAN, each recursive (one-step model rolled out) vs MIMO-direct, 2 folds x 5 seeds.
Also logs KAN diagnostics: fraction of inputs outside the spline grid, and Jacobian spectral norm,
on true (teacher-forced) states vs on the model's own rollout states.
Usage: python pilot_gate.py <path-to-xlsx> <out-dir>
"""
import sys, json, time, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(4)
L, H_EVAL, H_ROLL, SEEDS = 7, 14, 30, [0, 1, 2, 3, 4]
VARS = ['pH_Song_SG', 'Man_song_saigon', 'NH3_song_sai_gon', 'pH_vao_nha_may', 'Doduc_vao_nha_may',
        'Mn_vao_nha_may', 'Fe_vao_nha_may', 'Mau_vao_nha_may_BK', 'Mau_vao_nha_may_thuc', 'SS_vao_nha_may',
        'Dodan_vao_nha_may', 'NH3_vao_nha_may', 'DO_vao_nha_may']
FOLDS = {  # expanding window: train / val / test
    'test2021': ('2020-06-30', '2020-12-31', '2021-12-31'),
    'test2022': ('2021-06-30', '2021-12-31', '2022-12-31'),
}
m = len(VARS)

# ---------- KAN (B-spline, efficient-kan style) ----------
class KANLinear(nn.Module):
    def __init__(s, i, o, G=5, k=3, lo=-1., hi=1.):
        super().__init__(); s.k, s.lo, s.hi = k, lo, hi
        h = (hi - lo) / G
        s.register_buffer('grid', (torch.arange(-k, G + k + 1) * h + lo).expand(i, -1).contiguous())
        s.base = nn.Linear(i, o, bias=False)
        s.coef = nn.Parameter(torch.randn(o, i, G + k) * 0.1 / np.sqrt(i))
    def bsp(s, x):
        g = s.grid; x = x.unsqueeze(-1)
        B = ((x >= g[:, :-1]) & (x < g[:, 1:])).to(x.dtype)
        for p in range(1, s.k + 1):
            B = (x - g[:, :-(p + 1)]) / (g[:, p:-1] - g[:, :-(p + 1)]) * B[..., :-1] + \
                (g[:, p + 1:] - x) / (g[:, p + 1:] - g[:, 1:-p]) * B[..., 1:]
        return B
    def forward(s, x):
        return s.base(F.silu(x)) + F.linear(s.bsp(x).flatten(1), s.coef.flatten(1))

class KAN(nn.Module):
    def __init__(s, i, hdim, o):
        super().__init__(); s.l1, s.l2 = KANLinear(i, hdim), KANLinear(hdim, o)
    def forward(s, x, keep=None):
        h = s.l1(x)
        if keep is not None: keep.append((x.detach(), h.detach()))
        return s.l2(h)

def mlp(i, hdim, o): return nn.Sequential(nn.Linear(i, hdim), nn.SiLU(), nn.Linear(hdim, o))
nparams = lambda net: sum(p.numel() for p in net.parameters())

# ---------- helpers ----------
def windows(Z, idx, out_h):
    """inputs: L lags (most recent first) flattened; targets: next out_h steps flattened."""
    A = np.stack([Z[t - L:t][::-1].ravel() for t in idx])
    Y = np.stack([Z[t:t + out_h].ravel() for t in idx])
    return torch.tensor(A, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32)

def train(net, tr, va, lr=3e-3, wd=1e-4, epochs=3000, patience=300):
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=wd)
    best, state, bad = 1e9, None, 0
    for _ in range(epochs):
        net.train(); opt.zero_grad(); loss = F.mse_loss(net(tr[0]), tr[1]); loss.backward(); opt.step()
        net.eval()
        with torch.no_grad(): v = F.mse_loss(net(va[0]), va[1]).item()
        if v < best - 1e-6: best, state, bad = v, {k: x.clone() for k, x in net.state_dict().items()}, 0
        else:
            bad += 1
            if bad > patience: break
    net.load_state_dict(state); return best

def ridge_fit(tr, va):
    best = None
    for lam in [1e-2, 1e-1, 1, 10, 100]:
        A = torch.cat([tr[0], torch.ones(len(tr[0]), 1)], 1).double()
        W = torch.linalg.solve(A.T @ A + lam * torch.eye(A.shape[1], dtype=torch.float64), A.T @ tr[1].double()).float()
        f = lambda x, W=W: torch.cat([x, torch.ones(len(x), 1)], 1) @ W
        v = F.mse_loss(f(va[0]), va[1]).item()
        if best is None or v < best[0]: best = (v, f, lam)
    return best[1], best[2]

def rollout(f, Z, origins, H, keep=None):
    """batched recursive forecast from all origins; returns (n_origin, H, m)."""
    hist = torch.tensor(np.stack([Z[t - L:t] for t in origins]), dtype=torch.float32)  # (n,L,m)
    preds = []
    with torch.no_grad():
        for _ in range(H):
            x = hist.flip(1).flatten(1)
            p = f(x, keep) if keep is not None else f(x)
            preds.append(p); hist = torch.cat([hist[:, 1:], p[:, None]], 1)
    return torch.stack(preds, 1).numpy()

def jac_norm(net, X):
    """mean spectral norm of d(one-step output)/d(input window) over a sample of states."""
    J = torch.func.vmap(torch.func.jacrev(lambda x: net(x[None])[0]))(X)
    return torch.linalg.matrix_norm(J, ord=2).mean().item()

def lipschitz_last_lag(net, X):
    """spectral norm of d(out)/d(most recent lag) only: the direct one-step error feedback gain."""
    J = torch.func.vmap(torch.func.jacrev(lambda x: net(x[None])[0]))(X)[:, :, :m]
    return torch.linalg.matrix_norm(J, ord=2).mean().item()

# self-check: B-spline bases sum to 1 inside the grid, vanish far outside it
_k = KANLinear(1, 1); _x = torch.linspace(-0.99, 0.99, 50)[:, None]
assert torch.allclose(_k.bsp(_x).sum(-1), torch.ones(50, 1), atol=1e-5)
assert _k.bsp(torch.tensor([[3.0]])).abs().sum() == 0

def load(xlsx):
    d = pd.read_excel(xlsx).set_index('Ngay')
    d.columns = d.columns.str.strip()
    d = d.loc['2017-02-01':, VARS].copy()           # Jan 2017 is zero-filled
    for c in VARS:
        if c.startswith('pH'): d.loc[d[c] <= 3, c] = np.nan
    d = d.interpolate(limit_direction='both')
    return d.values.astype(np.float64), d.index

def main(XLSX, OUT):
    X_raw, dates = load(XLSX)
    rows, diag = [], []
    t_start = time.time()
    for fold, (tr_end, va_end, te_end) in FOLDS.items():
        i_tr = int((dates <= tr_end).sum()); i_va = int((dates <= va_end).sum()); i_te = int((dates <= te_end).sum())
        lo, hi = X_raw[:i_tr].min(0), X_raw[:i_tr].max(0); sd = X_raw[:i_tr].std(0)
        Z = 2 * (X_raw - lo) / (hi - lo) - 1                      # train range -> [-1,1] = KAN grid range
        to_std = (hi - lo) / 2 / sd                               # error in Z units -> train-std units
        tr_idx = np.arange(L, i_tr - H_EVAL); va_idx = np.arange(i_tr, i_va - H_EVAL)
        origins = np.arange(i_va, i_te - H_ROLL)                  # every test day with a full 30-step truth
        truth = np.stack([Z[t:t + H_ROLL] for t in origins])
        rmse = lambda P, T: np.sqrt((((P - T) * to_std) ** 2).mean(axis=(0, 2)))  # per horizon
        per = rmse(np.repeat(np.stack([Z[t - 1] for t in origins])[:, None], H_ROLL, 1), truth)
        rows.append(dict(fold=fold, model='Persistence', strategy='-', seed=-1, params=0,
                         **{f'h{h}': per[h - 1] for h in range(1, H_ROLL + 1)}))
        tr1, va1 = windows(Z, tr_idx, 1), windows(Z, va_idx, 1)
        trH, vaH = windows(Z, tr_idx, H_EVAL), windows(Z, va_idx, H_EVAL)
        te1 = windows(Z, origins, 1)                               # teacher-forced test states
        print(f'[{fold}] train {len(tr_idx)} val {len(va_idx)} test origins {len(origins)}', flush=True)

        for strat in ['recursive', 'direct']:
            trd, vad = (tr1, va1) if strat == 'recursive' else (trH, vaH)
            out = m if strat == 'recursive' else m * H_EVAL
            # Ridge (deterministic)
            f, lam = ridge_fit(trd, vad)
            P = rollout(f, Z, origins, H_ROLL) if strat == 'recursive' else \
                f(windows(Z, origins, H_EVAL)[0]).detach().numpy().reshape(-1, H_EVAL, m)
            e = rmse(P, truth[:, :P.shape[1]])
            rows.append(dict(fold=fold, model='Ridge', strategy=strat, seed=-1, params=(L * m + 1) * out,
                             **{f'h{h}': e[h - 1] for h in range(1, len(e) + 1)}))
            for seed in SEEDS:
                for name, mk in [('MLP', lambda: mlp(L * m, 64, out)), ('KAN', lambda: KAN(L * m, 8, out))]:
                    torch.manual_seed(seed); net = mk(); train(net, trd, vad); net.eval()
                    if strat == 'recursive':
                        keep = [] if name == 'KAN' else None
                        P = rollout(net, Z, origins, H_ROLL, keep)
                        # diagnostics on true states (teacher forced) vs own rollout states
                        st_tf = te1[0]
                        hist = torch.tensor(np.stack([Z[t - L:t] for t in origins]), dtype=torch.float32)
                        for hstep in range(H_ROLL):  # rebuild rollout input states at step 14 / 30
                            x = hist.flip(1).flatten(1)
                            if hstep == H_EVAL - 1: st_r14 = x.clone()
                            with torch.no_grad(): p = net(x)
                            hist = torch.cat([hist[:, 1:], p[:, None]], 1)
                        st_r30 = hist.flip(1).flatten(1)
                        sub = np.random.default_rng(0).choice(len(origins), 60, replace=False)
                        dg = dict(fold=fold, model=name, seed=seed,
                                  jac_tf=jac_norm(net, st_tf[sub]), jac_r14=jac_norm(net, st_r14[sub]), jac_r30=jac_norm(net, st_r30[sub]),
                                  lag1_tf=lipschitz_last_lag(net, st_tf[sub]), lag1_r30=lipschitz_last_lag(net, st_r30[sub]),
                                  oog_in_tf=(st_tf.abs() > 1).float().mean().item(),
                                  oog_in_r30=(st_r30.abs() > 1).float().mean().item())
                        if name == 'KAN':
                            with torch.no_grad():
                                dg['oog_hid_tf'] = (net.l1(st_tf).abs() > 1).float().mean().item()
                                dg['oog_hid_r30'] = (net.l1(st_r30).abs() > 1).float().mean().item()
                        diag.append(dg)
                    else:
                        with torch.no_grad(): P = net(windows(Z, origins, H_EVAL)[0]).numpy().reshape(-1, H_EVAL, m)
                    e = rmse(P, truth[:, :P.shape[1]])
                    rows.append(dict(fold=fold, model=name, strategy=strat, seed=seed, params=nparams(net),
                                     **{f'h{h}': e[h - 1] for h in range(1, len(e) + 1)}))
                    print(f'  {fold} {strat:9s} {name} s{seed} h1={e[0]:.3f} h7={e[6]:.3f} h14={e[13]:.3f}  ({time.time()-t_start:.0f}s)', flush=True)

    pd.DataFrame(rows).to_csv(f'{OUT}/pilot_errors.csv', index=False)
    pd.DataFrame(diag).to_csv(f'{OUT}/pilot_diag.csv', index=False)
    print('done', time.time() - t_start)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
