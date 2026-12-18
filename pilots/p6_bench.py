"""Benchmark phần cứng GĐ6 (docs/phase6_plan_risks.md mục 1): chọn cách song song bằng số đo.
Đo giây cho mỗi (mô hình × epoch), có tính đánh giá val rollout 30 bước mỗi 10 epoch như `fit`, trên fold 2022H2 (train dài nhất).
  one  <xlsx> <workload> <S> <threads> <device> <epochs> [plain]  — 1 tiến trình, S mô hình trong 1 tensor (vmap);
                                                                    'plain' = dùng fit gốc của p5_pilot (S lần tuần tự)
  par  <xlsx> <P> <workload> <S> <threads> <device> <epochs>      — P tiến trình 'one' chạy đồng thời, đo thông lượng gộp
workload: mlp | kan | kan_curv | roll14 | gru | mimo_kan
In ra 1 dòng JSON: s_per_model_epoch (một tiến trình) hoặc thông lượng model·epoch/giây (par).
"""
import sys, os, time, json, subprocess, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'src'), HERE]


def one(xlsx, wl, S, threads, dev, epochs, plain=False):
    from p4_pilot import fold_data, make, inputs, truth, T, H
    from p5_pilot import fit, one_step_d, k_step as k_step1, GRUNet
    from decompose import windows_at
    import vtrain as V
    torch.set_num_threads(threads); d = fold_data(xlsx, '2022H2', 15); m = d['Z'].shape[1]; i = 15 * m + d['CAL'].shape[1]
    kw = dict(max_ep=epochs, patience=10 ** 9); t0 = time.time()
    name = {'mlp': 'MLP', 'gru': 'GRU'}.get(wl, 'KAN-bspline')
    mk = (lambda: GRUNet(15, m, i - 15 * m)) if wl == 'gru' else (lambda: make(name, i, m * (H if wl == 'mimo_kan' else 1)))
    if plain or wl == 'gru':  # GRU: vmap không hỗ trợ nn.GRU -> luôn chạy tuần tự
        assert dev == 'cpu'
        for s in range(S):
            torch.manual_seed(s); net = mk()
            fit(net, d, k_step1(d, 14) if wl == 'roll14' else one_step_d(d, lam=10. if wl == 'kan_curv' else 0.), **kw)
    else:
        D = lambda a: T(a).to(dev); tr, va = d['tr'], d['va']; Tv, Mv = truth(d, va); nets = []
        for s in range(S): torch.manual_seed(s); nets.append(mk().to(dev))
        st = V.Stack(nets); wd = torch.full((S,), 1e-4, device=dev)
        if wl == 'mimo_kan':
            Yn, Mn = truth(d, tr)
            loss = V.one_step(D(inputs(d, tr)), D(Yn).flatten(1), D(Mn).flatten(1), D(d['Z'][tr - 1]).repeat(1, H))
            val = V.direct_val(D(inputs(d, va)), D(d['Z'][va - 1]), D(Tv), D(Mv))
        else:
            if wl == 'roll14':
                j = tr[:, None] + np.arange(14)
                loss = V.k_step(D(windows_at(d['Z'], tr, 15)), D(d['Z'][j]), D(d['M'][j]), D(d['CAL'][j]), 14)
            else:
                loss = V.one_step(D(inputs(d, tr)), D(d['Z'][tr]), D(d['M'][tr]), D(d['Z'][tr - 1]),
                                  lam=torch.full((S,), 10., device=dev) if wl == 'kan_curv' else None)
            val = V.rollout_val(D(windows_at(d['Z'], va, 15)), D(d['CAL'][va[:, None] + np.arange(H)]), D(Tv), D(Mv))
        t0 = time.time(); V.vfit(st, loss, val, wd, **kw)
        if dev == 'cuda': torch.cuda.synchronize()
    dt = time.time() - t0
    return dict(wl=wl, S=S, threads=threads, dev=dev, epochs=epochs, plain=plain, wall=round(dt, 2), s_per_model_epoch=dt / (S * epochs))


def par(xlsx, P, wl, S, threads, dev, epochs):
    cmd = [sys.executable, __file__, 'one', xlsx, wl, str(S), str(threads), dev, str(epochs)]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads))
    t0 = time.time(); ps = [subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, env=env) for _ in range(P)]
    outs = [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in ps]; wall = time.time() - t0
    work = sum(o['wall'] for o in outs) / P  # wall của phần huấn luyện (bỏ thời gian nạp dữ liệu)
    return dict(mode='par', P=P, wl=wl, S=S, threads=threads, dev=dev, epochs=epochs, wall_total=round(wall, 1),
                train_wall_mean=round(work, 2), model_epochs_per_s=P * S * epochs / max(o['wall'] for o in outs))


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'one': r = one(a[2], a[3], int(a[4]), int(a[5]), a[6], int(a[7]), len(a) > 8 and a[8] == 'plain')
    else: r = par(a[2], int(a[3]), a[4], int(a[5]), int(a[6]), a[7], int(a[8]))
    print(json.dumps(r), flush=True)
