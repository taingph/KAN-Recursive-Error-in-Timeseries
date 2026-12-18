"""Bằng chứng cho các quyết định Giai đoạn 3 (docs/phase3_data.md). Chạy ~2 phút, chỉ dùng Ridge/Persistence.
  E1  điền thiếu: che ngẫu nhiên khối quan sát dài g ngày, so sánh tuyến tính hai phía / LOCF / hồi quy nhân quả.
  E2  Ridge đệ quy trên 6 fold: bộ biến, log, cách điền thiếu, cửa sổ trễ L, mục tiêu sai phân, đặc trưng lịch/thủy triều.
  E3  chuẩn hóa: tỷ lệ val/test ngoài [-1, 1]; số ô hiệu dụng của lưới G=5 có/không log.
  E4  rò rỉ của nội suy hai phía: tỷ lệ gốc test có đầu vào nội suy từ khoảng trống kéo dài qua gốc.
  E5  chu kỳ triều cường–triều kém (14,765 ngày): R² trên phần cao tần, so với chu kỳ giả 13–16,5 ngày.
Usage: uv run --no-project --with pandas --with openpyxl --with numpy python pilots/phase3_evidence.py <xlsx> <out-dir>
"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from preprocess import VARS, LOG_VARS, load_raw, clean, impute, folds, fold_indices, Scaler

HS = [1, 7, 14, 30]
HALF_LUNAR = 29.530589 / 2  # chu kỳ triều cường–triều kém (ngày)
NEW_MOON = pd.Timestamp('2000-01-06')
rng = np.random.default_rng(0)


def linear_impute(x):
    return x.interpolate(method='time', limit_direction='both')


def e1_imputation(x):
    obs = x.notna(); fit_end = folds(x.index)[0]['train_end']; rows = []
    for g in [3, 7, 14, 30, 60, 100]:
        for c in VARS:
            err = {k: [] for k in ['linear_2phia', 'locf', 'hoiquy_nhanqua']}
            for _ in range(30):
                t = int(rng.integers(10, len(x) - g - 10))
                if not obs[c].iloc[t - 1:t + g + 1].all(): continue
                s = x.copy(); truth = s[c].iloc[t:t + g].values.copy(); s.iloc[t:t + g, VARS.index(c)] = np.nan
                cand = [linear_impute(s[[c]])[c].iloc[t:t + g].values, np.repeat(s[c].iloc[t - 1], g),
                        impute(s, fit_end)[c].iloc[t:t + g].values]
                for k, v in zip(err, cand): err[k].append(np.sqrt(np.mean((v - truth) ** 2)) / x[c].std())
            rows.append(dict(gap=g, var=c, **{k: np.mean(v) for k, v in err.items()}))
    R = pd.DataFrame(rows)
    return R, R.groupby('gap')[['linear_2phia', 'locf', 'hoiquy_nhanqua']].mean()


def exo(dates, idx, kind):
    if kind == 'none': return np.zeros((len(idx), 0))
    d = dates[idx]; w = 2 * np.pi * d.dayofyear.values / 365.25
    E = [np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w)]
    if kind == 'year+tide':
        u = 2 * np.pi * ((d - NEW_MOON).days.values / HALF_LUNAR); E += [np.sin(u), np.cos(u)]
    return np.stack(E, 1)


def ridge_run(x, cols, L=7, cal='none', log=True, delta=False, imp='causal', hmax=30):
    """Ridge 1 bước + rollout đệ quy; RMSE theo std-train của giá trị gốc, chỉ trên ô quan sát."""
    out = []; dates = x.index; x = x[cols]; M = x.notna().values; m = len(cols)
    for f in folds(dates):
        X = (impute(x, f['train_end']) if imp == 'causal' else linear_impute(x)).values
        tr, va, te, i_tr = fold_indices(dates, f, L)
        sc = Scaler(cols, LOG_VARS if log else []).fit(X[:i_tr], M[:i_tr]); Z = sc.transform(X)
        sd = np.array([X[:i_tr][M[:i_tr, j], j].std() for j in range(m)])
        A = lambda idx: np.c_[np.stack([Z[t - L:t][::-1].ravel() for t in idx]), exo(dates, idx, cal), np.ones(len(idx))]
        Y = lambda idx: Z[idx] - (Z[idx - 1] if delta else 0)
        Atr, Ava, Ytr, Yva = A(tr), A(va), Y(tr), Y(va)
        best = None
        for lam in [1e-2, 1e-1, 1, 10, 100]:
            W = np.zeros((Atr.shape[1], m))
            for j in range(m):  # mỗi đầu ra chỉ học trên mục tiêu quan sát được
                r = M[tr, j]; a = Atr[r]
                W[:, j] = np.linalg.solve(a.T @ a + lam * np.eye(a.shape[1]), a.T @ Ytr[r, j])
            v = np.nanmean(np.where(M[va], (Ava @ W - Yva) ** 2, np.nan))
            if best is None or v < best[0]: best = (v, W)
        W = best[1]
        Zh = np.stack([Z[t - L:t] for t in te]); P = []
        for h in range(hmax):
            a = np.c_[Zh[:, ::-1].reshape(len(te), -1), exo(dates, te + h, cal), np.ones(len(te))]
            p = a @ W + (Zh[:, -1] if delta else 0); P.append(p); Zh = np.concatenate([Zh[:, 1:], p[:, None]], 1)
        P = sc.inverse(np.stack(P, 1).reshape(-1, m)).reshape(len(te), hmax, m)
        T = np.stack([X[t:t + hmax] for t in te]); Mt = np.stack([M[t:t + hmax] for t in te])
        base = {'model': P, 'persistence': np.repeat(np.stack([X[t - 1] for t in te])[:, None], hmax, 1),
                'train_mean': np.broadcast_to(np.nanmean(np.where(M[:i_tr], X[:i_tr], np.nan), 0), P.shape)}
        for name, Q in base.items():
            rm = np.sqrt(np.nanmean(np.where(Mt, ((Q - T) / sd) ** 2, np.nan), 0))  # (H, m)
            out += [dict(fold=f['name'], who=name, var=c, **{f'h{h}': rm[h - 1, j] for h in HS}) for j, c in enumerate(cols)]
    return pd.DataFrame(out)


def e3_scaling(x):
    rows = []; dates = x.index; M = x.notna().values
    for f in folds(dates):
        X = impute(x, f['train_end']).values
        _, va, _, i_tr = fold_indices(dates, f, 7); i_te = int((dates <= f['test_end']).sum())
        for log in [False, True]:
            sc = Scaler(VARS, LOG_VARS if log else []).fit(X[:i_tr], M[:i_tr]); Z = sc.transform(X)
            zt = np.where(M[va[0]:i_te], Z[va[0]:i_te], np.nan); ztr = np.where(M[:i_tr], Z[:i_tr], np.nan)
            for j, c in enumerate(VARS):  # số ô hiệu dụng của lưới G=5 trên [-1,1] = exp(entropy)
                h = np.histogram(ztr[:, j][~np.isnan(ztr[:, j])], bins=5, range=(-1, 1))[0]; p = h / h.sum(); p = p[p > 0]
                rows.append(dict(fold=f['name'], log=log, var=c, outside_valtest=np.nanmean(np.abs(zt[:, j]) > 1),
                                 max_abs_z=np.nanmax(np.abs(zt[:, j])), eff_cells=np.exp(-(p * np.log(p)).sum())))
    return pd.DataFrame(rows)


def e4_leak(x, L=7):
    """Nội suy hai phía dùng giá trị SAU ô thiếu; gốc t bị rò rỉ nếu [t-L, t) chứa ô thiếu có khoảng trống kết thúc >= t."""
    miss = x.isna().values; n = len(x); gap_end = np.full(miss.shape, -1)
    for j in range(miss.shape[1]):
        e = -1
        for i in range(n - 1, -1, -1):
            e = (e if e >= 0 else i) if miss[i, j] else -1; gap_end[i, j] = e
    rows = []
    for f in folds(x.index):
        _, _, te, _ = fold_indices(x.index, f, L)
        rows.append(dict(fold=f['name'], share_origins_leaky=np.mean([(miss[t - L:t] & (gap_end[t - L:t] >= t)).any() for t in te])))
    return pd.DataFrame(rows)


def e5_tide(x):
    """R² của sin/cos chu kỳ P trên phần cao tần (trừ trung bình trượt 31 ngày). Khóa theo Mặt Trăng nếu đỉnh ở 14,765."""
    dd = (x.index - NEW_MOON).days.values; rows = []
    for c in VARS:
        s = x[c] if c.startswith('pH') else np.log(x[c])
        hp = (s - s.rolling(31, center=True, min_periods=10).mean()).values; ok = ~np.isnan(hp); r = {}
        for P in [13.0, 14.0, HALF_LUNAR, 15.5, 16.5]:
            u = 2 * np.pi * dd / P; A = np.c_[np.sin(u), np.cos(u), np.ones(len(u))][ok]
            e = hp[ok] - A @ np.linalg.lstsq(A, hp[ok], rcond=None)[0]; r[f'P={P:.3f}'] = 1 - e.var() / hp[ok].var()
        rows.append(dict(var=c, **r))
    return pd.DataFrame(rows).set_index('var')


def main(xlsx, out):
    os.makedirs(out, exist_ok=True)
    x, reason = clean(load_raw(xlsx))
    R1, s1 = e1_imputation(x); R1.to_csv(f'{out}/p3_e1_imputation.csv', index=False)
    print('E1 RMSE điền thiếu (đơn vị std), TB 13 biến:\n', s1.round(3), flush=True)
    print('E1 theo biến, gap=30:\n', R1[R1.gap == 30].set_index('var').drop(columns='gap').round(3), flush=True)

    no = lambda *v: [c for c in VARS if c not in v]
    runs = {'base': {}, 'nolog': dict(log=False), 'linear_impute': dict(imp='linear'),
            '-DO': dict(cols=no('DO_vao_nha_may')), '-Mau_thuc': dict(cols=no('Mau_vao_nha_may_thuc')),
            '-DO-Mau_thuc': dict(cols=no('DO_vao_nha_may', 'Mau_vao_nha_may_thuc')),
            'L15': dict(L=15), 'delta': dict(delta=True), 'cal_year': dict(cal='year'),
            'cal_year+tide': dict(cal='year+tide'), 'L15+delta+cal_tide': dict(L=15, delta=True, cal='year+tide')}
    allr = []
    for name, kw in runs.items():
        r = ridge_run(x, kw.pop('cols', VARS), **kw); r['run'] = name; allr.append(r)
        print(f'  ran {name}', flush=True)
    R2 = pd.concat(allr); R2.to_csv(f'{out}/p3_e2_ridge.csv', index=False)
    common = no('DO_vao_nha_may', 'Mau_vao_nha_may_thuc'); hc = [f'h{h}' for h in HS]
    C = R2[R2['var'].isin(common)]
    print('E2 Ridge đệ quy, RMSE TB trên 11 biến chung và 6 fold:')
    print(C[C.who == 'model'].groupby('run')[hc].mean().reindex(runs).round(3))
    print('   baseline:'); print(C[C.run == 'base'].groupby('who')[hc].mean().round(3))
    print('E2 theo fold, h14, 11 biến chung:')
    print(C[C.who == 'model'].pivot_table(index='run', columns='fold', values='h14').reindex(runs).round(3))
    print(C[(C.run == 'base') & (C.who != 'model')].pivot_table(index='who', columns='fold', values='h14').round(3))
    print('E2 theo biến (run base) h1/h14: model | persistence | train_mean')
    print(R2[R2.run == 'base'].pivot_table(index='var', columns='who', values=['h1', 'h14']).round(3))

    R3 = e3_scaling(x); R3.to_csv(f'{out}/p3_e3_scaling.csv', index=False)
    print('E3 ngoài [-1,1] (TB fold), |z| lớn nhất, số ô hiệu dụng G=5:')
    print(R3.groupby(['var', 'log'])[['outside_valtest', 'max_abs_z', 'eff_cells']].mean().unstack().round(3))
    print(R3.groupby(['fold', 'log'])[['outside_valtest', 'max_abs_z']].mean().unstack().round(3))

    R4 = e4_leak(x); R4.to_csv(f'{out}/p3_e4_leak.csv', index=False)
    print('E4 rò rỉ nội suy hai phía:\n', R4.round(3))
    R5 = e5_tide(x); R5.to_csv(f'{out}/p3_e5_tide.csv')
    print('E5 R² chu kỳ triều trên phần cao tần:\n', R5.round(3))
    print('done')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
