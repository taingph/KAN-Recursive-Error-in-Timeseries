"""Tổng hợp pilot B (p4_pilot.py stage B) thành các bảng markdown cho docs/phase4_method.md mục 6.
Usage: uv run --no-project --with pandas --with tabulate python pilots/p4_report.py pilots/results"""
import sys, glob, pandas as pd

R = sys.argv[1]
ld = lambda p: pd.concat([pd.read_csv(f) for f in glob.glob(f'{R}/{p}_20*.csv')])
B, E, C, O = ld('p4B'), ld('p4B_ens'), ld('p4B_cf'), ld('p4B_ood')
HS = [1, 7, 14, 30]
md = lambda df: print(df.round(3).to_markdown() + '\n')

print('### T1 RMSE (đơn vị std gốc) — trung bình seed và fold')
t = B.groupby(['model', 'strategy', 'h']).rmse.mean().unstack()
md(pd.concat([t[HS], t.mean(1).rename('h1-30')], axis=1))

print('### T2 Phần vượt so với Direct cùng kiến trúc: MSE_rec − MSE_dir (Z, ×100)')
m = B.groupby(['model', 'strategy', 'h']).mse_e.mean().unstack(1)
rows = {}
for mod in m.index.get_level_values(0).unique():
    ref = mod.split('+')[0].split('@')[0]
    if (ref, 1) in m.index and 'rec' in m and not pd.isna(m.loc[(ref, 1), 'dir']):
        rows[mod] = [(m.loc[(mod, h), 'rec'] - m.loc[(ref, h), 'dir']) * 100 for h in HS]
md(pd.DataFrame(rows, index=[f'h{h}' for h in HS]).T)

print('### T3 Phân rã MSE_rec (Z, ×100): kênh 1 = MSE(ε); kênh 2 = MSE(e_lin) − MSE(ε); kênh 3+ = MSE(e) − MSE(e_lin)')
r = B[B.strategy == 'rec'].groupby(['model', 'h'])[['mse_e', 'mse_eps', 'mse_elin', 'mse_even', 'mse_odd', 'mse_jd',
                                                     'bias_e', 'bias_eps', 'bias_even']].mean()
out = []
for (mod, h), x in r.iterrows():
    if h in [7, 14, 30]:
        out.append(dict(model=mod, h=h, total=x.mse_e * 100, k1_eps=x.mse_eps * 100, k2_lin=(x.mse_elin - x.mse_eps) * 100,
                        k3_nonlin=(x.mse_e - x.mse_elin) * 100, even_step=x.mse_even * 100,
                        bias_e=x.bias_e, bias_eps=x.bias_eps, bias_even=x.bias_even))
md(pd.DataFrame(out).set_index(['model', 'h']))

print('### T4 Phản thực tế chéo: MSE(e_lin) (Z, ×100) khi lan truyền của `prop` dùng ε của `eps_of`')
md((C[C.h.isin([7, 14, 30])].groupby(['prop', 'eps_of', 'h']).mse_elin.mean() * 100).unstack())

print('### T5 Kênh 4: MSE trung bình seed = MSE(trung bình seed) + EV (Z, ×100); T_h = EV(h)/EV(1)')
e = E.groupby(['model', 'strategy', 'h'])[['mse_mean', 'mse_of_mean', 'ev']].mean() * 100
e = e.reset_index(); e = e[e.h.isin(HS)]
e['ev_share'] = e.ev / e.mse_mean
ev1 = e[e.h == 1].set_index(['model', 'strategy']).ev
e['T_h'] = [x.ev / ev1[(x.model, x.strategy)] for _, x in e.iterrows()]
md(e.set_index(['model', 'strategy', 'h']))

print('### T6 Kênh 5: rời miền (trung bình seed, fold)')
md(O.groupby(['model', 'h'])[['probe_auc', 'knn_ratio', 'sparse_true', 'sparse_roll']].mean())

print('### T7 Độ cong R và phạt độ cong — theo fold (h1, h14, h30, h1-30 RMSE; trung bình seed)')
k = B[B.strategy == 'rec'].groupby(['model', 'fold']).agg(curv=('curv', 'mean'))
f = B[B.strategy == 'rec'].groupby(['model', 'fold', 'h']).rmse.mean().unstack()
md(pd.concat([k, f[[1, 14, 30]], f.mean(1).rename('h1-30')], axis=1).loc[lambda d: d.index.get_level_values(0).str.startswith('KAN-bspline')])
print('### T8 Số epoch khi dừng'); md(B[B.h == 1].groupby(['model', 'strategy']).epochs.mean().unstack())
