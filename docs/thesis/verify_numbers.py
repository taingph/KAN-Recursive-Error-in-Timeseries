"""Đối chiếu số liệu trong luận văn với file kết quả gốc. Chạy từ gốc repo:
uv run --no-project --with pandas --with numpy --with openpyxl python -X utf8 docs/thesis/verify_numbers.py
(thêm --with scipy --with torch cho phần đọc lần chạy)
Ghi docs/thesis/doi_chieu_so_lieu.csv; in các chỗ lệch và các con số trong bài chưa có dòng đối chiếu."""
import re, sys, json, glob, numpy as np, pandas as pd
sys.path[:0] = ['src', 'pilots']
T, M = 'docs/thesis/', 'results/main/'
rd = lambda f: open(f, encoding='utf-8-sig').read()
CH = {f: rd(T + f) for f in ['00_tom_tat.md', '01_mo_dau.md', '02_tong_quan.md', '03_phuong_phap.md', '04_thuc_nghiem.md', '05_thao_luan.md', '06_ket_luan.md']}
rows, bad = [], []


def num(s): return float(re.sub(r'[\s\u00a0]', '', s).replace('{,}', ',').replace('−', '-').replace('+', '').replace(',', '.').replace('%', ''))
def dec(s): s = s.replace('{,}', ','); return len(re.sub(r'\D', '', s.split(',')[1])) if ',' in s else 0


def add(loc, what, shown, true, src):
    """shown: chuỗi trong bài; true: giá trị nguồn. Khớp nếu sai khác <= nửa đơn vị cuối (cộng sai số làm tròn của nguồn)."""
    ok = abs(num(shown) - true) <= .5 * 10 ** -dec(shown) + 6e-4 * (dec(shown) >= 2) + 1e-9 if true == true else False
    rows.append((loc, what, shown, f'{true:.6g}'.replace('.', ','), src, 'khớp' if ok else 'LỆCH'))
    if not ok: bad.append(rows[-1])


def md_table(ch, title):
    t = CH[ch].split(title)[1]
    out = []
    for l in t[t.index('\n|'):].strip().split('\n'):
        if not l.startswith('|'): break
        out.append([c.strip().strip('*') for c in l.strip('|').split('|')])
    return out[0], out[2:]


# ---------- đọc nguồn
mse, rel = rd(M + 'report_final_mse.txt'), rd(M + 'report_final_rel.txt')
acc, fold = {}, {}
for l in mse.split('\n'):
    p = l.split()
    if '|' not in l or l.startswith(('cắt', '=')): continue
    if len(p) == 11: acc[p[0]] = list(map(float, p[1:]))
    if len(p) == 7 and p[-1] not in ('True', 'False'): fold[p[0]] = [np.nan if q == 'NaN' else float(q) for q in p[1:]]


def tests(txt):
    o = {}
    for l in txt.split('\n'):
        p = l.split()
        if len(p) == 14 and p[0].isdigit(): o[(p[2].replace('main|', ''), p[3].replace('main|', ''), p[4])] = [float(q) for q in p[10:14]] + [float(p[9])]
    return o


Tm, Tr = tests(mse), tests(rel); P = 'KAN+curv|rec|sel'
name = {'Ridge': 'Ridge|rec|', 'MLP + wd': 'MLP|rec|sel', 'KAN + phạt': P, 'GRU': 'GRU|rec|', 'VAR': 'VAR-OLS|rec|', 'KAN + L2': 'KAN+L2|rec|sel', 'KAN + L1.5': 'KAN+l15|rec|sel',
        'Persistence + lịch': 'Persistence+lich|rec|', 'KAN + dropout': 'KAN+drop|rec|sel', 'Persistence': 'Persistence|rec|', 'Lặp 15 ngày': 'SNaive15|rec|', 'KAN + rollout loss': 'KAN+roll14|rec|',
        'KAN B-spline trên $\\tanh$': 'KAN-bspline_tanh|rec|', 'KAN RBF': 'KAN-rbf|rec|', 'KAN gốc (B-spline)': 'KAN-bspline|rec|', 'KAN gốc': 'KAN-bspline|rec|', 'MLP gốc': 'MLP|rec|wd=0.0001', 'KAN Chebyshev': 'KAN-cheb|rec|'}
mimo = {'KAN + phạt': 'KAN+curv|mimo|sel', 'Ridge': 'Ridge-MIMO|mimo|', 'MLP + wd': 'MLP|mimo|sel', 'KAN gốc': 'KAN-bspline|mimo|', 'KAN RBF': 'KAN-rbf|mimo|', 'MLP gốc': 'MLP|mimo|wd=0.0001'}
F4 = '04_thuc_nghiem.md'


# ---------- Bảng 4.1 và số về dữ liệu
from preprocess import load_raw, clean, folds, fold_indices
RAW = 'data/raw/CLN_SG_V2.xlsx'; x, why = clean(load_raw(RAW)); D0 = RAW + ' qua src/preprocess.py'
for r in md_table(F4, 'Bảng 4.1. ')[1]:
    c = r[1].replace('\\', ''); v = x[c]
    for lab, sh, tr in zip(['trung vị', 'độ lệch chuẩn', 'số ô thiếu', 'tỷ lệ thiếu'], r[2:], [v.median(), v.std(), v.isna().sum(), 100 * v.isna().mean()]): add('Bảng 4.1', f'{r[0]}, {lab}', sh, float(tr), D0)
w = why.values
for a, b, c in [('Số ngày', '2 160', len(x)), ('Số ô', '28 080', x.size), ('Ô thiếu', '519', x.isna().values.sum()), ('Tỷ lệ ô thiếu', '1,85%', 100 * x.isna().values.mean()), ('Ô trống sẵn', '458', (w == 'nan').sum()), ('Giá trị 0', '42', (w == 'zero').sum()), ('Gai', '19', (w == 'spike').sum())]: add('4.1', a, b, float(c), D0)
doy = x.index.day_of_year.values; om = 2 * np.pi * doy / 365.25; S4 = np.c_[np.sin(om), np.cos(om), np.sin(2 * om), np.cos(2 * om), np.ones(len(om))]; dd = (x.index - pd.Timestamp('2000-01-06')).days.values
def R2(A, y): ok = ~np.isnan(y); A, y = A[ok], y[ok]; return 100 * (1 - (y - A @ np.linalg.lstsq(A, y, rcond=None)[0]).var() / y.var())
def tide(c, Pd): h = pd.Series(np.log(x[c].values)); h = (h - h.rolling(31, center=True, min_periods=10).mean()).values; return R2(np.c_[np.sin(2 * np.pi * dd / Pd), np.cos(2 * np.pi * dd / Pd), np.ones(len(dd))], h)
sed = {c: R2(S4, x[c].values) for c in ['Doduc_vao_nha_may', 'Mn_vao_nha_may', 'Fe_vao_nha_may', 'Mau_vao_nha_may_BK', 'SS_vao_nha_may']}
add('4.1.1', 'R² mùa nhóm phù sa, nhỏ nhất', '35%', min(sed.values()), D0); add('4.1.1', 'R² mùa nhóm phù sa, lớn nhất', '47%', max(sed.values()), D0)
add('4.1.1', 'R² mùa độ dẫn điện', '13%', R2(S4, x['Dodan_vao_nha_may'].values), D0); add('4.1.1', 'R² mùa độ mặn', '22%', R2(S4, x['Man_song_saigon'].values), D0)
for c, sh in [('SS_vao_nha_may', '13%'), ('Mn_vao_nha_may', '13%'), ('Dodan_vao_nha_may', '12%')]: add('4.1.1', f'R² triều 14,765 ngày, {c}', sh, tide(c, 29.530589 / 2), D0)
add('4.1.1', 'R² chu kỳ giả lớn nhất', '1%', max(tide(c, q) for c in x if not c.startswith('pH') for q in (14., 15.5)), D0)
def shift(c, y): a, b = x[c][x.index.year < y], x[c][x.index.year == y]; return (b.mean() - a.mean()) / a.std()
add('4.1.1', 'Dịch mức 2020 độ mặn', '1,7', shift('Man_song_saigon', 2020), D0); add('4.1.1', 'Dịch mức 2020 độ dẫn điện (bài: hơn 1,7)', '1,8', shift('Dodan_vao_nha_may', 2020), D0); add('4.1.1', 'Dịch mức 2022 pH nhà máy', '1,9', shift('pH_vao_nha_may', 2022), D0)
FI = [fold_indices(x.index, f, 15) for f in folds(x.index)]
add('4.2', 'Số gốc huấn luyện fold đầu', '655', len(FI[0][0]), 'src/preprocess.py (fold_indices)'); add('4.2', 'Số gốc huấn luyện fold cuối', '1 567', len(FI[-1][0]), 'src/preprocess.py (fold_indices)'); add('4.2', 'Tổng số gốc kiểm tra', '1 067', sum(len(f[2]) for f in FI), 'src/preprocess.py (fold_indices)')
add('4.2', 'Số lần chạy', '1 672', len(glob.glob(M + 'jobs/*.npz')), M + 'jobs/*.npz')

# ---------- Bảng 4.3, 4.4
SF = M + 'report_final_mse.txt'; grp = name; ndiv = 0
for r in md_table(F4, 'Bảng 4.3. ')[1]:
    if r[0] == 'MIMO': grp = mimo
    if not r[1]: continue
    a = acc['main|' + grp[r[0]]]; tag = ' MIMO' if grp is mimo else ''
    for lab, sh, tr in zip(['h=1', 'h=7', 'h=14', 'h=30', 'TB 1–30'], r[1:6], a[:5]): add('Bảng 4.3', f'{r[0]}{tag}, {lab}', sh.strip('*'), tr, SF)
    k, n = r[6].split('/'); add('Bảng 4.3', f'{r[0]}{tag}, số lần phân kỳ', k, a[9], SF); add('Bảng 4.3', f'{r[0]}{tag}, số lần chạy', n, a[8], SF); ndiv += a[9]
add('4.2', 'Tổng số lần phân kỳ', '8', ndiv, SF)
for r in md_table(F4, 'Bảng 4.4. ')[1]:
    for q, sh, tr in zip(['2020H1', '2020H2', '2021H1', '2021H2', '2022H1', '2022H2'], r[1:], fold['main|' + name[r[0]]]): add('Bảng 4.4', f'{r[0]}, {q}', sh, tr, SF)
for m, sh in [('MLP gốc', '1,364'), ('KAN Chebyshev', '1,729'), ('KAN gốc', '1,171')]: add('4.3', f'{m}, TB 1–30 trung vị seed', sh, acc['main|' + name[m]][7], SF)
for m, sh in [('Lặp 15 ngày', '1,166'), ('Ridge', '1,173'), ('Persistence + lịch', '1,247'), ('Persistence', '1,271')]: add('4.3', f'{m}, fold 2020H1', sh, fold['main|' + name[m]][0], SF)
add('5.3', 'Mức giảm RMSE của phạt so với KAN gốc', '27,5%', 100 * (1 - acc['main|' + P][4] / acc['main|KAN-bspline|rec|'][4]), SF)

# ---------- MCS
def mcs(txt): b = re.split(r'MCS \(', txt)[-1]; return {l.split()[0]: l.split()[2] == 'True' for l in b.split('\n') if re.search(r'(True|False)', l) and len(l.split()) == 4}
for t, lab, f, k, n in [(mse, 'thước đo chính', SF, '10', '21'), (rel, 'loss tương đối', M + 'report_final_rel.txt', '16', '21')]: m = mcs(t); add('4.3', f'MCS {lab}: số cấu hình giữ', k, sum(m.values()), f); add('4.3', f'MCS {lab}: tổng cấu hình', n, len(m), f)
keep = {k for k, v in mcs(mse).items() if v}; assert keep == {name[k] for k in ['Ridge', 'MLP + wd', 'KAN + phạt', 'GRU', 'VAR', 'KAN + L2', 'Lặp 15 ngày']} | {mimo[k] for k in ['Ridge', 'MLP + wd', 'KAN + phạt']}, keep
assert {k for k, v in mcs(rel).items() if not v} == {name[k] for k in ['KAN gốc', 'KAN RBF', 'KAN Chebyshev', 'KAN B-spline trên $\\tanh$', 'KAN + rollout loss']}

# ---------- Bảng 4.5 và phân rã
dt = pd.read_csv(M + 'decomp_table.csv').set_index('cfg'); SD = M + 'decomp_table.csv'
CL = ['MSE_e|h1-30', 'MSE_eps|h1-30', 'lan_truyen_rong|h1-30', 'S|h1-30', 'MSE_even|h1-30', 'EV|h1-30', 'knn|h30']
for r in md_table(F4, 'Bảng 4.5. ')[1]:
    for c, sh in zip(CL, r[1:]):
        if sh != '–': add('Bảng 4.5', f'{r[0]}, {c}', sh, float(dt.loc[name[r[0]], c]), SD)
g = lambda m, c: float(dt.loc[name[m], c + '|h1-30']); K, L_, PH = 'KAN gốc', 'MLP + wd', 'KAN + phạt'
dE, dS = g(K, 'MSE_e') - g(L_, 'MSE_e'), g(K, 'MSE_eps') - g(L_, 'MSE_eps')
for a, sh, tr in [('MSE KAN gốc − MLP + wd', '7,47', dE), ('phần sai số một bước', '0,36', dS), ('tỷ trọng sai số một bước', '4,8%', 100 * dS / dE), ('tỷ trọng lan truyền', '95,2%', 100 - 100 * dS / dE), ('EV/MSE KAN gốc', '35%', 100 * g(K, 'EV/MSE')), ('EV/MSE KAN + phạt', '10%', 100 * g(PH, 'EV/MSE')), ('EV/MSE MLP + wd', '2%', 100 * g(L_, 'EV/MSE')),
                  ('MSE giảm KAN gốc → phạt', '7,03', g(K, 'MSE_e') - g(PH, 'MSE_e')), ('tỷ trọng lan truyền trong phần giảm', '96%', 100 * (g(K, 'lan_truyen_rong') - g(PH, 'lan_truyen_rong')) / (g(K, 'MSE_e') - g(PH, 'MSE_e'))), ('MSE(q)/MSE(e) lớn nhất', '1,25%', (100 * dt['MSE_even|h1-30'] / dt['MSE_e|h1-30']).max())]: add('4.4–4.5.3', a, sh, tr, SD)
for a, sh, tr in [('Độ nhạy Ridge h=1', '0,22', dt.loc['Ridge|rec|', 'S|h1']), ('Độ nhạy Ridge h=30', '0,09', dt.loc['Ridge|rec|', 'S|h30']), ('Ô thưa, dữ liệu thật', '4,3%', 100 * dt.loc['Ridge|rec|', 'sparse_true|h30']), ('Ô thưa, KAN gốc', '5,7%', 100 * dt.loc[name[K], 'sparse_roll|h30']), ('Ô thưa, Chebyshev', '12,9%', 100 * dt.loc['KAN-cheb|rec|', 'sparse_roll|h30']), ('Ô thưa, KAN + phạt', '2,7%', 100 * dt.loc[P, 'sparse_roll|h30'])]: add('4.4.2', a, sh, float(tr), SD)
# phản thực tế chéo
cf = pd.read_csv(M + 'decomp_cf.csv'); cf = cf[(cf.A == name[K]) & (cf.B == name[L_])]; arr = {c: np.array([np.fromstring(v.strip('[]').replace('\n', ' '), sep=' ').mean() for v in cf[c]]) for c in ['netA_epsB', 'netB_epsA', 'netB_epsB']}
for c, a, md, me in [('netB_epsB', 'MLP với sai số của MLP', '7,5', '8,1'), ('netA_epsB', 'KAN với sai số của MLP', '24,1', '32,5'), ('netB_epsA', 'MLP với sai số của KAN', '10,4', '27,1')]: add('4.4.3', a + ', trung vị', md, np.median(arr[c]), M + 'decomp_cf.csv'); add('4.4.3', a + ', trung bình', me, arr[c].mean(), M + 'decomp_cf.csv')

# ---------- kiểm định: E1, Bảng 4.6, 4.8, câu trong 4.3 và 4.5
trip = lambda s: re.findall(r'[+−]?\d+,\d+', s)
def add3(loc, what, sh, v, src): [add(loc, f'{what} ({k})', a, b, src) for k, a, b in zip(['ước lượng', 'cận dưới', 'cận trên'], trip(sh), v)]
SR = M + 'report_final_rel.txt'
def e1(txt, key): m = re.search(r'E1 KAN-bspline − ' + re.escape(key) + r'\s+h1-30\s+ΔΔ = (\S+) CI \((\S+); (\S+)\)', txt); return [float(q) for q in m.groups()]
add3('4.4.3', 'Hiệu phần mất thêm so với MLP + wd', '+1,03 (+0,58; +1,66)', e1(mse, 'MLP sel'), SF); add3('4.4.3', 'Hiệu phần mất thêm so với MLP gốc', '−0,06 (−0,71; +0,61)', e1(mse, 'MLP wd=0.0001'), SF)
fr = tests(rd(M + 'report_flag_rel.txt'))
ens = 'ens:KAN-bspline|rec|'
for r in md_table(F4, 'Bảng 4.6. ')[1]:
    B = mimo['KAN + phạt'] if 'MIMO' in r[0] else ens if 'Ensemble' in r[0] else name[r[0]]
    for h, lab, sh, p in [('h1-30', 'TB 1–30', r[1], r[2]), ('h14', 'h=14', r[3], r[4])]:
        k = (P, B, h)
        if B != ens: add3('Bảng 4.6', f'{r[0]}, {lab}, thước đo chính', sh, Tm[k], SF)
        if p != '–': add('Bảng 4.6', f'{r[0]}, {lab}, p sau Holm' + (' (bài: < 0,0001)' if '<' in p else ''), '0,0000' if '<' in p else p, Tm[k][3], SF)
    k = (P, B, 'h1-30')
    if r[5] == '–': continue
    if k in Tr: add3('Bảng 4.6', r[0] + ', loss tương đối', r[5], Tr[k], SR)
    else: add3('Bảng 4.6', r[0] + ', loss tương đối', r[5], fr[k], M + 'report_flag_rel.txt')
add3('4.5.1', 'phạt − L2, h=14, loss tương đối', '+0,046 (+0,014; +0,082)', Tr[(P, name['KAN + L2'], 'h14')], SR)
n1 = tests(rd(M + 'report_flag_no2020H1.txt')); S1 = M + 'report_flag_no2020H1.txt'
add3('4.6.2', 'Bỏ 2020H1: phạt − L2', '−0,046 (−0,085; −0,015)', n1[(P, name['KAN + L2'], 'h1-30')], S1); add3('4.6.2', 'Bỏ 2020H1: phạt − Ridge', '+0,010 (−0,007; +0,027)', n1[(P, 'Ridge|rec|', 'h1-30')], S1)
add('4.5.2', 'phạt − ensemble khi bỏ 2020H1, p', '0,94', n1[(P, ens, 'h1-30')][4], S1)
SX = T + 'check_extra_output.txt'; EX = {(q[0], q[1]): [float(v) for v in re.findall(r'[+-]\d+\.\d+', q[3])] for q in (l.split(' | ') for l in rd(SX).split('\n')) if len(q) > 4 and q[2] == 'h1-30'}
for t, sh in [('thước đo chính', '−0,029 (−0,060; +0,002)'), ('loss tương đối', '+0,095 (+0,065; +0,130)')]: add3('4.3', f'phạt − MLP + wd, {t}, 10 seed', sh, EX[('10 seed, ' + t, 'MLP+wd')], SX)
add('4.3', 'phạt − MLP + wd, bỏ 2020H1, 10 seed', '+0,001', EX[('10 seed, bỏ 2020H1', 'MLP+wd')][0], SX)
for k, sh in [('KAN-bspline', '−0,284 (−0,369; −0,212)'), ('KAN+L2', '−0,004 (−0,036; +0,027)'), ('KAN+l15', '−0,044 (−0,076; −0,010)'), ('KAN+drop', '−0,057 (−0,100; −0,020)'), ('MLP+wd', '+0,026 (+0,006; +0,050)'), ('Ridge', '+0,034 (+0,004; +0,066)')]: add3('4.5.1', f'Bỏ độ dẫn điện, TB 1–30: phạt − {k}', sh, EX[('bỏ độ dẫn điện', k)], SX)
add3('4.6.2', 'Bỏ 2020H1: phạt − KAN gốc', '−0,234 (−0,334; −0,151)', n1[(P, 'KAN-bspline|rec|', 'h1-30')], S1)
# ---------- số thêm sau hai lượt phản biện
zr = next(l.split() for l in rel.split('\n') if len(l.split()) == 14 and l.split()[2:5] == ['main|' + P, 'main|KAN+L2|rec|sel', 'h1-30']); add('4.5.1', 'phạt − L2, thống kê DM z, loss tương đối', '+3,37', float(zr[8]), SR)
for m, sh in [('KAN gốc', '0,996'), ('KAN + phạt', '0,829')]: add('4.5.1', f'{m}, TB 1–30 khi bỏ 2020H1', sh, float(np.mean(fold['main|' + name[m]][1:])), SF)
add('4.5.1', 'KAN + phạt, TB 1–30 trung vị seed', '0,916', acc['main|' + P][7], SF)
add('4.4.1', 'MSE KAN gốc − Ridge', '7,78', g(K, 'MSE_e') - g('Ridge', 'MSE_e'), SD); add('4.4.1', 'phần sai số một bước so với Ridge', '0,36', g(K, 'MSE_eps') - g('Ridge', 'MSE_eps'), SD); add('4.4.1', 'sai số một bước KAN gốc cao hơn MLP + wd', '14%', 100 * (g(K, 'MSE_eps') / g(L_, 'MSE_eps') - 1), SD)
for m, c, sh in [(K, 1, '10,28'), (PH, 1, '0,47')]: add('4.4.2', f'MSE(e^lin) − MSE(e), {m}', sh, -g(m, 'phi_tuyen'), SD)
cm = pd.read_csv(M + 'decomp_cf.csv'); cm = cm[(cm.A == name[K]) & (cm.B == name['MLP gốc'])]; q = lambda c: float(np.median([np.fromstring(v.strip('[]').replace('\n', ' '), sep=' ').mean() for v in cm[c]]))
add('4.4.3', 'Phản thực tế với MLP gốc, trung vị: MLP gốc', '10,1', q('netB_epsB'), M + 'decomp_cf.csv'); add('4.4.3', 'Phản thực tế với MLP gốc, trung vị: Jacobian KAN gốc', '81,7', q('netA_epsB'), M + 'decomp_cf.csv')
pr = rd('docs/phase6_plan_risks.md'); p4 = rd('docs/phase4_method.md')
for l, sh in [('KAN-bspline', '1,138'), ('MLP', '1,102')]: add('3.1', f'Thử nghiệm GĐ4, {l}, dự báo mức, h=30', sh, num(re.search(r'\| 15 \| mức \| ' + l + r' \|(.*)', p4)[1].split('|')[3].strip(' *')), 'docs/phase4_method.md')
for l, sh in [('KAN-bspline', '1,344'), ('MLP', '1,247')]: add('3.1', f'Thử nghiệm GĐ4, {l}, dự báo thay đổi, h=30', sh, num(re.search(r'\| 15 \| sai phân \| ' + re.escape(l) + r' \|(.*)', p4)[1].split('|')[3].strip(' *')), 'docs/phase4_method.md')
for i, o in [('KAN', '42 552'), ('MLP', '38 278')]: add('3.5', f'Số tham số MIMO {i}', o, (201 * 8 + 8 * 390) * 9 if i == 'KAN' else 201 * 64 + 64 + 64 * 390 + 390, 'tính tay từ kích thước lớp')
add('3.3.2', 'Mốc S_h của Persistence', '0,26', (13 / 195) ** .5, 'tính tay: căn(13/195)')
su, ss = tests(rd(M + 'report_fold_unseen.txt')), tests(rd(M + 'report_fold_seen.txt'))
for r in md_table(F4, 'Bảng 4.8. ')[1]: k = (P, name[r[0]], 'h1-30'); add3('Bảng 4.8', r[0] + ', fold chưa nhìn', r[1], su[k], M + 'report_fold_unseen.txt'); add3('Bảng 4.8', r[0] + ', fold đã nhìn', r[2], ss[k], M + 'report_fold_seen.txt')

# ---------- Bảng 4.7: ghép theo fold từ từng lần chạy
from experiment import load_meta
from p6_report import configs
R = configs(load_meta('results/main')); R['v'] = [np.mean(r) for r in R.rmse] if 'rmse' in R else np.nan
RF = R.copy(); FO = ['2020H1', '2020H2', '2021H1', '2021H2', '2022H1', '2022H2']
hpsel = {}
def tb(abl, m, fs=FO):
    """TB seed rồi TB fold; siêu tham số của ablation = mức đã chọn ở cấu hình chính của fold đó."""
    o = []
    for f in fs:
        q = RF[(RF.abl == abl) & (RF.fold == f) & (RF.strat == 'rec')]
        q = q[q.cfg.str.startswith(f'{abl}|{m}|rec')]
        if abl == 'main': q = q[(q.cfg == f'main|{m}|rec|sel') | (q.cfg == f'main|{m}|rec|')]; q = q[q.seed <= 4]
        o.append(q.v.mean())
    return float(np.mean(o))
AB = {'Cấu hình chính (seed 0–4)': 'main', 'Bỏ đặc trưng lịch': 'A1nocal', 'Cửa sổ 7 ngày': 'A2L7', 'Huấn luyện mini-batch (3 seed)': 'A6mb', 'Lưới spline $G=10$ (3 seed)': 'A5G10', 'Lấy lại mẫu tập huấn luyện': 'A8boot'}
for r in md_table(F4, 'Bảng 4.7. ')[1]:
    if not any(r[1:]): continue
    post = r[0].startswith('–'); a = AB.get(r[0], 'main' if 'chính' in r[0] else 'A3post2019')
    for m, sh in zip(['KAN+curv', 'KAN-bspline', 'MLP', 'Ridge'], r[1:]):
        if sh != '–': add('Bảng 4.7', f'{r[0]}, {m}', sh, tb(a, m, FO[2:] if post else FO), M + 'jobs/*.npz (' + a + ')')

# ---------- chương 5: đơn vị gốc, theo biến; phân tích phi tuyến
U = pd.read_csv(M + 'table_units.csv'); U = U[(U.metric == 'MAE') & (U.h == 'h14')].set_index('cfg').drop(columns=['metric', 'h']).astype(float); g0 = 100 * (1 - U.min() / U.loc['Persistence']); SU = M + 'table_units.csv'
for c, sh in [('SS_vao_nha_may', '20%'), ('Mau_vao_nha_may_BK', '16%'), ('Doduc_vao_nha_may', '15%'), ('pH_Song_SG', '1%'), ('Man_song_saigon', '1%'), ('pH_vao_nha_may', '0%')]: add('5.4', f'Mức giảm MAE h=14, {c}', sh, g0[c], SU)
add('5.4', 'MAE SS Persistence', '9,25', U.loc['Persistence', 'SS_vao_nha_may'], SU); add('5.4', 'MAE SS tốt nhất', '7,40', U['SS_vao_nha_may'].min(), SU)
V = pd.read_csv(M + 'table_var.csv'); V = V[V.h == 'h1-30'].set_index('cfg').drop(columns='h').astype(float); V = V.rename(index=lambda k: 'KAN + phạt' if k == 'KAN + phạt độ cong' else k); SV = M + 'table_var.csv'
for c, a, b in [('pH_Song_SG', '0,39', '0,31'), ('Dodan_vao_nha_may', '1,47', '1,71')]: add('4.5.1', f'KAN + phạt, {c}', a, V.loc['KAN + phạt', c], SV); add('4.5.1', f'KAN + L2, {c}', b, V.loc['KAN + L2', c], SV)
best = V.loc[['KAN gốc', 'KAN + L2', 'KAN + phạt']].idxmin(); add('4.5.1', 'Số biến phạt tốt nhất', '9', (best == 'KAN + phạt').sum(), SV); add('4.5.1', 'Số biến L2 tốt nhất', '4', (best == 'KAN + L2').sum(), SV)
lin = rd(T + 'check_linearity_output.txt')
for k, sh in [('KAN-bspline', '57,6%'), ('KAN\\+L2', '51,9%'), ('MLP', '2,2%'), ('KAN\\+curv', '0,6%')]: add('4.5.3', f'Phần phi tuyến của g trên tập kiểm tra, {k}', sh, 100 * float(re.search(k + r'.*?test (\S+)', lin)[1]), T + 'check_linearity_output.txt')
for k, sh in [('KAN-bspline', '21,8%'), ('KAN\\+L2', '15,7%'), ('MLP', '1,0%'), ('KAN\\+curv', '0,1%')]: add('4.5.3', f'Phần phi tuyến của g, {k}', sh, 100 * float(re.search(k + r'.*?train (\S+)', lin)[1]), T + 'check_linearity_output.txt')

for s, sh in [('lo', '13,36'), ('hi', '7,51')]: add('4.4.2', f'MSE(e^lin) − MSE(e), KAN gốc, cận ({s})', sh, -float(dt.loc[name[K], 'phi_tuyen|h1-30|' + s]), SD)
for h, sh in [('h14', '1 065'), ('h1-30', '1 007')]: add('3.6.3', f'Số gốc trong kiểm định, {h}', sh, float(re.search(r'T_max\), ' + h + r', (\d+) gốc', mse)[1]), SF)
# siêu tham số được chọn theo fold: đọc cfg có mức cụ thể trùng dự báo với cấu hình 'sel'
HP = {'KAN+curv': ['30', '10', '10', '10', '10', '30'], 'MLP': ['0,01'] + ['0,001'] * 5, 'KAN+L2': ['0,03', '0,01', '0,01', '0,01', '0,003', '0,003'], 'KAN+l15': ['0,003'] * 3 + ['0,001'] * 3, 'KAN+drop': ['0,5'] * 4 + ['0,3'] * 2}
QM = R[(R.abl == 'main') & (R.strat == 'rec')]
for m, lv in HP.items():
    for f, sh in zip(FO, lv):
        s = QM[(QM.cfg == f'main|{m}|rec|sel') & (QM.fold == f)]; o = {v for d in s.hp for v in d.values()}
        add('4.2', f'Siêu tham số được chọn, {m}, {f}', sh, float(o.pop()) if len(o) == 1 else np.nan, M + 'jobs/*.npz')
import os
RM = R[(R.abl == 'main') & (R.strat == 'rec')]
def Sh(c, h): q = RM[RM.cfg == 'main|' + c].copy(); q['sf'] = q.file.str.replace('jobs', 'sens').str.replace('.npz', '.npy'); q = q[q.sf.map(os.path.exists)]; return float(np.median([np.median([np.load(f) for f in z.sf], 0) for _, z in q.groupby('fold')], 0)[h - 1])
for a, c, sh in [('KAN gốc', 'KAN-bspline|rec|', '0,30'), ('Chebyshev', 'KAN-cheb|rec|', '0,36')]: add('4.4.2', f'Độ nhạy {a} h=30, trung vị', sh, Sh(c, 30), M + 'sens/*.npy')
add('Hình 4.3', 'RMSE KAN gốc h=30, trung vị seed', '1,50', float(np.mean([np.median([r[29] for r in z.rmse]) for _, z in RM[RM.cfg == 'main|KAN-bspline|rec|'].groupby('fold')])), M + 'jobs/*.npz')
add('4.5.3', 'Độ cong R KAN gốc, trung vị', '0,16', RM[RM.cfg == 'main|KAN-bspline|rec|'].curv.median(), M + 'jobs/*.npz'); add('4.5.3', 'Độ cong R KAN + phạt (bài: dưới 0,0001)', '0,0000', RM[RM.cfg == 'main|' + P].curv.median(), M + 'jobs/*.npz')
sp = (w == 'spike').any(axis=1); add('5.5', 'Số gốc kiểm tra có gai ở ngày cuối cửa sổ', '9', sum(sp[t - 1] for f in FI for t in f[2]), D0)
for a, sh, v in [('KAN', '15 408', (201 * 8 + 8 * 13) * 9), ('MLP', '13 773', 201 * 64 + 64 + 64 * 13 + 13), ('GRU', '12 747', 3 * (13 * 56 + 56 * 56 + 2 * 56) + (56 + 6) * 13 + 13)]: add('3.2', f'Số tham số {a}', sh, v, 'tính tay từ kích thước lớp')
lk = [float(q.replace(',', '.')) for q in re.search(r'\| (21,4)% \|', rd('docs/phase3_data.md')).groups()]; add('4.1.2', 'Tỷ lệ gốc bị rò rỉ khi nội suy hai phía', '21,4%', lk[0], 'docs/phase3_data.md, E4')

# ---------- hằng số thiết lập (đọc từ mã nguồn) và số trích từ tài liệu
def code(loc, what, shown, f, pat, conv=float): add(loc, what, shown, conv(re.search(pat, rd(f)).group(1)), f)
code('Bảng 4.2', 'Số epoch tối đa', '4 000', 'src/vtrain.py', r'max_ep=(\d+), every=10, patience=40'); code('Bảng 4.2', 'Tốc độ học', '0,003', 'src/vtrain.py', r'def vfit.*?lr=([\de.-]+)'); code('Bảng 4.2', 'Kiểm tra validation mỗi … epoch', '10', 'src/vtrain.py', r'max_ep=4000, every=(\d+)'); code('Bảng 4.2', 'Số lần không cải thiện trước khi dừng', '40', 'src/vtrain.py', r'every=10, patience=(\d+)')
code('3.6.3', 'Số lần lặp bootstrap', '2 000', 'pilots/p6_report.py', r'def boot2.*?B=(\d+)'); code('3.6.3', 'Độ dài khối bootstrap (ngày)', '30', 'pilots/p6_report.py', r'def boot2.*?block=(\d+)'); code('3.6.3', 'Mức MCS', '0,10', 'pilots/p6_report.py', r'def mcs_table.*?size=([\d.]+)')
for t, sh in [('KAN × chuỗi thời gian', '1 163'), ('KAN × đệ quy / nhiều bước', '99')]: code('2.1', f'Số bản ghi Scopus: {t}', sh, 'docs/phase2_literature_review.md', re.escape(t) + r' \| (\d+)')

df = pd.DataFrame(rows, columns=['Vị trí', 'Đại lượng', 'Trong luận văn', 'Giá trị nguồn', 'File nguồn', 'Kết quả']); df.to_csv(T + 'doi_chieu_so_lieu.csv', index=False, encoding='utf-8-sig')
print(len(df), 'dòng;', len(bad), 'lệch'); [print('  ', b) for b in bad]
# ---------- số thập phân / phần trăm trong bài chưa có dòng đối chiếu
seen = {re.sub(r'[+−\s\u00a0%]', '', v) for v in df['Trong luận văn']}
for f, t in CH.items():
    t = '\n'.join(l for l in t.split('\n') if not l.startswith('|')).replace('{,}', ',')
    if f.startswith('00'): t = re.sub(r'(\d)\.(\d)', r'\1,\2', t)
    miss = [(m[0], t[max(0, m.start() - 45):m.end() + 12].replace('\n', ' ')) for m in re.finditer(r'\d[\d ]*,\d+|\d+(?=%)|\d \d{3}', t) if re.sub(r'\s', '', m[0]) not in seen]
    print('==', f); [print('   ', a, '…', b) for a, b in miss]
