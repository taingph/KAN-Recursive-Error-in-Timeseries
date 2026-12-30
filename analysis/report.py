"""Báo cáo thực nghiệm chính: đọc <root>/jobs/*.npz do src/experiment.py ghi.
  - bảng h1/h7/h14/h30/h1–30 theo cấu hình (TB seed rồi TB fold) và theo fold; số lần phân kỳ;
  - cấu hình 'sel' = siêu tham số chọn theo fold bằng MSE rollout val TB seed;
  - DM–HLN trên loss TB seed, theo fold và gộp fold; bootstrap hai tầng seed × khối gốc;
    Holm trên họ xác nhận C3–C6.
Usage: python analysis/report.py results/main [--B 2000]
"""
import sys, os, argparse, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'src'), HERE]
from experiment import load_meta

FAMILY = [('C3', 'main|KAN+curv|rec|sel', 'main|KAN-bspline|rec|', 1), ('C4', 'main|KAN+curv|rec|sel', 'main|KAN+L2|rec|sel', 1),
          ('C5', 'main|KAN+curv|rec|sel', 'main|KAN+l15|rec|sel', 1), ('C5b', 'main|KAN+curv|rec|sel', 'main|KAN+drop|rec|sel', 1),
          ('C6', 'main|KAN+curv|rec|sel', 'ens:main|KAN-bspline|rec|', 2)]


def configs(R):
    """Thêm cột cfg; với cấu hình có lưới, thêm bản '…|sel' gồm đúng các dòng của giá trị được val chọn ở từng fold."""
    R = R.copy(); R['base'] = R.abl + '|' + R.model + '|' + R.strat
    # khám phá xL2: gộp lưới L2 chính với wd 1e-3 thêm sau -> cấu hình 'xL2|KAN+L2|rec|sel' chọn trên lưới 4 mức
    x = R[(R.abl == 'main') & (R.model == 'KAN+L2')].assign(abl='xL2', base='xL2|KAN+L2|rec')
    R = pd.concat([R, x], ignore_index=True); R['cfg'] = R.base + '|' + R.hps
    sel = []
    for (b, f), g in R[R.abl != 'A8boot'].groupby(['base', 'fold']):
        hv = g.groupby('hps')['val'].mean()
        if len(hv) > 1: sel.append(g[g.hps == hv.idxmin()].assign(cfg=b + '|sel'))
    return pd.concat([R] + sel, ignore_index=True)


def seed_loss(R, cfg, fold):
    """Loss theo gốc (n, H) TB seed của một cấu hình. 'ens:<cfg>' = loss của dự báo TB seed 0–4 (ensemble 5 seed);
    'ens5-9:<cfg>' = ensemble seed 5–9 (ensemble rời thứ hai)."""
    if cfg.startswith('ens'):
        rg, c = cfg[3:].split(':', 1); lo, hi = map(int, (rg or '0-4').split('-'))
        g = R[(R.cfg == c) & (R.fold == fold) & R.seed.between(lo, hi)]
        if g.empty: return None
        from experiment import data, loss_orig
        d = data(fold, g.abl.iloc[0]); return loss_orig(d, np.mean([np.load(f)['P'] for f in g.file], 0), d['te'])
    g = R[(R.cfg == cfg) & (R.fold == fold)]
    return None if g.empty else np.mean(np.stack(g['loss'].tolist()), 0)


def dm_hln(dl, h):
    """Diebold–Mariano với hiệu chỉnh Harvey–Leybourne–Newbold (1997). dl: chuỗi chênh lệch loss theo gốc liên tiếp.
    Phương sai dài hạn Newey–West (Bartlett), băng thông h (gốc chồng lấn ít nhất h−1 ngày). Trả (t, p hai phía)."""
    dl = dl[~np.isnan(dl)]; n = len(dl); u = dl - dl.mean()
    lrv = u @ u / n + 2 * sum((1 - k / (h + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, h + 1))
    t = dl.mean() / np.sqrt(lrv / n) * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return t, 2 * stats.t.sf(abs(t), n - 1)


def dm_pooled(R, a, b, hz):
    rows = []
    for f in sorted(R.fold.unique()):
        A, B = seed_loss(R, a, f), seed_loss(R, b, f)
        if A is None or B is None: continue
        h = 14 if hz == 'h14' else 30; dl = (A[:, 13] - B[:, 13]) if hz == 'h14' else (A.mean(1) - B.mean(1))
        t, p = dm_hln(dl, h); dl = dl[~np.isnan(dl)]; u = dl - dl.mean(); n = len(dl)
        lrv = u @ u / n + 2 * sum((1 - k / (h + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, h + 1))
        rows.append(dict(fold=f, n=n, d=dl.mean(), v=lrv / n, t=t, p=p))
    if not rows: return None
    D = pd.DataFrame(rows); N = D.n.sum(); m = (D.n * D.d).sum() / N; se = np.sqrt((D.n ** 2 * D.v).sum()) / N
    z = m / se; return dict(folds=len(D), dbar=m, se=se, z=z, p_one=stats.norm.cdf(z), p_two=2 * stats.norm.sf(abs(z)))


def boot2(R, a, b, hz, B=2000, block=30, seed=0):
    """Bootstrap hai tầng: (1) lấy lại seed có hoàn lại, độc lập cho A và B; (2) block bootstrap vòng gốc test trong từng fold.
    Thống kê: Δ RMSE gộp = TB fold của √(TB gốc ℓ) (A) − (B). Trả (ước lượng, CI 2,5%, 97,5%)."""
    rng = np.random.default_rng(seed); est, bs = [], []
    per = []
    for f in sorted(R.fold.unique()):
        LA = [np.stack(R[(R.cfg == a) & (R.fold == f)]['loss'].tolist())]; LB = [np.stack(R[(R.cfg == b) & (R.fold == f)]['loss'].tolist())]
        if not len(LA[0]) or not len(LB[0]): continue
        sel = (lambda L: L[:, :, 13]) if hz == 'h14' else (lambda L: L.mean(2)); per.append((sel(LA[0]), sel(LB[0])))  # (S, n)
    if not per: return None
    stat = lambda XA, XB: np.mean([np.sqrt(np.nanmean(x)) - np.sqrt(np.nanmean(y)) for x, y in zip(XA, XB)])
    est = stat([x.mean(0) for x, _ in per], [y.mean(0) for _, y in per])
    SA, SB = per[0][0].shape[0], per[0][1].shape[0]
    for _ in range(B):
        ia, ib = rng.integers(0, SA, SA), rng.integers(0, SB, SB); XA, XB = [], []
        for x, y in per:
            n = x.shape[1]; k = -(-n // block); o = ((rng.integers(0, n, k)[:, None] + np.arange(block)) % n).ravel()[:n]
            XA.append(x[ia][:, o].mean(0)); XB.append(y[ib][:, o].mean(0))
        bs.append(stat(XA, XB))
    lo, hi = np.percentile(bs, [2.5, 97.5]); return dict(est=est, lo=lo, hi=hi)


def clip_diverged(R):
    """Cấu hình (abl|mô hình|chiến lược) có ≥ 1 job phân kỳ -> loss của mọi job của nó được cắt ở
    10 × loss Persistence cùng fold (theo từng gốc, từng h) trước khi kiểm định. Bảng RMSE không đổi."""
    R = R.copy(); P = {r.fold: r.loss for r in R[(R.model == 'Persistence') & (R.abl == 'main')].itertuples()}
    base = R.abl + '|' + R.model + '|' + R.strat; bad = set(base[R.diverged])
    for i in R.index[base.isin(bad)]:
        R.at[i, 'loss'] = np.minimum(R.at[i, 'loss'], 10 * P[R.at[i, 'fold']])
    if bad: print('cắt loss ở 10 × Persistence cho:', sorted(bad))
    return R


def rel_loss(R):
    """Độ nhạy cho kiểm định: ℓ_rel(t, h) = TB biến của e²_v / MSE_Persistence,v (cùng fold) — mỗi biến có trọng số như nhau
    về mặt 'khó', để vài biến lệch phân phối (vd. Dodan 2020H1) không chi phối ℓ."""
    from experiment import data
    R = R.copy(); cache = {}
    def e2(fold, abl, P):
        d = data(fold, abl); te = d['te']; j = te[:, None] + np.arange(P.shape[1]); m = P.shape[-1]
        X = d['sc'].inverse(P.reshape(-1, m)).reshape(P.shape)
        return np.where(d['M'][j], ((X - d['X'][j]) / d['sd']) ** 2, np.nan)
    for i, r in R.iterrows():
        if (r.fold, r.abl) not in cache:
            d = data(r.fold, r.abl); cache[(r.fold, r.abl)] = np.nanmean(e2(r.fold, r.abl, np.repeat(d['Z'][d['te'] - 1][:, None], 30, 1)), (0, 1))
        R.at[i, 'loss'] = np.nanmean(e2(r.fold, r.abl, np.load(r.file)['P']) / cache[(r.fold, r.abl)], 2)
    return R


def mcs_table(R, hz, abl='main', size=0.10, reps=2000, block=30):
    """Model Confidence Set (Hansen, Lunde & Nason 2011) cho bảng RQ3: mỗi cấu hình (bản 'sel' nếu có lưới),
    loss TB seed theo gốc, nối 6 fold theo thứ tự thời gian (các khối test không chồng lấn); T_max, bootstrap dừng khối 30."""
    from arch.bootstrap import MCS
    C = R[(R.abl == abl) & ~R.cfg.str.contains(r'\|(?:wd|lam|p)=')]
    cols = {}
    for cfg in sorted(C.cfg.unique()):
        parts = [seed_loss(R, cfg, f) for f in sorted(R.fold.unique())]
        if any(p is None for p in parts): continue
        cols[cfg.split('|', 1)[1]] = np.concatenate([(p[:, 13] if hz == 'h14' else p.mean(1)) for p in parts])
    L = pd.DataFrame(cols).dropna()
    m = MCS(L, size=size, reps=reps, block_size=block, method='max', bootstrap='stationary', seed=0); m.compute()
    out = m.pvalues.rename(columns={'Pvalue': 'p_MCS'}); out['trong_MCS'] = out.index.isin(m.included); out['loss_TB'] = L.mean()[out.index]
    return out.sort_values('loss_TB'), len(L)


def e1(R, kan, mlp, hz, B=2000, block=30, seed=0):
    """E1: (Δ_KAN − Δ_MLP), Δ = MSE đệ quy − MSE MIMO cùng kiến trúc (loss ℓ, TB gốc, TB fold).
    CI 95% bootstrap hai tầng: seed lấy lại độc lập cho 4 cấu hình; khối gốc 30 ngày dùng chung trong fold."""
    rng = np.random.default_rng(seed); cf = [f'main|{kan}|rec|', f'main|{kan}|mimo|', f'main|{mlp[0]}|rec|{mlp[1]}', f'main|{mlp[0]}|mimo|{mlp[1]}']
    per = []
    for f in sorted(R.fold.unique()):
        L = [np.stack(R[(R.cfg == c) & (R.fold == f)].loss.tolist()) for c in cf]
        per.append([(x[:, :, 13] if hz == 'h14' else x.mean(2)) for x in L])
    st = lambda X: np.mean([(np.nanmean(a) - np.nanmean(b)) - (np.nanmean(c) - np.nanmean(d)) for a, b, c, d in X])
    est = st([[x.mean(0) for x in p] for p in per]); bs = []
    for _ in range(B):
        ix = [rng.integers(0, len(x), len(x)) for x in per[0]]; X = []
        for p in per:
            n = p[0].shape[1]; o = ((rng.integers(0, n, -(-n // block))[:, None] + np.arange(block)) % n).ravel()[:n]
            X.append([x[i][:, o].mean(0) for x, i in zip(p, ix)])
        bs.append(st(X))
    lo, hi = np.percentile(bs, [2.5, 97.5]); return dict(est=est, lo=lo, hi=hi, seeds=[len(x) for x in per[0]])


def holm(p):
    """Holm–Bonferroni: p đã hiệu chỉnh (bước xuống, đơn điệu)."""
    p = np.asarray(p, float); o = np.argsort(p); adj = np.empty_like(p); run = 0
    for r, i in enumerate(o): run = max(run, min(1, (len(p) - r) * p[i])); adj[i] = run
    return adj


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--B', type=int, default=2000)
    ap.add_argument('--pair', action='append', default=[], help='"cfgA;cfgB" — thêm cặp DM/bootstrap khám phá')
    ap.add_argument('--e1', action='store_true', help='E1: Δ_KAN − Δ_MLP với CI bootstrap hai tầng')
    ap.add_argument('--mcs', action='store_true', help='Model Confidence Set cho bảng RQ3')
    ap.add_argument('--drop-folds', default='', help='độ nhạy: bỏ các fold này, vd. 2020H1')
    ap.add_argument('--max-seed', type=int, default=9, help='4: chỉ dùng seed 0–4 cho mọi cấu hình')
    ap.add_argument('--loss', default='mse', choices=['mse', 'rel'], help='rel: độ nhạy, MSE từng biến chia MSE Persistence của biến đó')
    a = ap.parse_args(); R = load_meta(a.root, arrays=('rmse', 'loss'))
    print(f'{len(R)} job đã xong trong {a.root}')
    R = R[R.seed <= a.max_seed].reset_index(drop=True)
    if a.drop_folds: R = R[~R.fold.isin(a.drop_folds.split(','))].reset_index(drop=True)
    if a.loss == 'rel': R = rel_loss(R[R.abl.isin(['main', 'xL2'])].reset_index(drop=True))
    R = clip_diverged(R); R = configs(R); hc = [f'h{h}' for h in range(1, 31)]
    for h in range(30): R[hc[h]] = R.rmse.map(lambda r: r[h])
    R = R.assign(**{'h1-30': R[hc].mean(1)})
    S = R.groupby(['cfg', 'fold'])[hc + ['h1-30', 'diverged', 'epochs', 'sec']].mean().reset_index()
    T = S.groupby('cfg')[['h1', 'h7', 'h14', 'h30', 'h1-30', 'epochs', 'sec']].mean()
    T['h1-30_trungvi'] = R.groupby(['cfg', 'fold'])['h1-30'].median().groupby('cfg').mean()
    T['n_job'] = R.groupby('cfg').size(); T['phan_ky'] = R.groupby('cfg').diverged.sum()
    pd.set_option('display.width', 250); print(T.round(3).sort_values('h1-30').to_string())
    print(S.pivot(index='cfg', columns='fold', values='h1-30').round(3).to_string())
    rows = []
    for name, A, B, side in FAMILY + [(f'X{i}', *p.split(';'), 2) for i, p in enumerate(a.pair)]:
        for hz in ['h14', 'h1-30']:
            dm = dm_pooled(R, A, B, hz)
            if dm is None: continue
            bt = boot2(R, A, B, hz, a.B) if not B.startswith('ens') else None
            rows.append(dict(test=name, A=A, B=B, hz=hz, **dm, p=dm['p_one'] if side == 1 else dm['p_two'],
                             **({f'boot_{k}': v for k, v in bt.items()} if bt else {})))
    if rows:
        D = pd.DataFrame(rows); fam = D.test.str.match(r'C\d'); D.loc[fam, 'p_holm'] = holm(D.loc[fam, 'p'])
        print(D.drop(columns=['p_one', 'p_two']).round(4).to_string())
    if a.e1:
        for mlp in [('MLP', 'wd=0.0001'), ('MLP', 'sel')]:
            for hz in ['h14', 'h1-30']:
                r = e1(R, 'KAN-bspline', mlp, hz, a.B); print(f'E1 KAN-bspline − MLP {mlp[1]:10s} {hz:6s} ΔΔ = {r["est"]:+.4f} CI ({r["lo"]:+.4f}; {r["hi"]:+.4f}) seed {r["seeds"]}')
    if a.mcs:
        for hz in ['h14', 'h1-30']:
            M, n = mcs_table(R, hz); print(f'\nMCS (α = 0,10, T_max), {hz}, {n} gốc, loss={a.loss}:'); print(M.round(4).to_string())
