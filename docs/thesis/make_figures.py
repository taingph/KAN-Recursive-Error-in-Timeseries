"""Vẽ toàn bộ hình của luận văn -> docs/thesis/figures/*.png. Chỉ đọc kết quả có sẵn (results/main, data/raw), không huấn luyện.
Chạy từ thư mục gốc: uv run --no-project --with pandas --with openpyxl --with numpy --with scipy --with torch --with matplotlib python docs/thesis/make_figures.py"""
import sys, os, re, json, numpy as np, pandas as pd, torch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch
sys.path[:0] = ['src', 'pilots']
from experiment import load_meta, build, data
from preprocess import folds, load_raw, clean
from p6_report import configs
OUT = 'docs/thesis/figures'; C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2']
INK, INK2, GRID = '#191919', '#5a5a5a', '#e5e5e5'
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.titlesize': 9.5, 'mathtext.fontset': 'dejavusans', 'axes.unicode_minus': True})
MAIN = [('Ridge|rec|', 'Ridge'), ('MLP|rec|sel', 'MLP + wd'), ('GRU|rec|', 'GRU'), ('KAN-bspline|rec|', 'KAN gốc'),
        ('KAN+curv|rec|sel', 'KAN + phạt'), ('KAN+L2|rec|sel', 'KAN + L2')]
COL = {l: C[i] for i, (_, l) in enumerate(MAIN)}; COL['KAN Chebyshev'] = C[6]
vn = lambda x, p=1: f'{x:.{p}f}'.replace('.', ',')
dec = lambda p: matplotlib.ticker.FuncFormatter(lambda v, _: vn(v, p).replace('-', '−'))


def style(ax, xl='', yl='', grid='y'):
    for s in ['top', 'right']: ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']: ax.spines[s].set_color('#999999')
    ax.grid(axis=grid, color=GRID, lw=.8); ax.set_axisbelow(True); ax.tick_params(colors=INK2, labelsize=8.5)
    ax.set_xlabel(xl, color=INK2); ax.set_ylabel(yl, color=INK2)


def save(fig, n): fig.savefig(f'{OUT}/{n}.png', dpi=220, facecolor='white', bbox_inches='tight', pad_inches=.06); plt.close(fig); print(n)


def ends(ax, ys, labs, x=30):
    o = np.argsort(ys); pos = np.array(ys, float)[o]; lo, hi = ax.get_ylim(); gap = (hi - lo) * .058
    for _ in range(200):
        for i in range(1, len(pos)):
            d = gap - (pos[i] - pos[i - 1])
            if d > 0: pos[i] += d / 2; pos[i - 1] -= d / 2
    for k, i in enumerate(o):
        ax.plot([x, x + .7], [ys[i], pos[k]], color='#aaaaaa', lw=.7, clip_on=False)
        ax.plot([x + 1.1], [pos[k]], 'o', ms=4.5, color=COL.get(labs[i], INK2), clip_on=False)
        ax.text(x + 1.7, pos[k], labs[i], va='center', fontsize=8.5, color=INK, clip_on=False)


def h11():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
    def box(ax, x, y, w, t, fc, ec=None): ax.add_patch(FancyBboxPatch((x, y), w, .62, boxstyle='round,pad=.02,rounding_size=.08', fc=fc, ec=ec or fc, lw=1)); ax.text(x + w / 2, y + .31, t, ha='center', va='center', fontsize=8.5, color=INK)
    ar = lambda ax, a, b, c='#666666', cs='arc3': ax.annotate('', b, a, arrowprops=dict(arrowstyle='-|>', color=c, lw=1.3, connectionstyle=cs, shrinkA=1, shrinkB=1))
    B, O, G = '#dbe9fb', '#fde3d5', '#ececec'
    a = axs[0]; a.set_title('(a) Dự báo đệ quy: một mô hình một bước, gọi lặp lại', loc='left')
    for k in range(3):
        x = 1.75 + k * 1.75
        box(a, x, 1.5, 1.1, f'Mô hình', G); box(a, x, .25, 1.1, ['Ngày 1', 'Ngày 2', 'Ngày 3'][k], O); ar(a, (x + .55, 1.48), (x + .55, .9))
        if k < 2: ar(a, (x + 1.13, .56), (x + 1.75 + .25, 1.47), C[1])
    box(a, -.05, 1.5, 1.35, '15 ngày đo', B); ar(a, (1.33, 1.81), (1.72, 1.81)); a.text(6.55, 1.0, '…', fontsize=14)
    a.text(1.75, 2.5, 'mũi tên cam: dự báo cũ trở thành đầu vào mới', fontsize=8, color=INK2)
    b = axs[1]; b.set_title('(b) MIMO: một mô hình cho ra cả 30 ngày', loc='left')
    box(b, 0, 1.5, 1.3, '15 ngày đo', B); box(b, 2.3, 1.5, 1.6, 'Mô hình', G); ar(b, (1.33, 1.81), (2.27, 1.81))
    for k, t in enumerate(['Ngày 1', 'Ngày 2', '…', 'Ngày 30']): box(b, k * 1.6, .1, 1.3, t, O); ar(b, (3.1, 1.48), (k * 1.6 + .65, .75))
    for ax, w in zip(axs, (6.9, 6.3)): ax.set_xlim(-.15, w); ax.set_ylim(-.05, 2.8); ax.axis('off')
    fig.tight_layout(w_pad=1.5); save(fig, 'h1_1')


def h31(R, fold='2022H2', seed=0):
    d = data(fold, 'main'); m = d['Z'].shape[1]; i = d['L'] * m + d['CAL'].shape[1]; v = d['sc'].cols.index('Doduc_vao_nha_may') if hasattr(d['sc'], 'cols') else 4
    u = torch.linspace(-1, 1, 201); fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
    for ax, (c, t) in zip(axs, [('KAN-bspline|rec|', '(a) KAN gốc'), ('KAN+curv|rec|sel', '(b) KAN + phạt độ cong')]):
        r = R[(R.cfg == 'main|' + c) & (R.fold == fold) & (R.seed == seed)].iloc[0]; j = json.loads(str(np.load(r.file)['meta']))
        net = build(j, i, m); net.load_state_dict(torch.load(r.file[:-4] + '.pt'))
        with torch.no_grad():
            x = torch.zeros(201, i); x[:, v] = u; l = net.l1; P = l.phi(x)[:, v]  # (201, nb): cạnh từ độ đục ngày gần nhất
            y = P @ l.coef[:, v].T + torch.nn.functional.silu(u)[:, None] * l.base.weight[:, v]; y = y - y[100]
        for k in range(8): ax.plot(u, y[:, k], color=C[0] if 'gốc' in t else C[1], lw=1.5, alpha=.75)
        ax.set_title(t, loc='left'); style(ax, 'Đầu vào u (độ đục đã chuẩn hóa)', 'φ(u) − φ(0)' if ax is axs[0] else ''); ax.set_xlim(-1, 1)
        ax.xaxis.set_major_formatter(dec(1)); ax.yaxis.set_major_formatter(dec(2)); print('h31', c, r.hps, 'R =', float(net.curvature().detach()), r.file)
    fig.tight_layout(); save(fig, 'h3_1')


def h41():
    x, _ = clean(load_raw('data/raw/CLN_SG_V2.xlsx')); fig, axs = plt.subplots(3, 1, figsize=(7, 4.6), sharex=True)
    for ax, (c, t) in zip(axs, [('Doduc_vao_nha_may', 'Độ đục tại nhà máy'), ('Man_song_saigon', 'Độ mặn tại trạm sông'), ('pH_vao_nha_may', 'pH tại nhà máy')]):
        ax.plot(x.index, x[c], color=C[0], lw=.9); ax.set_title(t, loc='left', color=INK); style(ax); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        if c.startswith('pH'): ax.yaxis.set_major_formatter(dec(1))
        ax.set_xlim(x.index[0], x.index[-1]); ax.axvspan(pd.Timestamp('2020-01-01'), x.index[-1], color='#f3f3f3', zorder=0, lw=0)
    axs[0].text(pd.Timestamp('2020-01-15'), axs[0].get_ylim()[1] * .9, 'giai đoạn dùng để kiểm tra', fontsize=8, color=INK2); fig.supylabel('Giá trị đo (đơn vị của bộ dữ liệu)', fontsize=9, color=INK2)
    fig.tight_layout(); save(fig, 'h4_1')


def h42():
    fig, ax = plt.subplots(figsize=(7, 2.7)); d0 = pd.Timestamp('2017-02-01'); T = lambda s: mdates.date2num(pd.Timestamp(s))
    for k, f in enumerate(folds(None)):
        d = data(f['name'], 'main'); D = lambda i: mdates.date2num(d0 + pd.Timedelta(days=int(i))); y = 5 - k
        for a, b, c in [(d['tr'].min(), d['tr'].max(), C[0]), (d['va'].min(), d['va'].max(), C[3]), (d['te'].min(), d['te'].max(), C[1])]: ax.barh(y, D(b) - D(a), left=D(a), color=c, height=.55)
        print(f['name'], *[(str((d0 + pd.Timedelta(days=int(q.min()))).date()), str((d0 + pd.Timedelta(days=int(q.max()))).date()), len(q)) for q in (d['tr'], d['va'], d['te'])])
    ax.set_yticks(range(6), [f['name'] for f in folds(None)][::-1]); style(ax, 'Ngày đầu tiên được dự báo', '', 'x'); ax.xaxis_date(); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y')); ax.set_xlim(T('2017-01-15'), T('2023-01-10'))
    for c, t in zip([C[0], C[3], C[1]], ['Huấn luyện', 'Validation (12 tháng)', 'Kiểm tra (nửa năm)']): ax.bar(0, 0, color=c, label=t)
    ax.legend(frameon=False, ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.0), fontsize=8.5); fig.tight_layout(); save(fig, 'h4_2')


def h43(R):
    cur = lambda c: np.mean([np.median(np.stack(x.rmse.tolist()), 0) for _, x in R[R.cfg == 'main|' + c].groupby('fold')], 0)
    fig, ax = plt.subplots(figsize=(6.6, 3.5)); h = np.arange(1, 31); ys = []; L = MAIN + [('Persistence|rec|', 'Persistence')]
    for c, l in L: y = cur(c); ax.plot(h, y, color=COL.get(l, INK2), lw=2 if l in COL else 1.4, ls='-' if l in COL else '--'); ys.append(y[-1]); print('h43', l, y[[0, 6, 13, 29]].round(3))
    style(ax, 'Chân trời h (ngày)', 'RMSE chuẩn hóa, trung bình 13 biến'); ax.set_xlim(1, 30); ax.set_ylim(.4, 1.6); ax.yaxis.set_major_formatter(dec(1)); ax.set_xticks([1, 5, 10, 14, 20, 25, 30]); ends(ax, ys, [l for _, l in L]); save(fig, 'h4_3')


def h44(R):
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True); h = np.arange(1, 31)
    for ax, (c, l) in zip(axs, [MAIN[1], MAIN[3], MAIN[4]]):
        g = R[(R.cfg == 'main|' + c) & ~R.diverged & R.mse_e.notna()]; f = lambda k: 100 * np.mean([np.mean(np.stack(x[k].tolist()), 0) for _, x in g.groupby('fold')], 0)
        e, p = f('mse_e'), f('mse_eps'); ax.fill_between(h, 0, p, color=C[0], lw=0, label='Sai số một bước'); ax.fill_between(h, p, e, color=C[1], lw=0, label='Lan truyền ròng'); ax.plot(h, p, color='white', lw=1.4)
        ax.set_title(f'{l} ({len(g)} lần chạy)', loc='left'); style(ax, 'Chân trời h (ngày)', 'MSE × 100' if ax is axs[0] else ''); ax.set_xlim(1, 30); ax.set_ylim(0, 28); print('h44', l, e[[0, 13, 29]].round(2), p[[0, 13, 29]].round(2))
    axs[0].legend(frameon=False, fontsize=8.5, loc='upper left'); fig.tight_layout(); save(fig, 'h4_4')


def h45(R):
    cf = [MAIN[0], MAIN[1], MAIN[3], MAIN[4], MAIN[5], ('KAN-cheb|rec|', 'KAN Chebyshev')]; fig, ax = plt.subplots(figsize=(6.6, 3.2)); h = np.arange(1, 31); ys = []
    for c, l in cf:
        g = R[R.cfg == 'main|' + c].copy(); g['sf'] = g.file.str.replace('jobs', 'sens').str.replace('.npz', '.npy'); g = g[g.sf.map(os.path.exists)]
        y = np.median([np.median([np.load(f) for f in x.sf], 0) for _, x in g.groupby('fold')], 0); ax.plot(h, y, color=COL[l], lw=2); ys.append(y[-1]); print('h45', l, y[[0, 6, 13, 29]].round(3))
    style(ax, 'Chân trời h (ngày)', 'Độ nhạy $S_h$'); ax.set_xlim(1, 30); ax.set_ylim(0); ax.yaxis.set_major_formatter(dec(2)); ax.set_xticks([1, 5, 10, 14, 20, 25, 30]); ends(ax, ys, [l for _, l in cf]); save(fig, 'h4_5')


def h46():
    def rd(f):
        o = {}
        for l in open(f, encoding='utf-8-sig'):
            m = re.match(r'\d+\s+(C\d\w?|X\d)\s+(\S+)\s+(\S+)\s+(h14|h1-30)\s+6\s+(.*)', l)
            if m: n = m[5].split(); o[(m[1], m[4])] = [float(q) for q in n[4:7]]
        return o
    A, B = rd('results/main/report_final_mse.txt'), rd('results/main/report_final_rel.txt')
    rows = [('C3', 'KAN gốc'), ('C4', 'KAN + L2'), ('C5', 'KAN + L1.5'), ('C5b', 'KAN + dropout'), ('X0', 'Ridge'), ('X1', 'KAN + phạt MIMO')]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
    for ax, hz, t in zip(axs, ['h1-30', 'h14'], ['(a) Trung bình h = 1–30', '(b) h = 14']):
        ax.axvline(0, color='#888888', lw=1)
        for k, (c, l) in enumerate(rows):
            for S, col, dy, mk, lb in [(A, C[0], .16, 'o', 'Thước đo chính'), (B, C[1], -.16, 's', 'Loss tương đối từng biến')]:
                e, lo, hi = S[(c, hz)]; ax.plot([lo, hi], [5 - k + dy] * 2, color=col, lw=2, solid_capstyle='round'); ax.plot(e, 5 - k + dy, mk, ms=6, color=col, mec='white', mew=.8, label=lb if k == 0 else None); print('h46', c, hz, lb, e, lo, hi)
        ax.set_yticks(range(6), [l for _, l in rows][::-1]); style(ax, 'ΔRMSE = phạt − đối chứng (âm: phạt tốt hơn)', '', 'x'); ax.set_title(t, loc='left'); ax.xaxis.set_major_formatter(dec(1)); ax.set_xlim(-.5, .15)
    hd, lb = axs[0].get_legend_handles_labels(); fig.tight_layout(); fig.legend(hd, lb, frameon=False, ncol=2, loc='lower center', bbox_to_anchor=(.55, .98), fontsize=8.5); save(fig, 'h4_6')


if __name__ == '__main__':
    pick = sys.argv[1:] or ['h11', 'h31', 'h41', 'h42', 'h43', 'h44', 'h45', 'h46']; needR = {'h31', 'h43', 'h44', 'h45'}
    if needR & set(pick): R = configs(load_meta('results/main', arrays=('rmse', 'mse_e', 'mse_eps'))); R = R[R.abl == 'main']
    for n in pick: globals()[n](R) if n in needR else globals()[n]()
