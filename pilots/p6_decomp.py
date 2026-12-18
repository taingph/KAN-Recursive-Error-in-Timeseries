"""Bước 6 (phase6 mục 3): bảng phân rã 5 kênh (phase5 mục 6.3) + phản thực tế chéo KAN/MLP.
Đọc results/main/jobs/*.npz (mse_*, bias_*, knn, sparse_*, P), results/main/sens (S_h), trọng số .pt (phản thực tế).
Thang Z ×100, TB ô quan sát. CI 95%: bootstrap seed trong từng fold (B lần), TB 6 fold không trọng số.
Chạy: python pilots/p6_decomp.py results/main [--cf] -> <root>/decomp_table.csv, decomp_cf.csv (+ in bảng)."""
import sys, os, json, argparse, numpy as np, pandas as pd, torch
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', 'src'), os.path.dirname(__file__)]
from experiment import load_meta, data, build, rec_step, decompose, mmse, truth, DECOMP
from decompose import ensemble_split
from p6_report import configs

CFG = ['Ridge|rec|', 'MLP|rec|wd=0.0001', 'MLP|rec|sel', 'KAN-bspline|rec|', 'KAN-rbf|rec|', 'KAN-cheb|rec|', 'KAN-bspline_tanh|rec|',
       'KAN+curv|rec|sel', 'KAN+L2|rec|sel', 'KAN+drop|rec|sel', 'KAN+roll14|rec|']
HS = {'h1': [0], 'h14': [13], 'h30': [29], 'h1-30': list(range(30))}


def per_job(r):
    """Các số phân rã của 1 job (đã có mảng phân rã), theo nhóm h. None nếu job phân kỳ (không có mảng)."""
    if r.mse_e is None: return None
    sf = r.file.replace('jobs', 'sens').replace('.npz', '.npy'); S = np.load(sf) if os.path.exists(sf) else np.full(30, np.nan)
    o = {}
    for k, ix in HS.items():
        g = lambda a: 100 * float(np.mean(a[ix]))
        o.update({f'MSE_e|{k}': g(r.mse_e), f'MSE_eps|{k}': g(r.mse_eps), f'lan_truyen_rong|{k}': g(r.mse_e - r.mse_eps),
                  f'phi_tuyen|{k}': g(r.mse_e - r.mse_elin), f'MSE_even|{k}': g(r.mse_even),
                  f'bias_eps|{k}': float(np.mean(r.bias_eps[ix])), f'S|{k}': float(np.mean(S[ix]))})
    for i, h in enumerate(r.ood_h):
        if h in (14, 30): o.update({f'knn|h{h}': float(r.knn[i]), f'sparse_roll|h{h}': float(r.sparse_roll[i]),
                                    f'sparse_true|h{h}': float(r.sparse_true[i])})
    return o


def ev_fold(g, fold):
    """Kênh 4 trên seed 0–4 không phân kỳ (cùng số seed cho mọi cấu hình): EV theo h, tỷ trọng EV/MSE TB seed."""
    g = g[(g.seed <= 4) & ~g.diverged]
    if len(g) < 2: return None
    d = data(fold, 'main'); Tt, Mk = truth(d, d['te']); P = np.stack([np.load(f)['P'] for f in g.file])
    a, b, ev = ensemble_split(P, Tt, Mk); o = {}
    for k, ix in HS.items(): o[f'EV|{k}'] = 100 * ev[ix].mean(); o[f'EV/MSE|{k}'] = ev[ix].mean() / a[ix].mean()
    o['T30=EV30/EV1'] = ev[29] / ev[0]; o['n_seed_EV'] = len(g)
    return o


def table(R, B=1000, seed=0):
    rng = np.random.default_rng(seed); rows = []
    for c in CFG:
        G = R[R.cfg == 'main|' + c]; per = {}
        for f, g in G.groupby('fold'):
            js = [x for x in (per_job(r) for r in g.itertuples()) if x]
            if js: per[f] = pd.DataFrame(js)
        est = pd.concat([v.mean() for v in per.values()], axis=1).mean(1)
        bs = [pd.concat([v.iloc[rng.integers(0, len(v), len(v))].mean() for v in per.values()], axis=1).mean(1) for _ in range(B)]
        bs = pd.concat(bs, axis=1); lo, hi = bs.quantile(0.025, axis=1), bs.quantile(0.975, axis=1)
        ev = pd.DataFrame([x for f, g in G.groupby('fold') if (x := ev_fold(g, f))]).mean()
        row = {'cfg': c, 'n_job': len(G), 'n_phan_ky': int(G.diverged.sum())}
        for k in est.index: row[k] = est[k]; row[k + '|lo'] = lo[k]; row[k + '|hi'] = hi[k]
        rows.append({**row, **ev.to_dict()})
    return pd.DataFrame(rows).set_index('cfg')


def load_net(r):
    j = json.loads(str(np.load(r.file)['meta'])); d = data(j['fold'], j['abl']); m = d['Z'].shape[1]
    net = build(j, d['L'] * m + d['CAL'].shape[1], m); net.load_state_dict(torch.load(r.file[:-4] + '.pt')); net.eval()
    return rec_step(net, 1), d


def counterfactual(R, pairs, seeds=range(5)):
    """Phản thực tế chéo (phase5 mục 6.3): e^lin[A ← ε_B] = ε_B lan truyền qua Jacobian của A (bậc nhất).
    Ghép A, B cùng fold và cùng seed; bỏ cặp có bên phân kỳ. Trả MSE(e^lin) ×100 cho 4 ô (A|B mô hình × ε_A|ε_B)."""
    rows = []; torch.set_num_threads(8)
    for A, Bc in pairs:
        for f in sorted(R.fold.unique()):
            for s in seeds:
                ra = R[(R.cfg == 'main|' + A) & (R.fold == f) & (R.seed == s)]; rb = R[(R.cfg == 'main|' + Bc) & (R.fold == f) & (R.seed == s)]
                if ra.empty or rb.empty or ra.diverged.iloc[0] or rb.diverged.iloc[0]: continue
                ra, rb = ra.iloc[0], rb.iloc[0]; (sa, d), (sb, _) = load_net(ra), load_net(rb)
                ea, eb = [np.load(r.file)['eps_arr'].astype(np.float32) for r in (ra, rb)]; Tt, Mk = truth(d, d['te'])
                o = dict(A=A, B=Bc, fold=f, seed=s)
                for net, nn in [(sa, 'A'), (sb, 'B')]:
                    for eps, en in [(ea, 'A'), (eb, 'B')]:
                        o[f'net{nn}_eps{en}'] = 100 * mmse(decompose(net, d['Z'], d['CAL'], d['te'], d['L'], 30, eps_override=eps)['elin'], Mk)
                rows.append(o)
    return rows


def _self_check():
    """e^lin với ε của chính mô hình phải khớp mse_elin đã lưu (cùng phép tính) -> kiểm tra ghép job/ε đúng."""
    R = configs(load_meta('results/main', arrays=('mse_elin',))); r = R[(R.cfg == 'main|MLP|rec|sel') & ~R.diverged].iloc[0]
    st, d = load_net(r); eps = np.load(r.file)['eps_arr'].astype(np.float32); Tt, Mk = truth(d, d['te'])
    a = mmse(decompose(st, d['Z'], d['CAL'], d['te'], d['L'], 30, eps_override=eps)['elin'], Mk)
    assert np.allclose(a, r.mse_elin, rtol=5e-3), (a[:5], r.mse_elin[:5]); print('p6_decomp self-check OK')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--cf', action='store_true'); ap.add_argument('--B', type=int, default=1000)
    ap.add_argument('--selfcheck', action='store_true'); a = ap.parse_args()
    if a.selfcheck: _self_check(); sys.exit()
    arr = ('mse_e', 'mse_eps', 'mse_even', 'mse_elin', 'bias_eps', 'ood_h', 'knn', 'sparse_roll', 'sparse_true')
    R = configs(load_meta(a.root, arrays=arr)); R = R[(R.abl == 'main') & (R.strat == 'rec')]
    D = table(R, a.B); D.to_csv(f'{a.root}/decomp_table.csv')
    pd.set_option('display.width', 250)
    for k in ['h14', 'h1-30']:
        cols = [f'{m}|{k}' for m in ['MSE_e', 'MSE_eps', 'lan_truyen_rong', 'phi_tuyen', 'MSE_even', 'bias_eps', 'S', 'EV', 'EV/MSE']]
        print(f'\n== Phân rã {k} (×100, thang Z; TB seed rồi TB fold; job phân kỳ bị loại khỏi kênh 1–3, 5) ==')
        print(D[['n_job', 'n_phan_ky'] + cols].round(3).to_string())
        print(D[[f'lan_truyen_rong|{k}|lo', f'lan_truyen_rong|{k}|hi', f'MSE_eps|{k}|lo', f'MSE_eps|{k}|hi']].round(3).to_string())
    print('\n== Kênh 5 ==\n' + D[['knn|h14', 'knn|h30', 'sparse_roll|h30', 'sparse_true|h30', 'T30=EV30/EV1']].round(3).to_string())
    if a.cf:
        pairs = [('KAN-bspline|rec|', 'MLP|rec|sel'), ('KAN+curv|rec|sel', 'MLP|rec|sel'), ('KAN-bspline|rec|', 'MLP|rec|wd=0.0001')]
        C = pd.DataFrame(counterfactual(R, pairs)); C.to_csv(f'{a.root}/decomp_cf.csv', index=False)
        for k, ix in HS.items():
            S = C.assign(**{c: C[c].map(lambda v: v[ix].mean()) for c in ['netA_epsA', 'netA_epsB', 'netB_epsB', 'netB_epsA']})
            print(f'\n== Phản thực tế chéo, MSE(e^lin) ×100, {k} (TB cặp fold×seed) ==')
            print(S.groupby(['A', 'B'])[['netA_epsA', 'netA_epsB', 'netB_epsA', 'netB_epsB']].mean().round(3).to_string(), S.groupby(['A', 'B']).size().to_dict())
