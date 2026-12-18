import pandas as pd, glob, sys
r = sys.argv[1]; HS = [1, 7, 14, 30]
B = pd.concat(pd.read_csv(f) for f in glob.glob(f'{r}/p4B_2*.csv')); PS = ['p4P', 'p4Pc', 'p4PL']  # phạt đủ φ λ 0.1–1, λ 3–30, L1.5 (LipKAN)
P = pd.concat(pd.read_csv(f) for p in PS for f in glob.glob(f'{r}/{p}_2*.csv'))
P['model'] = P.model.str.replace('pen', 'fullpen')
A = pd.concat([B[B.model.isin(['Ridge', 'MLP', 'KAN-bspline', 'KAN-bspline+pen0.03', 'KAN-bspline+pen0.3'])], P])
rec = A[A.strategy == 'rec']
t = rec.groupby(['model', 'h']).rmse.mean().unstack()
print('RMSE (TB 3 fold, các seed)'); print(pd.concat([t[HS], t.mean(1).rename('h1-30')], axis=1).round(3).to_string())
d = B[(B.strategy == 'dir') & (B.model == 'KAN-bspline')].groupby('h').mse_e.mean()
x = rec.groupby(['model', 'h']).mse_e.mean().unstack()
print('\nPhần vượt so với Direct KAN-bspline (Z, x100)'); print(((x[HS] - d[HS]) * 100).round(2).to_string())
EP = pd.concat(pd.read_csv(f) for p in PS for f in glob.glob(f'{r}/{p}_ens_2*.csv')); EP['model'] = EP.model.str.replace('pen', 'fullpen')
E = pd.concat([pd.concat(pd.read_csv(f) for f in glob.glob(f'{r}/p4B_ens_2*.csv')), EP])
E = E[(E.strategy == 'rec') & E.model.isin(A.model.unique())]
print('\nEV và MSE(trung bình seed) (Z, x100)')
for k in ['ev', 'mse_of_mean']:
    print(k); print((E.groupby(['model', 'h'])[k].mean().unstack()[HS] * 100).round(2).to_string())
w = rec[rec.h <= 30].groupby(['model', 'fold', 'seed']).rmse.mean().unstack('model')
print('\nh1-30 theo fold'); print(w.groupby('fold').mean().round(3).to_string())
base = w['KAN-bspline']
for c in w.columns:
    if 'pen' in c or 'l15' in c: print(c, 'thắng baseline ở', int((w[c] < base).sum()), '/', int(w[c].notna().sum()), 'cặp (fold, seed)')
print('\ncurv'); print(rec.groupby('model').curv.mean().to_string())
print('\nval_roll (TB fold, seed) — tiêu chí chọn λ'); print(rec[rec.h == 1].groupby(['fold', 'model']).val_roll.mean().unstack(0).round(4).to_string())
