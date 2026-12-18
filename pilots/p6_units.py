"""Bảng sai số theo đơn vị gốc của dữ liệu (MAE, RMSE) cho từng biến, h14 và TB h1–30.
Trung vị seed trong fold, TB 6 fold; chỉ ô quan sát. Kèm trung vị giá trị quan sát (test) để đọc độ lớn tương đối.
Chạy: python pilots/p6_units.py results/main -> <root>/table_units.csv"""
import sys, os, numpy as np, pandas as pd
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', 'src'), os.path.dirname(__file__)]
from experiment import load_meta, data
from preprocess import VARS
from p6_report import configs

CF = [('Persistence|rec|', 'Persistence'), ('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('GRU|rec|', 'GRU'),
      ('KAN-bspline|rec|', 'KAN gốc'), ('KAN+curv|rec|sel', 'KAN + phạt'), ('KAN+L2|rec|sel', 'KAN + L2')]


def errs(d, P):
    """(30, m) MAE và RMSE theo đơn vị gốc trên ô quan sát."""
    te = d['te']; n, m = len(te), len(VARS); j = te[:, None] + np.arange(30)
    E = np.where(d['M'][j], d['sc'].inverse(P.reshape(-1, m)).reshape(n, 30, m) - d['X'][j], np.nan)
    return np.nanmean(np.abs(E), 0), np.sqrt(np.nanmean(E ** 2, 0))


if __name__ == '__main__':
    root = sys.argv[1]; R = configs(load_meta(root)); R = R[R.abl == 'main']; rows = []; lvl = []
    for c, lab in CF:
        acc = []
        for f, g in R[R.cfg == 'main|' + c].groupby('fold'):
            d = data(f, 'main'); e = [errs(d, np.load(fl)['P']) for fl in g.file]
            acc.append([np.median([x[k] for x in e], 0) for k in (0, 1)])  # trung vị seed
            if c == CF[0][0]: lvl.append(np.nanmedian(np.where(d['M'][d['te']], d['X'][d['te']], np.nan), 0))
        A = np.mean(acc, 0)  # (2, 30, m)
        for k, nm in enumerate(['MAE', 'RMSE']):
            rows.append(dict(cfg=lab, metric=nm, h='h14', **dict(zip(VARS, A[k, 13]))))
            rows.append(dict(cfg=lab, metric=nm, h='h1-30', **dict(zip(VARS, A[k].mean(0)))))
    T = pd.DataFrame(rows); T.loc[len(T)] = dict(cfg='trung vị quan sát (test)', metric='', h='', **dict(zip(VARS, np.mean(lvl, 0))))
    T.to_csv(f'{root}/table_units.csv', index=False); pd.set_option('display.width', 250)
    S = T[(T.metric == 'MAE') & (T.h == 'h14')].drop(columns=['metric', 'h']).set_index('cfg').T
    S['trung vị quan sát'] = T.iloc[-1][VARS].values; print('MAE h14, đơn vị gốc:'); print(S.astype(float).round(3).to_string())
