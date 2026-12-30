"""Bảng theo lần chạy (runs.csv), theo biến (table_var.csv), theo fold (table_fold.csv) và theo đơn vị gốc (table_units.csv).
Bảng đơn vị gốc: MAE, RMSE cho từng biến, h14 và TB h1–30.
Trung vị seed trong fold, TB 6 fold; chỉ ô quan sát. Kèm trung vị giá trị quan sát (test) để đọc độ lớn tương đối.
Chạy: python analysis/tables.py results/main"""
import sys, os, numpy as np, pandas as pd
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', 'src'), os.path.dirname(__file__)]
from experiment import load_meta, data
from preprocess import VARS
from report import configs

CF = [('Persistence|rec|', 'Persistence'), ('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('GRU|rec|', 'GRU'),
      ('KAN-bspline|rec|', 'KAN gốc'), ('KAN+curv|rec|sel', 'KAN + phạt'), ('KAN+L2|rec|sel', 'KAN + L2')]


def errs(d, P):
    """(30, m) MAE và RMSE theo đơn vị gốc trên ô quan sát."""
    te = d['te']; n, m = len(te), len(VARS); j = te[:, None] + np.arange(30)
    E = np.where(d['M'][j], d['sc'].inverse(P.reshape(-1, m)).reshape(n, 30, m) - d['X'][j], np.nan)
    return np.nanmean(np.abs(E), 0), np.sqrt(np.nanmean(E ** 2, 0))


CF_VAR = [('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('GRU|rec|', 'GRU'), ('KAN-bspline|rec|', 'KAN gốc'),
        ('KAN+curv|rec|sel', 'KAN + phạt độ cong'), ('KAN+L2|rec|sel', 'KAN + L2')]
CF_VAR += [('Persistence|rec|', 'Persistence'), ('KAN+curv|mimo|sel', 'KAN + phạt MIMO')]


def per_var(R, cfgs):
    """RMSE chuẩn hóa theo biến ở h14 và TB h1–30: trung vị seed trong fold, TB fold."""
    rows = []
    for c, lab in cfgs:
        acc = {k: [] for k in ['h14', 'h1-30']}
        for f, g in R[R.cfg == 'main|' + c].groupby('fold'):
            d = data(f, 'main'); te = d['te']; n, m = len(te), len(VARS); j = te[:, None] + np.arange(30); per = []
            for fl in g.file:
                P = np.load(fl)['P']; X = d['sc'].inverse(P.reshape(-1, m)).reshape(n, 30, m)
                per.append(np.sqrt(np.nanmean(np.where(d['M'][j], ((X - d['X'][j]) / d['sd']) ** 2, np.nan), 0)))  # (30, m)
            med = np.median(per, 0); acc['h14'].append(med[13]); acc['h1-30'].append(med.mean(0))
        for k, v in acc.items(): rows.append(dict(cfg=lab, h=k, **dict(zip(VARS, np.mean(v, 0)))))
    return pd.DataFrame(rows)


def per_fold(R, cfgs):
    rows = []
    for c, lab in cfgs:
        for f, g in R[R.cfg == 'main|' + c].groupby('fold'):
            Y = np.stack(g.rmse.tolist()); rows.append(dict(cfg=lab, fold=f, h14=np.median(Y[:, 13]), h1_30=np.median(Y.mean(1)),
                                                             n_seed=len(g), n_phan_ky=int(g.diverged.sum())))
    return pd.DataFrame(rows)


def export_runs(R):
    """Mỗi dòng là một lần chạy: cấu hình, MSE rollout validation, số epoch, thời gian, cờ phân kỳ và RMSE chuẩn hóa trên tập test."""
    Y = np.stack(R.rmse.tolist()); T = R[['batch', 'abl', 'model', 'strat', 'fold', 'hps', 'seed', 'val', 'epochs', 'sec', 'diverged']].copy()
    for h in (1, 7, 14, 30): T[f'rmse_h{h}'] = Y[:, h - 1]
    T['rmse_h1_30'] = Y.mean(1)
    return T.sort_values(['batch', 'abl', 'model', 'strat', 'fold', 'hps', 'seed']).round(5)


if __name__ == '__main__':
    root = sys.argv[1]; R0 = load_meta(root); export_runs(R0).to_csv(f'{root}/runs.csv', index=False)
    R = configs(R0); R = R[R.abl == 'main']
    per_var(R, CF_VAR).to_csv(f'{root}/table_var.csv', index=False); per_fold(R, CF_VAR).to_csv(f'{root}/table_fold.csv', index=False)
    rows = []; lvl = []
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
