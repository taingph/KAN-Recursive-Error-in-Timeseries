"""Pilot round 2: tune KAN (and MLP, for fairness) to a competitive one-step error, then re-measure
the recursive-vs-direct excess error. Stage 1 selects configs on validation one-step MSE (seed 0);
stage 2 runs the selected config per fold with 3 seeds, recursive + direct, with diagnostics.
Usage: python pilot_round2.py <xlsx> <out-dir>     (log line per finished run ends with "(Ns)")
"""
import sys, time, itertools, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
from pilot_gate import (KANLinear, mlp, windows, train, ridge_fit, rollout, jac_norm, load,
                        L, H_EVAL, H_ROLL, FOLDS, m)

torch.set_num_threads(4)
SEEDS2 = [0, 1, 2]

class KAN2(nn.Module):
    """2-layer KAN; `norm` keeps hidden activations inside layer-2's spline grid."""
    def __init__(s, i, hdim, o, G=5, norm='none'):
        super().__init__(); s.norm = norm
        lo2 = -3. if norm == 'ln' else -1.
        s.l1, s.l2 = KANLinear(i, hdim, G), KANLinear(hdim, o, G, lo=lo2, hi=-lo2)
        s.ln = nn.LayerNorm(hdim, elementwise_affine=False)
    def hidden(s, x):
        h = s.l1(x)
        return torch.tanh(h) if s.norm == 'tanh' else s.ln(h) if s.norm == 'ln' else h
    def forward(s, x): return s.l2(s.hidden(x))
    def oog_hidden(s, x):
        with torch.no_grad(): return ((s.hidden(x) < s.l2.lo) | (s.hidden(x) > s.l2.hi)).float().mean().item()

KAN_GRID = list(itertools.product(['none', 'tanh', 'ln'], [3, 5, 8], [8, 16], [1e-3, 3e-3]))
MLP_GRID = list(itertools.product([32, 64, 128], [1e-3, 3e-3]))

def main(xlsx, out):
    X_raw, dates = load(xlsx); t0 = time.time(); sel_rows, rows, diag = [], [], []
    log = lambda msg: print(f'{msg}  ({time.time() - t0:.0f}s)', flush=True)
    for fold, (tr_end, va_end, te_end) in FOLDS.items():
        i_tr, i_va, i_te = [int((dates <= x).sum()) for x in (tr_end, va_end, te_end)]
        lo, hi, sd = X_raw[:i_tr].min(0), X_raw[:i_tr].max(0), X_raw[:i_tr].std(0)
        Z = 2 * (X_raw - lo) / (hi - lo) - 1; to_std = (hi - lo) / 2 / sd
        tr_idx, va_idx = np.arange(L, i_tr - H_EVAL), np.arange(i_tr, i_va - H_EVAL)
        origins = np.arange(i_va, i_te - H_ROLL); truth = np.stack([Z[t:t + H_ROLL] for t in origins])
        rmse = lambda P: np.sqrt((((P - truth[:, :P.shape[1]]) * to_std) ** 2).mean(axis=(0, 2)))
        tr1, va1, trH, vaH = windows(Z, tr_idx, 1), windows(Z, va_idx, 1), windows(Z, tr_idx, H_EVAL), windows(Z, va_idx, H_EVAL)
        teX = windows(Z, origins, 1)[0]

        # ---- stage 1: select on validation one-step MSE ----
        mk = {}
        for norm, G, hd, lr in KAN_GRID:
            torch.manual_seed(0); net = KAN2(L * m, hd, m, G, norm); v = train(net, tr1, va1, lr=lr)
            sel_rows.append(dict(fold=fold, model='KAN', norm=norm, G=G, hidden=hd, lr=lr, val_mse=v))
            log(f'S1 {fold} KAN norm={norm} G={G} h={hd} lr={lr} val={v:.5f}')
        for hd, lr in MLP_GRID:
            torch.manual_seed(0); net = mlp(L * m, hd, m); v = train(net, tr1, va1, lr=lr)
            sel_rows.append(dict(fold=fold, model='MLP', norm='-', G=0, hidden=hd, lr=lr, val_mse=v))
            log(f'S1 {fold} MLP h={hd} lr={lr} val={v:.5f}')
        S = pd.DataFrame(sel_rows); S = S[S.fold == fold]
        bk = S[S.model == 'KAN'].nsmallest(1, 'val_mse').iloc[0]; bm = S[S.model == 'MLP'].nsmallest(1, 'val_mse').iloc[0]
        # also keep the best un-normalised KAN, to isolate the effect of the hidden-grid fix
        bk0 = S[(S.model == 'KAN') & (S.norm == 'none')].nsmallest(1, 'val_mse').iloc[0]
        cands = {'KAN': lambda o: KAN2(L * m, int(bk.hidden), o, int(bk.G), bk.norm),
                 'KAN-nonorm': lambda o: KAN2(L * m, int(bk0.hidden), o, int(bk0.G), 'none'),
                 'MLP': lambda o: mlp(L * m, int(bm.hidden), o)}
        lrs = {'KAN': bk.lr, 'KAN-nonorm': bk0.lr, 'MLP': bm.lr}
        log(f'SELECTED {fold}: KAN {dict(bk)} | KAN-nonorm {dict(bk0)} | MLP {dict(bm)}')

        # ---- stage 2: selected configs, 3 seeds, recursive + direct ----
        for strat in ['recursive', 'direct']:
            trd, vad = (tr1, va1) if strat == 'recursive' else (trH, vaH)
            o = m if strat == 'recursive' else m * H_EVAL
            f, _ = ridge_fit(trd, vad)
            P = rollout(f, Z, origins, H_ROLL) if strat == 'recursive' else f(windows(Z, origins, H_EVAL)[0]).detach().numpy().reshape(-1, H_EVAL, m)
            e = rmse(P); rows.append(dict(fold=fold, model='Ridge', strategy=strat, seed=-1, **{f'h{h}': e[h - 1] for h in range(1, len(e) + 1)}))
            for name, seed in itertools.product(cands, SEEDS2):
                torch.manual_seed(seed); net = cands[name](o); train(net, trd, vad, lr=lrs[name]); net.eval()
                if strat == 'recursive':
                    P = rollout(net, Z, origins, H_ROLL)
                    hist = torch.tensor(np.stack([Z[t - L:t] for t in origins]), dtype=torch.float32)
                    with torch.no_grad():
                        for _ in range(H_ROLL): hist = torch.cat([hist[:, 1:], net(hist.flip(1).flatten(1))[:, None]], 1)
                    r30 = hist.flip(1).flatten(1); sub = np.random.default_rng(0).choice(len(origins), 60, replace=False)
                    dg = dict(fold=fold, model=name, seed=seed, jac_tf=jac_norm(net, teX[sub]), jac_r30=jac_norm(net, r30[sub]),
                              oog_in_r30=(r30.abs() > 1).float().mean().item())
                    if name.startswith('KAN'): dg.update(oog_hid_tf=net.oog_hidden(teX), oog_hid_r30=net.oog_hidden(r30))
                    diag.append(dg)
                else:
                    with torch.no_grad(): P = net(windows(Z, origins, H_EVAL)[0]).numpy().reshape(-1, H_EVAL, m)
                e = rmse(P)
                rows.append(dict(fold=fold, model=name, strategy=strat, seed=seed, params=sum(p.numel() for p in net.parameters()),
                                 **{f'h{h}': e[h - 1] for h in range(1, len(e) + 1)}))
                log(f'S2 {fold} {strat} {name} s{seed} h1={e[0]:.3f} h7={e[6]:.3f} h14={e[13]:.3f}')
    pd.DataFrame(sel_rows).to_csv(f'{out}/r2_selection.csv', index=False)
    pd.DataFrame(rows).to_csv(f'{out}/r2_errors.csv', index=False)
    pd.DataFrame(diag).to_csv(f'{out}/r2_diag.csv', index=False)
    print('done', round(time.time() - t0))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
