"""Bước 6: hình (PNG tĩnh cho luận văn) + bảng theo biến và theo fold.
Chạy: python pilots/p6_figs.py results/main -> results/figures/*.png, <root>/table_var.csv, table_fold.csv.
Quy ước: đường cong = trung vị seed trong fold (vững với seed phân kỳ), rồi TB 6 fold; phân rã chỉ trên job không phân kỳ."""
import sys, os, argparse, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', 'src'), os.path.dirname(__file__)]
from experiment import load_meta, data
from preprocess import VARS
from p6_report import configs

# bảng màu phân loại mặc định (dataviz references/palette.md, đã kiểm CVD), gán theo thứ tự cố định
C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
INK, INK2, GRID = '#191919', '#666666', '#e5e5e5'
MAIN = [('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('GRU|rec|', 'GRU'), ('KAN-bspline|rec|', 'KAN gốc'),
        ('KAN+curv|rec|sel', 'KAN + phạt độ cong'), ('KAN+L2|rec|sel', 'KAN + L2')]
COLOR = {lab: C[i] for i, (_, lab) in enumerate(MAIN)}; COLOR['KAN-cheb'] = C[6]


def style(ax, xlabel, ylabel):
    for s in ['top', 'right']: ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']: ax.spines[s].set_color(INK2)
    ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(colors=INK2, labelsize=9)
    ax.set_xlabel(xlabel, color=INK2, fontsize=9); ax.set_ylabel(ylabel, color=INK2, fontsize=9)


def end_labels(ax, ys, labels, colors, x):
    """Nhãn trực tiếp ở cuối đường, đẩy giãn để không chồng nhau (chữ màu mực, chấm màu nhận diện)."""
    order = np.argsort(ys); pos = np.array(ys, float)[order]; lo, hi = ax.get_ylim(); gap = (hi - lo) * 0.045
    for i in range(1, len(pos)): pos[i] = max(pos[i], pos[i - 1] + gap)
    for k, i in enumerate(order):
        ax.plot([x + 0.4], [pos[k]], 'o', ms=4, color=colors[i], clip_on=False)
        ax.text(x + 0.9, pos[k], labels[i], va='center', fontsize=8.5, color=INK, clip_on=False)


def curve(R, cfg, col='rmse'):
    g = R[R.cfg == 'main|' + cfg]
    return np.mean([np.median(np.stack(x[col].tolist()), 0) for _, x in g.groupby('fold')], 0)


def fig_rmse(R, out):
    fig, ax = plt.subplots(figsize=(7.2, 4.2)); h = np.arange(1, 31)
    p = curve(R, 'Persistence|rec|'); ax.plot(h, p, '--', color=INK2, lw=1.2); ax.text(21, p[20] + 0.012, 'Persistence', fontsize=8, color=INK2, va='bottom')
    ys = []
    for c, lab in MAIN:
        y = curve(R, c); ax.plot(h, y, color=COLOR[lab], lw=2, label=lab); ys.append(y[-1])
    style(ax, 'Chân trời h (ngày)', 'RMSE chuẩn hóa (TB 13 biến)'); ax.set_xlim(1, 30)
    end_labels(ax, ys, [l for _, l in MAIN], [COLOR[l] for _, l in MAIN], 30)
    ax.legend(frameon=False, fontsize=8, loc='upper left', ncol=2)
    ax.set_title('RMSE theo chân trời, dự báo đệ quy (trung vị seed, TB 6 fold)', fontsize=10, color=INK, loc='left')
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)


def fig_decomp(R, out):
    cf = [('MLP|rec|sel', 'MLP + wd'), ('KAN-bspline|rec|', 'KAN gốc'), ('KAN+curv|rec|sel', 'KAN + phạt độ cong')]
    fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.4), sharey=True); h = np.arange(1, 31)
    for ax, (c, lab) in zip(axs, cf):
        g = R[(R.cfg == 'main|' + c) & ~R.diverged & R.mse_e.notna()]
        f = lambda k: 100 * np.mean([np.mean(np.stack(x[k].tolist()), 0) for _, x in g.groupby('fold')], 0)
        e, eps = f('mse_e'), f('mse_eps')
        ax.fill_between(h, 0, eps, color=C[0], alpha=0.85, lw=0, label='Kênh 1: MSE(ε) sai số 1 bước')
        ax.fill_between(h, eps, e, color=C[1], alpha=0.85, lw=0, label='Lan truyền ròng MSE(e) − MSE(ε)')
        ax.set_title(f'{lab} (n = {len(g)} lần chạy)', fontsize=9, color=INK, loc='left'); style(ax, 'h (ngày)', 'MSE ×100 (thang Z)' if ax is axs[0] else '')
        ax.set_xlim(1, 30)
    axs[0].legend(frameon=False, fontsize=8, loc='upper left'); fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)


def fig_sens(R, out):
    cf = [('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('KAN-bspline|rec|', 'KAN gốc'), ('KAN+curv|rec|sel', 'KAN + phạt độ cong'),
          ('KAN+L2|rec|sel', 'KAN + L2'), ('KAN-cheb|rec|', 'KAN-cheb')]
    fig, ax = plt.subplots(figsize=(7.2, 4.0)); h = np.arange(1, 31); ys = []
    for c, lab in cf:
        g = R[(R.cfg == 'main|' + c)].copy(); g['sf'] = g.file.str.replace('jobs', 'sens').str.replace('.npz', '.npy'); g = g[g.sf.map(os.path.exists)]
        y = np.median([np.median([np.load(f) for f in x.sf], 0) for _, x in g.groupby('fold')], 0)
        ax.plot(h, y, color=COLOR[lab], lw=2, label=lab); ys.append(y[-1])
    style(ax, 'Chân trời h (ngày)', 'S_h = ‖∂x̂(t+h)/∂s_t · v‖, ‖v‖ = 1'); ax.set_xlim(1, 30)
    end_labels(ax, ys, [l for _, l in cf], [COLOR[l] for _, l in cf], 30); ax.legend(frameon=False, fontsize=8, loc='upper left', ncol=2)
    ax.set_title('Độ nhạy của rollout theo cửa sổ ban đầu (trung vị seed và fold)', fontsize=10, color=INK, loc='left')
    fig.tight_layout(); fig.savefig(out, dpi=200); plt.close(fig)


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


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root'); a = ap.parse_args()
    R = configs(load_meta(a.root, arrays=('rmse', 'mse_e', 'mse_eps'))); R = R[R.abl == 'main']
    od = os.path.join(os.path.dirname(a.root.rstrip('/\\')), 'figures'); os.makedirs(od, exist_ok=True)
    fig_rmse(R, f'{od}/f1_rmse_theo_h.png'); fig_decomp(R, f'{od}/f2_phan_ra_theo_h.png'); fig_sens(R, f'{od}/f3_S_h.png')
    cf = MAIN + [('Persistence|rec|', 'Persistence'), ('KAN+curv|mimo|sel', 'KAN + phạt MIMO')]
    V = per_var(R, cf); V.to_csv(f'{a.root}/table_var.csv', index=False); F = per_fold(R, cf); F.to_csv(f'{a.root}/table_fold.csv', index=False)
    pd.set_option('display.width', 250)
    print(V[V.h == 'h1-30'].drop(columns='h').set_index('cfg').round(3).T.to_string())
    print(F.pivot(index='fold', columns='cfg', values='h1_30').round(3).to_string())
    print('hình ->', od)
