"""Chương trình điều phối thực nghiệm chính (GĐ6, docs/phase6_plan_risks.md mục 2; danh sách lần chạy: phase5 mục 9).

Đơn vị:
  job   = 1 lần huấn luyện (hoặc 1 baseline tất định) = (ablation, mô hình, chiến lược, fold, siêu tham số, seed).
          Kết quả: <root>/jobs/<fid>.npz (+ <fid>.pt trọng số). File npz là dấu "đã xong": ghi tạm rồi os.replace (nguyên tử).
  group = các job cùng kiến trúc + cùng fold -> huấn luyện chung 1 tensor bằng vmap (src/vtrain.py) trên GPU.
          Siêu tham số chỉ là trọng số loss (wd, λ) được khác nhau trong group; p dropout, G, L, lịch thì tách group.
Resume: chạy lại cùng lệnh; job đã có npz bị bỏ qua; group chỉ huấn luyện các job còn thiếu. Thêm seed về sau: --seeds 0-9.
Lệnh:
  python src/experiment.py plan  --batch 1                       # in số job/ước lượng, ghi <root>/plan_b1.csv
  python src/experiment.py run   --batch 1 [--device cuda] [--cpu-workers 12] [--seeds 0-4] [--smoke]
  python src/experiment.py selfcheck <xlsx>
Theo dõi: powershell -File pilots/progress6.ps1 [-Root results/main]
"""
import os
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):  # trước khi nạp numpy: 15 tiến trình × BLAS đa luồng
    os.environ.setdefault(_v, '1')                                         # làm CPU quá tải 100% và bỏ đói tiến trình GPU (lô 1, 18/12)
import sys, json, time, math, hashlib, argparse, traceback, glob, numpy as np, pandas as pd, torch
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT_DIR = os.path.normpath(os.path.join(HERE, '..'))
sys.path[:0] = [HERE, os.path.join(ROOT_DIR, 'pilots')]
from p4_pilot import fold_data, make, inputs, rollout, rec_step, direct_pred, truth, T, H, fit_ridge, rmse_orig
from p5_pilot import fit, one_step_d, GRUNet, dropkan, loss_orig
from decompose import windows_at, decompose, mmse, bias_share, knn_ratio, sparse_frac
from preprocess import folds, START
from kan_family import KAN
import vtrain as V

XLSX = os.path.join(ROOT_DIR, 'data', 'raw', 'CLN_SG_V2.xlsx')
FOLDS = [f['name'] for f in folds(None)]
SEEDS = list(range(5))
DET = ['Persistence', 'Persistence+lich', 'SNaive15', 'Ridge', 'Ridge-MIMO', 'VAR-OLS']
DECOMP = ('Ridge', 'MLP', 'KAN-bspline', 'KAN-rbf', 'KAN-cheb', 'KAN-bspline_tanh', 'KAN+curv', 'KAN+L2', 'KAN+drop', 'KAN+roll14')
CODE = ['src/experiment.py', 'src/vtrain.py', 'src/kan_family.py', 'src/decompose.py', 'src/preprocess.py',
        'pilots/p4_pilot.py', 'pilots/p5_pilot.py']
# Đơn giá ước lượng (giây đồng hồ / job ở thông lượng của pool GPU 3 worker; GRU, det: giây của 1 worker CPU 1 luồng),
# = giây/(mô hình·epoch) đo ở benchmark p6 (phase6 mục 1) × ~1000 epoch (group chạy tới epoch dừng muộn nhất; roll14 ~800).
COST = {'det': 20, 'MLP': 3, 'KAN': 11, 'KAN-rbf': 6, 'KAN-cheb': 6, 'GRU': 670, 'KAN+roll14': 330, 'mimo': 8, 'A6': 200}


# ------------------------------------------------------------------ kế hoạch
def J(batch, model, strat, fold, seed=-1, abl='main', **hp):
    hps = ','.join(f'{k}={v:g}' if isinstance(v, float) else f'{k}={v}' for k, v in sorted(hp.items()))
    jid = f'{abl}|{model}|{strat}|{fold}|{hps}|s{seed}'
    return dict(id=jid, batch=batch, abl=abl, model=model, strat=strat, fold=fold, seed=seed, hp=hp)


def plan(batch, seeds=SEEDS, fl=FOLDS, root=None, conditional=False):
    js = []; add = js.append
    if batch == 1:
        for f in fl:
            for mdl in DET: add(J(1, mdl, 'mimo' if mdl == 'Ridge-MIMO' else 'rec', f))
            for s in seeds:
                for wd in [1e-4, 1e-3, 1e-2, 3e-2]: add(J(1, 'MLP', 'rec', f, s, wd=wd)); add(J(1, 'MLP', 'mimo', f, s, wd=wd))
                for b in ['bspline', 'rbf', 'cheb', 'bspline_tanh']: add(J(1, f'KAN-{b}', 'rec', f, s))
                for b in ['bspline', 'rbf']: add(J(1, f'KAN-{b}', 'mimo', f, s))
    elif batch == 2:
        for f in fl:
            for s in seeds:
                for lam in [3., 10., 30.]: add(J(2, 'KAN+curv', 'rec', f, s, lam=lam)); add(J(2, 'KAN+curv', 'mimo', f, s, lam=lam))
                for wd in [3e-3, 1e-2, 3e-2]: add(J(2, 'KAN+L2', 'rec', f, s, wd=wd))
                for lam in [1e-3, 3e-3]: add(J(2, 'KAN+l15', 'rec', f, s, lam=lam))
                for p in [0.3, 0.5]: add(J(2, 'KAN+drop', 'rec', f, s, p=p))
                if conditional:
                    add(J(2, 'KAN+curv+drop', 'rec', f, s, lam=select(root, 'KAN+curv', f, 'lam'), p=select(root, 'KAN+drop', f, 'p')))
    elif batch == 6:  # seed 5–9 cho hai họ phương sai cao (E1, C6); phase6 mục 8 — seed chiếm ~78% độ bất định KAN gốc − MLP
        js = [dict(j, batch=6) for j in plan(1, [s + 5 for s in seeds], fl) if j['model'] in ('MLP', 'KAN-bspline')]
    elif batch == 5:  # KHÁM PHÁ (không đăng ký trước, phase6 mục 8): lưới L2 chạm biên dưới 3e-3 -> thêm wd 1e-3
        for f in fl:
            for s in seeds: add(J(5, 'KAN+L2', 'rec', f, s, abl='xL2', wd=1e-3))
    elif batch == 3:
        for f in fl:
            for s in seeds: add(J(3, 'GRU', 'rec', f, s)); add(J(3, 'KAN+roll14', 'rec', f, s))
    elif batch == 4:
        A3 = [f for f in fl if f >= '2021H1']
        sel = lambda f: [('MLP', dict(wd=select(root, 'MLP', f, 'wd'))), ('KAN-bspline', {}),
                         ('KAN+curv', dict(lam=select(root, 'KAN+curv', f, 'lam')))]
        for abl, fs, ss in [('A1nocal', fl, seeds), ('A2L7', fl, seeds), ('A3post2019', A3, seeds), ('A6mb', fl, seeds[:3])]:
            for f in fs:
                if abl != 'A6mb': add(J(4, 'Ridge', 'rec', f, abl=abl))
                for s in ss:
                    for mdl, hp in sel(f): add(J(4, mdl, 'rec', f, s, abl=abl, **hp))
        for f in fl:
            for s in seeds[:3]:
                add(J(4, 'KAN-bspline', 'rec', f, s, abl='A5G10')); add(J(4, 'KAN+curv', 'rec', f, s, abl='A5G10', lam=select(root, 'KAN+curv', f, 'lam')))
            for b in range(5):  # A8: mẫu block bootstrap b, seed khởi tạo = b
                for mdl, hp in sel(f): add(J(4, mdl, 'rec', f, b, abl='A8boot', boot=b, **hp))
    return js


_SEL = {}
def select(root, model, fold, key, abl='main', strat='rec'):
    """Siêu tham số đã chọn theo fold: giá trị có MSE rollout val TB qua seed nhỏ nhất (phase5 mục 1). Cần batch trước đã xong."""
    if root not in _SEL: _SEL[root] = load_meta(root)
    R = _SEL[root]; R = R[(R.model == model) & (R.fold == fold) & (R.abl == abl) & (R.strat == strat)]
    if R.empty: raise RuntimeError(f'chưa có kết quả {model} {fold} để chọn {key} — chạy batch trước')
    return float(R.groupby(R.hp.map(lambda h: h[key]))['val'].mean().idxmin())


def kind(j):
    if j['model'] in DET or (j['model'] == 'Ridge'): return 'det'
    if j['model'] == 'GRU': return 'cpu'
    return 'gpu'


def group_key(j):
    arch = {k: v for k, v in j['hp'].items() if k in ('p',)}
    g = (j['abl'], j['model'], j['strat'], j['fold'], tuple(sorted(arch.items())))
    return g + ((j['seed'],) if kind(j) == 'cpu' else ())


def cost(j):
    if kind(j) == 'det': return COST['det']
    if j['abl'] == 'A6mb': return COST['A6']
    if j['strat'] == 'mimo': return COST['mimo']
    return COST.get(j['model'], COST['KAN'] if j['model'].startswith('KAN') else 5)


def fid(jid): return hashlib.sha1(jid.encode()).hexdigest()[:16]


# ------------------------------------------------------------------ dữ liệu
_D = {}
def data(fold, abl):
    L = 7 if abl == 'A2L7' else 15
    if (fold, L) not in _D: _D[(fold, L)] = fold_data(XLSX, fold, L)
    d = dict(_D[(fold, L)])
    if abl == 'A1nocal': d['CAL'] = d['CAL'][:, :0]
    if abl == 'A3post2019':  # chỉ gốc train có cả cửa sổ đầu vào từ 01/04/2019 (mốc đổi chế độ đo, GĐ3 mục 3c)
        i0 = (pd.Timestamp('2019-04-01') - pd.Timestamp(START)).days; d['tr'] = d['tr'][d['tr'] - L >= i0]
    return d


def boot_weights(n, b, fold, block=30):
    """Block bootstrap vòng các gốc train, khối 30 ngày -> số lần xuất hiện của mỗi gốc (A8)."""
    rng = np.random.default_rng([b, FOLDS.index(fold), 8]); k = math.ceil(n / block)
    idx = ((rng.integers(0, n, k)[:, None] + np.arange(block)) % n).ravel()[:n]
    return np.bincount(idx, minlength=n).astype(np.float32)


# ------------------------------------------------------------------ mô hình
def build(j, i, m):
    mdl, out = j['model'], m * (H if j['strat'] == 'mimo' else 1)
    if mdl == 'GRU': return GRUNet(15, m, i - 15 * m)
    if mdl == 'MLP': return make('MLP', i, out)
    if j['abl'] == 'A5G10': return KAN(i, 8, out, 'bspline', G=10)
    net = make(mdl if mdl.startswith('KAN-') else 'KAN-bspline', i, out)
    return dropkan(net, j['hp']['p']) if 'p' in j['hp'] else net


def train_group(js, dev, smoke=False):
    """Huấn luyện chung các job của một group (vmap); trả list (job, net, val, epochs, sec)."""
    j0 = js[0]; d = data(j0['fold'], j0['abl']); m = d['Z'].shape[1]; i = d['L'] * m + d['CAL'].shape[1]
    D = lambda a: T(a).to(dev); tr, va = d['tr'], d['va']; Tv, Mv = truth(d, va)
    nets = []
    for j in js: torch.manual_seed(j['seed']); nets.append(build(j, i, m).to(dev))
    st = V.Stack(nets); S = len(js)
    wd = torch.tensor([j['hp'].get('wd', 1e-4) for j in js], device=dev)
    lam = torch.tensor([j['hp'].get('lam', 0.) for j in js], device=dev)
    kw = dict(max_ep=60, patience=2) if smoke else {}
    if j0['abl'] == 'A6mb': kw.update(lr=1e-3, steps=math.ceil(len(tr) / 64))
    if j0['strat'] == 'mimo':
        Yn, Mn = truth(d, tr)
        loss = V.one_step(D(inputs(d, tr)), D(Yn).flatten(1), D(Mn).flatten(1), D(d['Z'][tr - 1]).repeat(1, H),
                          lam=lam if 'lam' in j0['hp'] else None)
        val = V.direct_val(D(inputs(d, va)), D(d['Z'][va - 1]), D(Tv), D(Mv))
    else:
        if j0['model'] == 'KAN+roll14':
            jj = tr[:, None] + np.arange(14)
            loss = V.k_step(D(windows_at(d['Z'], tr, d['L'])), D(d['Z'][jj]), D(d['M'][jj]), D(d['CAL'][jj]), 14)
        else:
            w = D(np.stack([boot_weights(len(tr), j['hp']['boot'], j['fold']) for j in js])) if j0['abl'] == 'A8boot' else None
            loss = V.one_step(D(inputs(d, tr)), D(d['Z'][tr]), D(d['M'][tr]), D(d['Z'][tr - 1]),
                              lam=lam if 'lam' in j0['hp'] else None, reg='l15' if j0['model'] == 'KAN+l15' else 'curvature',
                              w=w, bs=64 if j0['abl'] == 'A6mb' else None)
        val = V.rollout_val(D(windows_at(d['Z'], va, d['L'])), D(d['CAL'][va[:, None] + np.arange(H)]), D(Tv), D(Mv))
    t0 = time.time(); best, stop, state = V.vfit(st, loss, val, wd, **kw); dt = (time.time() - t0) / S
    st.unstack(nets, state)
    return [(j, n.cpu(), float(b), int(e), dt) for j, n, b, e in zip(js, nets, best.tolist(), stop.tolist())]


def train_single(j, smoke=False):
    """GRU (vmap không hỗ trợ nn.GRU): fit gốc của p5_pilot trên CPU."""
    d = data(j['fold'], j['abl']); m = d['Z'].shape[1]; i = d['L'] * m + d['CAL'].shape[1]
    torch.manual_seed(j['seed']); net = build(j, i, m); t0 = time.time()
    v, ep = fit(net, d, one_step_d(d), wd=j['hp'].get('wd', 1e-4), **(dict(max_ep=60, patience=2) if smoke else {}))
    return [(j, net, v, ep, time.time() - t0)]


def det_pred(j):
    """Baseline tất định (như p5_pilot.stage_c, bỏ SNaive365) -> (dự báo test thang Z, val, mô hình hoặc None, thông tin)."""
    d = data(j['fold'], j['abl']); te, Z, mdl = d['te'], d['Z'], j['model']
    if mdl == 'Persistence': return np.repeat(Z[te - 1][:, None], H, 1), np.nan, None, {}
    if mdl == 'SNaive15': return Z[te[:, None] + np.arange(H) - 15 * ((np.arange(H) // 15) + 1)], np.nan, None, {}
    if mdl == 'Persistence+lich':
        tr_end = d['tr'].max() + H; C1 = np.c_[d['CAL'], np.ones(len(Z))]; S = np.zeros_like(Z)
        for c in range(Z.shape[1]):
            ok = d['M'][:tr_end, c]; S[:, c] = C1 @ np.linalg.lstsq(C1[:tr_end][ok], Z[:tr_end][ok, c], rcond=None)[0]
        return Z[te - 1][:, None] + S[te[:, None] + np.arange(H)] - S[te - 1][:, None], np.nan, None, {}
    if mdl == 'Ridge': net, v = fit_ridge(d, 'rec', 1); return rollout(rec_step(net, 1), d, te), v, net, {}
    if mdl == 'Ridge-MIMO': net, v = fit_ridge(d, 'dir', 1); return direct_pred(net, d, te, 1), v, None, {}
    best = None
    for p in [1, 2, 3, 5, 7, 10, 15]:
        dp = fold_data(XLSX, j['fold'], p); net, v = fit_ridge(dp, 'rec', 1, lams=(1e-6,))
        if best is None or v < best[0]: best = (v, p, rollout(rec_step(net, 1), dp, te))
    return best[2], best[0], None, dict(p=best[1])


# ------------------------------------------------------------------ đánh giá + ghi
def rollout_sens(step, Z, CAL, origins, L, Hh=H, seed=0, K=4):
    """Độ nhạy của dự báo đệ quy theo cửa sổ ban đầu (thay γ_h, phase6 mục 8): S_h = trung vị_gốc ‖∂x̂_{t+h}/∂s_t · v‖,
    v ngẫu nhiên, ‖v‖ = 1, TB qua K hướng. Tính bằng jvp qua chính rollout của mô hình (không theo quỹ đạo thật),
    nên đo đúng mức khuếch đại nhiễu ở đầu vào sau h bước tự hồi quy. AR(1) vô hướng a, L = 1: S_h = |a|^h."""
    g = torch.Generator().manual_seed(seed); s0 = T(windows_at(Z, origins, L)); C = [T(CAL[origins + h]) for h in range(Hh)]
    def roll(w):
        P = []
        for h in range(Hh):
            p = step(w, C[h]); P.append(p); w = torch.cat([w[:, 1:], p[:, None]], 1)
        return torch.stack(P, 1)  # (n, H, m)
    out = []
    for _ in range(K):
        v = torch.randn(s0.shape, generator=g); v = v / v.flatten(1).norm(dim=1)[:, None, None]
        dP = torch.func.jvp(roll, (s0,), (v,))[1].detach()
        out.append(dP.norm(dim=2).median(0).values.numpy())
    return np.mean(out, 0)


def sens_all(root):
    """Tính S_h cho mọi job đệ quy thuộc DECOMP (đã xong, chưa phân kỳ) -> <root>/sens/<fid>.npy. Idempotent."""
    os.makedirs(f'{root}/sens', exist_ok=True); torch.set_num_threads(4); n = 0
    for f in sorted(glob.glob(f'{root}/jobs/*.npz')):
        k = os.path.basename(f)[:-4]; o = f'{root}/sens/{k}.npy'
        if k.endswith('.tmp') or os.path.exists(o): continue
        z = np.load(f); j = json.loads(str(z['meta']))
        if j['strat'] != 'rec' or not j['model'].startswith(DECOMP) or bool(z['diverged']): continue
        d = data(j['fold'], j['abl']); m = d['Z'].shape[1]; i = d['L'] * m + d['CAL'].shape[1]
        if j['model'] == 'Ridge': net = fit_ridge(d, 'rec', 1)[0]
        else: net = build(j, i, m); net.load_state_dict(torch.load(f[:-4] + '.pt')); net.eval()
        np.save(o, rollout_sens(rec_step(net, 1), d['Z'], d['CAL'], d['te'], d['L'])); n += 1
    print(f'sens: tính mới {n} job')


def jac_growth(step, Z, CAL, origins, L, Hh=H, seed=0):
    """Tốc độ tăng tích Jacobian dọc quỹ đạo thật (phase5 mục 6.3): γ_h = (1/h)·log trung vị_gốc ‖Φ_h v‖, ‖v‖ = 1.
    Φ_h = tích Jacobian của ánh xạ cửa sổ G(w) = [w_2..w_L, F(w)], tính bằng jvp; chuẩn hóa lại mỗi bước để không tràn số."""
    g = torch.Generator().manual_seed(seed); s0 = T(windows_at(Z, origins, L))
    v = torch.randn(s0.shape, generator=g); v = v / v.flatten(1).norm(dim=1)[:, None, None]; logn = torch.zeros(len(origins)); out = []
    for h in range(Hh):
        s = T(windows_at(Z, origins + h, L)); c = T(CAL[origins + h])
        v = torch.func.jvp(lambda w: torch.cat([w[:, 1:], step(w, c)[:, None]], 1), (s,), (v,))[1].detach()
        nv = v.flatten(1).norm(dim=1).clamp_min(1e-30); logn += nv.log(); v = v / nv[:, None, None]
        out.append(float(logn.median()) / (h + 1))
    return np.array(out)


def evaluate(j, net, P=None):
    """Đánh giá 1 job trên test: RMSE theo h, loss theo gốc (cho DM/bootstrap), cờ phân kỳ, phân rã 5 kênh nếu cần."""
    d = data(j['fold'], j['abl']); te = d['te']; L = d['L']; out = {}
    if P is None:
        P = direct_pred(net, d, te, 1) if j['strat'] == 'mimo' else rollout(rec_step(net, 1), d, te)
    P = np.nan_to_num(P.astype(np.float32), nan=1e6, posinf=1e6, neginf=-1e6)
    out['P'] = P; out['rmse'] = rmse_orig(d, P, te); out['loss'] = loss_orig(d, P, te).astype(np.float32)
    pers = rmse_orig(d, np.repeat(d['Z'][te - 1][:, None], H, 1), te)
    out['diverged'] = np.array(bool((out['rmse'] > 10 * pers).any()))  # quy tắc phase5 mục 6.4
    if net is not None and j['strat'] == 'rec' and j['model'].startswith(DECOMP) and not out['diverged']:
        step = rec_step(net, 1); Tt, Mk = truth(d, te); r = decompose(step, d['Z'], d['CAL'], te, L, H)
        for k in ['e', 'eps', 'odd', 'even', 'jd', 'elin']: out[f'mse_{k}'] = mmse(r[k], Mk)
        for k in ['e', 'eps', 'even']: out[f'bias_{k}'] = bias_share(r[k], Mk)
        out['eps_arr'] = r['eps'].astype(np.float16)  # cho phản thực tế chéo về sau
        Wtr = windows_at(d['Z'], d['tr'], L)
        out['ood_h'] = np.array(sorted(r['states'])); A = {h: windows_at(d['Z'], te + h, L) for h in out['ood_h']}
        out['knn'] = np.array([knn_ratio(Wtr, A[h], r['states'][h]) for h in out['ood_h']])
        out['sparse_roll'] = np.array([sparse_frac(Wtr, r['states'][h]) for h in out['ood_h']])
        out['sparse_true'] = np.array([sparse_frac(Wtr, A[h]) for h in out['ood_h']])
        out['gamma'] = jac_growth(step, d['Z'], d['CAL'], te, L)
    return out


def save(root, j, out, meta, net=None):
    os.makedirs(f'{root}/jobs', exist_ok=True); f = f'{root}/jobs/{fid(j["id"])}'
    if net is not None and hasattr(net, 'state_dict'): torch.save(net.state_dict(), f + '.pt')
    np.savez_compressed(f + '.tmp.npz', meta=np.array(json.dumps({**meta, **{k: j[k] for k in ('id', 'batch', 'abl', 'model', 'strat', 'fold', 'seed', 'hp')}})), **out)
    os.replace(f + '.tmp.npz', f + '.npz')


def is_done(root, j): return os.path.exists(f'{root}/jobs/{fid(j["id"])}.npz')


def code_hash():
    h = hashlib.sha256()
    for c in CODE: h.update(open(os.path.join(ROOT_DIR, c), 'rb').read())
    return h.hexdigest()[:12]


def meta_base(dev): return dict(code=code_hash(), torch=torch.__version__, device=dev, host=os.environ.get('COMPUTERNAME', ''))


def run_unit(root, js, dev, smoke, session):
    """Chạy 1 group (hoặc 1 job CPU/tất định); ghi từng job ngay khi xong. Trả số job đã ghi."""
    torch.set_num_threads(1); k = kind(js[0]); n = 0
    if k == 'det':
        for j in js:
            t0 = time.time(); P, v, net, info = det_pred(j); out = evaluate(j, net, P)
            save(root, j, out, dict(meta_base('cpu'), val=v, epochs=0, sec=time.time() - t0, session=session, finished=time.time(), **info)); n += 1
        return n
    res = train_single(js[0], smoke) if k == 'cpu' else train_group(js, dev, smoke)
    for j, net, v, ep, dt in res:
        out = evaluate(j, net)
        save(root, j, out, dict(meta_base(dev), val=v, epochs=ep, sec=dt, session=session, finished=time.time(),
                                curv=float(net.curvature()) if hasattr(net, 'curvature') else None), net); n += 1
    return n


def _unit(args):
    root, js, dev, smoke, session = args; t0 = time.time()
    try: return run_unit(root, js, dev, smoke, session), None, time.time() - t0
    except Exception: return 0, (js[0]['id'], traceback.format_exc()), time.time() - t0


# Kích thước group tối đa trên GPU 4 GB (benchmark p6): 1 bước ≤ 30 (S = 60 tràn VRAM, chậm 4×);
# rollout loss K = 14 giữ đồ thị 14 bước -> ≤ 2 và chạy độc quyền GPU (2 tiến trình roll14 cùng lúc làm VRAM thrash).
MAX_S = {'KAN+roll14': 2}
HEAVY = ('KAN+roll14',)


def run(root, batch, dev, cpu_workers, seeds, fl, smoke=False, conditional=False, gpu_workers=3):
    os.makedirs(root, exist_ok=True); js = plan(batch, seeds, fl, root, conditional)
    pd.DataFrame([dict(id=j['id'], fid=fid(j['id']), batch=batch, kind=kind(j), cost=cost(j)) for j in js]).to_csv(f'{root}/plan_b{batch}.csv', index=False)
    todo = [j for j in js if not is_done(root, j)]; groups = {}
    for j in todo: groups.setdefault(group_key(j), []).append(j)
    groups = {f'{k}#{i}': g[i:i + MAX_S.get(g[0]['model'], 30)] for k, g in groups.items() for i in range(0, len(g), MAX_S.get(g[0]['model'], 30))}
    session = f'{time.strftime("%Y%m%dT%H%M%S")}-{os.getpid()}'
    status = dict(pid=os.getpid(), batch=batch, session=session, started=time.time(), device=dev, code=code_hash(),
                  torch=torch.__version__, jobs_total=len(js), jobs_todo=len(todo), groups=len(groups), group_now='')
    log = open(f'{root}/run.log', 'a', encoding='utf-8'); err = open(f'{root}/errors.jsonl', 'a', encoding='utf-8')
    P = lambda s: (log.write(f'{time.strftime("%H:%M:%S")} {s}\n'), log.flush(), print(s, flush=True))
    def st_write(**kw):
        status.update(kw, heartbeat=time.time()); open(f'{root}/status.json.tmp', 'w').write(json.dumps(status))
        for _ in range(20):  # Windows: os.replace lỗi khi script tiến độ đang đọc status.json -> thử lại, không bao giờ làm sập vòng chính
            try: os.replace(f'{root}/status.json.tmp', f'{root}/status.json'); break
            except PermissionError: time.sleep(0.25)
    def fail(gid, tb):
        err.write(json.dumps(dict(time=time.time(), session=session, job=gid, tb=tb)) + '\n'); err.flush(); P(f'LỖI {gid}: {tb.strip().splitlines()[-1]}')
    st_write(); P(f'== batch {batch} session {session}: {len(todo)}/{len(js)} job còn lại, {len(groups)} group, device={dev}, code={code_hash()}')
    G = sorted(groups.values(), key=lambda g: -sum(map(cost, g)))  # việc lớn trước
    cpu_g = [g for g in G if kind(g[0]) != 'gpu' or dev == 'cpu']
    gpu_g = [g for g in G if kind(g[0]) == 'gpu' and dev != 'cpu' and g[0]['model'] not in HEAVY]
    heavy = [g for g in G if kind(g[0]) == 'gpu' and dev != 'cpu' and g[0]['model'] in HEAVY]
    pools = [ProcessPoolExecutor(cpu_workers)] + [ProcessPoolExecutor(n, max_tasks_per_child=1) for n in (gpu_workers, 1)]  # GPU: tiến trình mới mỗi group -> trả hết VRAM (lô 3: roll14 rò bộ nhớ, tràn 2,4 GB)
    futs = [(g, pools[0].submit(_unit, (root, g, 'cpu', smoke, session))) for g in cpu_g] + \
           [(g, pools[1].submit(_unit, (root, g, dev, smoke, session))) for g in gpu_g]
    if heavy and not gpu_g: futs += [(g, pools[2].submit(_unit, (root, g, dev, smoke, session))) for g in heavy]
    pending = list(futs)
    while pending:
        for g, fu in [x for x in pending if x[1].done()]:
            pending.remove((g, fu)); n, e, dt = fu.result()
            if e: fail(*e)
            else: P(f'xong {g[0]["id"]} ×{n} ({dt:.0f}s)')
        if heavy and gpu_g and not any(g in gpu_g for g, _ in pending):  # GPU nhẹ xong mới chạy roll14 (độc quyền GPU)
            pending += [(g, pools[2].submit(_unit, (root, g, dev, smoke, session))) for g in heavy]; gpu_g = []
        st_write(group_now=f'{len(pending)} group đang chờ/chạy'); time.sleep(5) if pending else None
    for p in pools: p.shutdown()
    left = sum(not is_done(root, j) for j in js); st_write(group_now='', finished=time.time(), jobs_left=left)
    P(f'done batch {batch}: còn {left} job chưa xong' + (' (xem errors.jsonl)' if left else ''))


# ------------------------------------------------------------------ đọc kết quả (cho p6_report)
def load_meta(root, arrays=('rmse',)):
    rows = []
    for f in glob.glob(f'{root}/jobs/*.npz'):
        if f.endswith('.tmp.npz'): continue
        z = np.load(f, allow_pickle=False); r = json.loads(str(z['meta'])); r['file'] = f; r['diverged'] = bool(z['diverged'])
        for a in arrays: r[a] = z[a] if a in z.files else None  # phân rã chỉ có ở job đệ quy thuộc DECOMP
        rows.append(r)
    R = pd.DataFrame(rows)
    if len(R): R['hps'] = R.hp.map(lambda h: ','.join(f'{k}={v:g}' for k, v in sorted(h.items())))
    return R


def _self_check(xlsx):
    # 1) số job khớp phase5 mục 9 (lô 2 có thêm MIMO đủ lưới λ: 390 thay cho 330, xem phase6 mục 2.4)
    n = {b: sum(kind(j) != 'det' for j in plan(b)) for b in (1, 2, 3)}; assert n == {1: 420, 2: 390, 3: 60}, n
    ids = [j['id'] for b in (1, 2, 3) for j in plan(b)]; assert len(ids) == len(set(ids)) and len({fid(i) for i in ids}) == len(ids)
    # 2) γ_h: AR(1) vô hướng x' = a·x (L = 1) có Φ_h = a^h -> γ_h = log|a|
    a = 0.7; Z = np.random.default_rng(0).normal(size=(80, 1)); step = lambda w, c: a * w[:, -1]
    g = jac_growth(step, Z, np.zeros((80, 0)), np.arange(1, 40), 1, 10); assert np.allclose(g, np.log(a), atol=1e-5), g
    # 3) block bootstrap: tổng trọng số = n, có lặp
    w = boot_weights(1000, 0, '2022H2'); assert w.sum() == 1000 and w.max() > 1
    # 4) với L = 2, cửa sổ 2 chiều quay vòng: Φ của ánh xạ dịch thuần + F = w_1 có |λ| = 1 -> γ ≈ 0
    g = jac_growth(lambda w, c: w[:, 0], Z, np.zeros((80, 0)), np.arange(2, 40), 2, 20); assert abs(g[-1]) < 0.1, g
    # 5) S_h: AR(1) vô hướng -> |a|^h; mô hình tuyến tính 2 chiều L = 2 khớp tích ma trận đồng hành tính tay
    s = rollout_sens(lambda w, c: a * w[:, -1], Z, np.zeros((80, 0)), np.arange(1, 40), 1, 10, K=2)
    assert np.allclose(s, a ** np.arange(1, 11), atol=1e-5), s
    A1, A2 = 0.5, 0.3; F2 = lambda w, c: A1 * w[:, -1] + A2 * w[:, 0]  # x' = 0.5 x_{t-1} + 0.3 x_{t-2}
    s = rollout_sens(F2, Z, np.zeros((80, 0)), np.arange(2, 40), 2, 6, K=200)
    Cm = np.array([[A1, A2], [1, 0]]); ref = [np.linalg.norm((np.linalg.matrix_power(Cm, h))[0]) for h in range(1, 7)]
    # v đều trên đường tròn: trung vị |r·v| = ‖r‖·cos(π/4); TB 200 hướng -> sai số thống kê nhỏ
    assert np.allclose(s, np.array(ref) / np.sqrt(2), rtol=0.06), (s, np.array(ref) / np.sqrt(2))
    print('experiment self-check OK')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('xlsx', nargs='?')
    ap.add_argument('--batch', type=int, default=1); ap.add_argument('--root', default=os.path.join(ROOT_DIR, 'results', 'main'))
    ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); ap.add_argument('--cpu-workers', type=int, default=12); ap.add_argument('--gpu-workers', type=int, default=3)
    ap.add_argument('--seeds', default='0-4'); ap.add_argument('--folds', default=','.join(FOLDS))
    ap.add_argument('--smoke', action='store_true'); ap.add_argument('--conditional', action='store_true')
    a = ap.parse_args(); lo, hi = map(int, a.seeds.split('-')); seeds = list(range(lo, hi + 1)); fl = a.folds.split(',')
    if a.cmd == 'selfcheck': _self_check(a.xlsx or XLSX)
    elif a.cmd == 'plan':
        js = plan(a.batch, seeds, fl, a.root, a.conditional); c = pd.Series([cost(j) for j in js]); k = pd.Series([kind(j) for j in js])
        print(f'batch {a.batch}: {len(js)} job ({(k != "det").sum()} huấn luyện), ước {c[k == "gpu"].sum() / 3600:.2f} giờ GPU, '
              f'{c[k != "gpu"].sum() / 3600:.2f} giờ-CPU-1-luồng')
    elif a.cmd == 'sens': sens_all(a.root)
    elif a.cmd == 'run': run(a.root, a.batch, a.device, a.cpu_workers, seeds, fl, a.smoke, a.conditional, a.gpu_workers)
