"""Tổng hợp pilot GĐ5 stage T: thời gian/epoch theo phương pháp, RMSE, DM-HLN theo fold và gộp fold (độ mạnh kiểm định).
Usage: uv run --no-project --with pandas --with numpy --with scipy --with torch python pilots/p5_report.py pilots/results"""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p5_pilot import dm_hln
r = sys.argv[1]; hc = [f'h{h}' for h in range(1, 31)]
R = pd.concat(pd.read_csv(f) for f in glob.glob(f'{r}/p5T_2*.csv')); R['h1-30'] = R[hc].mean(1)
print(R.groupby('model')[['epochs', 'sec', 'sec_per_ep', 'h1', 'h14', 'h30', 'h1-30']].mean().round(3).to_string())
print(R.pivot_table(index='model', columns='fold', values='h1-30').round(3).to_string())
pairs = [('KAN-bspline', 'MLP'), ('KAN+curv10', 'KAN-bspline'), ('KAN+curv10', 'Ridge'), ('KAN+curv10', 'KAN+wd1e-2'),
         ('KAN+curv10', 'GRU'), ('KAN+roll14', 'KAN-bspline'), ('Ridge', 'Persistence')]
rows = []
for f in sorted(glob.glob(f'{r}/p5T_loss_*.npz')):
    Z = np.load(f); fold = f[-10:-4]; get = lambda k: Z[k] if k in Z else Z[k + '__s0']
    for a, b in pairs:
        try: A, B = get(a), get(b)
        except KeyError: continue
        for lab, dl, h in [('h14', A[:, 13] - B[:, 13], 14), ('h1-30', A.mean(1) - B.mean(1), 30)]:
            t, p = dm_hln(dl, h); dl = dl[~np.isnan(dl)]; u = dl - dl.mean()
            lrv = u @ u / len(dl) + 2 * sum((1 - k / (h + 1)) * (u[k:] @ u[:-k]) / len(dl) for k in range(1, h + 1))
            rows.append(dict(pair=f'{a} - {b}', hz=lab, fold=fold, n=len(dl), dmean=dl.mean(), var_mean=lrv / len(dl), t=t, p=p))
D = pd.DataFrame(rows); print(D.round(4).to_string())
# gộp fold: d̄ = TB có trọng số n, Var = Σ n_f² Var_f / N² (fold độc lập)
for (pr, hz), g in D.groupby(['pair', 'hz']):
    N = g.n.sum(); m = (g.n * g.dmean).sum() / N; se = np.sqrt((g.n ** 2 * g.var_mean).sum()) / N
    print(f'gộp {len(g)} fold  {pr:30s} {hz:6s} d̄={m:+.4f} se={se:.4f} z={m / se:+.2f}  (sai khác tối thiểu phát hiện ~2.8·se = {2.8 * se:.4f})')
