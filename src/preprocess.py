"""Tiền xử lý dữ liệu PA2 (nước thô sông Sài Gòn) — Giai đoạn 3. Quyết định và bằng chứng: docs/phase3_data.md.

Quy trình (mọi bước đều tất định, không có tham số học từ tập test):
  1. load_raw  : đọc xlsx, 13 biến, cắt từ 01/02/2017 (tháng 1/2017 là chế độ đo khác + 8/13 biến thiếu).
  2. clean     : giá trị 0 -> thiếu (mọi biến); gai đơn ngày (|bước nhảy| > K_SPIKE * độ lệch chuẩn bền của sai phân,
                 hai chiều ngược dấu) -> thiếu. Trả về mã lý do cho từng ô bị loại.
  3. mask      : M = ô quan sát được sau làm sạch. Ô nội suy chỉ dùng làm ĐẦU VÀO, không bao giờ làm mục tiêu loss/metric.
  4. impute    : điền nhân quả = hồi quy cùng ngày trên 12 biến khác + LOCF phần dư (hệ số fit trên train của fold).
  5. folds     : rolling-origin mở rộng, 6 khối test nửa năm 2020H1..2022H2, val = 12 tháng ngay trước test.
  6. Scaler    : log cho biến lệch phải (LOG_VARS) rồi min-max theo train về [-1, 1]; fit chỉ trên ô quan sát của train.

Chạy self-check:  uv run --no-project --with pandas --with openpyxl --with numpy python src/preprocess.py data/raw/CLN_SG_V2.xlsx
"""
import sys, numpy as np, pandas as pd

VARS = ['pH_Song_SG', 'Man_song_saigon', 'NH3_song_sai_gon', 'pH_vao_nha_may', 'Doduc_vao_nha_may',
        'Mn_vao_nha_may', 'Fe_vao_nha_may', 'Mau_vao_nha_may_BK', 'Mau_vao_nha_may_thuc', 'SS_vao_nha_may',
        'Dodan_vao_nha_may', 'NH3_vao_nha_may', 'DO_vao_nha_may']
START, END = '2017-02-01', '2022-12-31'
K_SPIKE = 6.0
# biến có độ lệch (skew) thô > 1 và dương; log đưa skew về |.| < 0,8 (bằng chứng: docs mục 5)
LOG_VARS = ['Man_song_saigon', 'NH3_song_sai_gon', 'Doduc_vao_nha_may', 'Mau_vao_nha_may_BK',
            'Mau_vao_nha_may_thuc', 'SS_vao_nha_may', 'Dodan_vao_nha_may']
H_MAX = 30  # rollout dài nhất; dùng để purge cửa sổ mục tiêu chồng lấn ranh giới


def load_raw(xlsx, start=START, end=END):
    d = pd.read_excel(xlsx).set_index('Ngay')
    d.columns = d.columns.str.strip()
    d = d.loc[start:end, VARS].astype(float)
    assert d.index.to_series().diff().dropna().eq(pd.Timedelta('1D')).all(), 'chuỗi ngày không liên tục'
    return d


def clean(raw, k_spike=K_SPIKE):
    """Trả về (x, reason): x có NaN ở ô thiếu/loại; reason ∈ {'', 'nan', 'zero', 'spike'}."""
    x = raw.copy()
    reason = pd.DataFrame('', index=x.index, columns=x.columns)
    reason[x.isna()] = 'nan'
    reason[x == 0] = 'zero'
    x = x.mask(x == 0)
    for c in x.columns:
        s = x[c] if c.startswith('pH') else np.log(x[c])  # thang log: bước nhảy tương đối cho biến dương
        a, b = s - s.shift(1), s.shift(-1) - s
        sc = 1.4826 * (a - a.median()).abs().median()
        spike = (np.minimum(a.abs(), b.abs()) > k_spike * sc) & (np.sign(a) != np.sign(b))
        reason.loc[spike, c] = 'spike'
        x.loc[spike, c] = np.nan
    return x, reason


def impute(x, fit_end):
    """Điền ô thiếu NHÂN QUẢ (chỉ dùng quá khứ và cùng ngày): x̂_c(t) = hồi quy của c trên 12 biến còn lại tại t
    + phần dư quan sát gần nhất trước t (LOCF phần dư). Hệ số hồi quy fit trên các ngày <= fit_end (train của fold).
    Làm trên thang log cho biến không phải pH để luôn dương. Bằng chứng chọn phương pháp: docs mục 3 (E1, E4)."""
    g = x.copy()
    nonph = [c for c in x.columns if not c.startswith('pH')]
    g[nonph] = np.log(g[nonph])
    base = g.ffill().bfill()  # bfill chỉ chạm vài ngày đầu chuỗi, trước mọi gốc dự báo
    fit = (x.index <= pd.Timestamp(fit_end))
    out = g.copy()
    for c in x.columns:
        A = np.c_[base.drop(columns=c).values, np.ones(len(x))]
        ok = fit & g[c].notna().values
        b = np.linalg.lstsq(A[ok], g[c].values[ok], rcond=None)[0]
        pred = A @ b
        res = (g[c] - pred).ffill().bfill()
        out[c] = g[c].fillna(pd.Series(pred, index=x.index) + res)
    out[nonph] = np.exp(out[nonph])
    return out


def folds(dates, test_years=(2020, 2021, 2022), val_months=12):
    """Rolling-origin mở rộng. Mỗi fold: (name, train_end, val_end, test_end) — ranh giới là ngày cuối (bao gồm)."""
    out = []
    for y in test_years:
        for h, (a, b) in enumerate([('01-01', '06-30'), ('07-01', '12-31')]):
            t0 = pd.Timestamp(f'{y}-{a}')
            v0 = t0 - pd.DateOffset(months=val_months)
            out.append(dict(name=f'{y}H{h + 1}', train_end=v0 - pd.Timedelta('1D'),
                            val_end=t0 - pd.Timedelta('1D'), test_end=pd.Timestamp(f'{y}-{b}')))
    return out


def fold_indices(dates, f, L, h_max=H_MAX):
    """Chỉ số gốc dự báo t (dự báo x[t..t+h-1] từ x[t-L..t-1]).
    Purge: cửa sổ mục tiêu của train/val không được vượt qua ranh giới tập kế tiếp.
    Test: mọi ngày trong khối test có đủ h_max bước sự thật trong dữ liệu."""
    n = len(dates)
    i_tr = int((dates <= f['train_end']).sum()); i_va = int((dates <= f['val_end']).sum())
    i_te = int((dates <= f['test_end']).sum())
    tr = np.arange(L, i_tr - h_max + 1)
    va = np.arange(i_tr, i_va - h_max + 1)
    te = np.arange(i_va, min(i_te, n - h_max + 1))
    return tr, va, te, i_tr


class Scaler:
    """log (LOG_VARS) -> min-max của train về [-1, 1]. fit trên ô quan sát (M) của các ngày train."""
    def __init__(self, cols, log_vars=LOG_VARS):
        self.cols, self.log = list(cols), np.array([c in log_vars for c in cols])
    def _g(self, X):
        X = np.array(X, dtype=float, copy=True); X[:, self.log] = np.log(X[:, self.log]); return X
    def fit(self, X, M):
        G = np.where(M, self._g(X), np.nan)
        self.lo, self.hi = np.nanmin(G, 0), np.nanmax(G, 0); return self
    def transform(self, X):
        return 2 * (self._g(X) - self.lo) / (self.hi - self.lo) - 1
    def inverse(self, Z):
        G = (np.asarray(Z) + 1) / 2 * (self.hi - self.lo) + self.lo
        G[:, self.log] = np.exp(G[:, self.log]); return G


def build(xlsx, fold):
    """Dữ liệu cho một fold: X (đã điền, hồi quy fit trên train của fold), M (mask quan sát), reason, dates."""
    x, reason = clean(load_raw(xlsx))
    return dict(X=impute(x, fold['train_end']).values, M=x.notna().values, reason=reason, dates=x.index,
                cols=list(x.columns))


def _self_check(xlsx):
    raw = load_raw(xlsx); F = folds(raw.index); D = build(xlsx, F[0]); X, M, dates = D['X'], D['M'], D['dates']
    assert raw.shape == (2160, 13) and dates[0] == pd.Timestamp(START) and dates[-1] == pd.Timestamp(END)
    assert not np.isnan(X).any() and (X > 0).all(), 'còn NaN hoặc giá trị <= 0 sau nội suy'
    assert np.allclose(X[M], raw.values[M]), 'ô quan sát bị thay đổi'
    r = D['reason'].values
    assert (r[~M] != '').all() and (r[M] == '').all(), 'mask và mã lý do không khớp'
    # quy tắc số 0: sau khi loại, không còn giá trị dương nào sát 0 (< 15% trung vị) -> 0 tách rời phân phối
    xc = np.where(M, X, np.nan)
    assert (np.nanmin(xc, 0) > 0.15 * np.nanmedian(xc, 0)).all(), 'có giá trị dương sát 0: xem lại quy tắc số 0'
    counts = {k: int((r == k).sum()) for k in ['nan', 'zero', 'spike']}
    assert counts['spike'] < 0.002 * r.size, 'quy tắc gai loại quá nhiều điểm'
    # điền thiếu nhân quả: xóa toàn bộ tương lai sau một ngày bất kỳ không được làm đổi giá trị điền trước ngày đó
    x, _ = clean(raw); cut = pd.Timestamp('2021-10-10')  # giữa khoảng trống 04–17/10/2021 của trạm sông
    a = impute(x, F[0]['train_end']).loc[:cut]; b = impute(x.loc[:cut], F[0]['train_end'])
    assert np.allclose(a.values, b.values), 'điền thiếu dùng thông tin tương lai'
    # folds: không chồng lấn, mục tiêu train/val không vượt ranh giới
    L = 7
    for f in F:
        tr, va, te, i_tr = fold_indices(dates, f, L)
        i_va = int((dates <= f['val_end']).sum())
        assert tr.max() + H_MAX - 1 < i_tr and va.min() >= i_tr and va.max() + H_MAX - 1 < i_va and te.min() == i_va
        assert len(te) > 0
    # scaler: train quan sát nằm đúng [-1, 1]; inverse khớp
    f = F[0]; i_tr = int((dates <= f['train_end']).sum())
    sc = Scaler(D['cols']).fit(X[:i_tr], M[:i_tr]); Z = sc.transform(X)
    zt = Z[:i_tr][M[:i_tr]]
    assert np.isclose(zt.min(), -1) and np.isclose(zt.max(), 1)
    assert np.allclose(sc.inverse(Z), X)
    print('self-check OK |', f'{len(dates)} ngày', '| ô loại:', counts, '| fold:', [f['name'] for f in F])


if __name__ == '__main__':
    _self_check(sys.argv[1] if len(sys.argv) > 1 else 'data/raw/CLN_SG_V2.xlsx')
