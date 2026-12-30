"""Khối dùng chung cho dự báo: dữ liệu theo fold, đặc trưng lịch (mùa + triều), rollout đệ quy, dự báo MIMO,
hồi quy Ridge, khởi tạo mạng và thước đo sai số.
Mô hình dự báo sai phân (diff = 1): đầu ra mạng + mức của ngày gần nhất."""
import numpy as np, pandas as pd, torch
from preprocess import folds, fold_indices, build, Scaler
from kan_family import KAN, mlp
from decompose import windows_at, mmse

torch.set_num_threads(4)
H = 30
T = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)
HALF_LUNAR = 29.530589 / 2  # chu kỳ triều cường–triều kém (ngày)
NEW_MOON = pd.Timestamp('2000-01-06')


def exo(dates, idx, kind):
    if kind == 'none': return np.zeros((len(idx), 0))
    d = dates[idx]; w = 2 * np.pi * d.dayofyear.values / 365.25
    E = [np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w)]
    if kind == 'year+tide':
        u = 2 * np.pi * ((d - NEW_MOON).days.values / HALF_LUNAR); E += [np.sin(u), np.cos(u)]
    return np.stack(E, 1)


def fold_data(xlsx, fname, L):
    f = next(f for f in folds(None) if f['name'] == fname); D = build(xlsx, f); X, M, dates = D['X'], D['M'], D['dates']
    tr, va, te, i_tr = fold_indices(dates, f, L, H)
    sc = Scaler(D['cols']).fit(X[:i_tr], M[:i_tr]); Z = sc.transform(X)
    sd = np.array([X[:i_tr][M[:i_tr, j], j].std() for j in range(X.shape[1])])
    return dict(X=X, M=M, Z=Z, sc=sc, sd=sd, CAL=exo(dates, np.arange(len(dates)), 'year+tide'), tr=tr, va=va, te=te, L=L)


def inputs(d, idx): return torch.cat([T(windows_at(d['Z'], idx, d['L'])).flip(1).flatten(1), T(d['CAL'][idx])], 1)


def rec_step(net, diff):
    return lambda w, c: net(torch.cat([w.flip(1).flatten(1), c], 1)) + (w[:, -1] if diff else 0)


def rollout(step, d, idx):
    hat = T(windows_at(d['Z'], idx, d['L'])); P = []
    with torch.no_grad():
        for h in range(H):
            p = step(hat, T(d['CAL'][idx + h])); P.append(p); hat = torch.cat([hat[:, 1:], p[:, None]], 1)
    return torch.stack(P, 1).numpy()


def direct_pred(net, d, idx, diff):
    with torch.no_grad():
        return (net(inputs(d, idx)).view(len(idx), H, -1) + (T(d['Z'][idx - 1])[:, None] if diff else 0)).numpy()


def truth(d, idx):
    j = idx[:, None] + np.arange(H); return d['Z'][j], d['M'][j]


def val_score(d, pred_fn):
    Tt, Mk = truth(d, d['va']); return float(mmse(pred_fn(d['va']) - Tt, Mk).mean())


class Ridge(torch.nn.Module):
    """Ridge theo từng cột đầu ra, chỉ học trên mục tiêu quan sát; λ chọn theo MSE rollout val."""
    def __init__(s, W): super().__init__(); s.W = T(W)
    def forward(s, x): return x @ s.W[:-1] + s.W[-1]


def fit_ridge(d, kind, diff, lams=(1e-2, 1e-1, 1, 10, 100)):
    tr = d['tr']; A = np.c_[inputs(d, tr).numpy(), np.ones(len(tr))]
    if kind == 'rec': Y, Mk = d['Z'][tr] - (d['Z'][tr - 1] if diff else 0), d['M'][tr]
    else:
        Yn, Mn = truth(d, tr); Y = (Yn - (d['Z'][tr - 1][:, None] if diff else 0)).reshape(len(tr), -1); Mk = Mn.reshape(len(tr), -1)
    best = None
    for lam in lams:
        W = np.stack([np.linalg.solve(A[Mk[:, j]].T @ A[Mk[:, j]] + lam * np.eye(A.shape[1]), A[Mk[:, j]].T @ Y[Mk[:, j], j])
                      for j in range(Y.shape[1])], 1)
        net = Ridge(W)
        v = val_score(d, (lambda idx: rollout(rec_step(net, diff), d, idx)) if kind == 'rec' else (lambda idx: direct_pred(net, d, idx, diff)))
        if best is None or v < best[0]: best = (v, net)
    return best[1], best[0]


def rmse_orig(d, Pz, idx):
    """RMSE theo std-train của giá trị gốc, chỉ trên ô quan sát, trung bình các biến -> (H,)."""
    n, m = len(idx), Pz.shape[-1]; j = idx[:, None] + np.arange(H)
    P = d['sc'].inverse(Pz.reshape(-1, m)).reshape(n, H, m)
    return np.sqrt(np.nanmean(np.where(d['M'][j], ((P - d['X'][j]) / d['sd']) ** 2, np.nan), 0)).mean(1)


def make(name, i, o):
    if name == 'MLP': return mlp(i, 64, o)
    basis = name.split('-')[1]
    return KAN(i, 8, o, basis, G={'bspline': 5, 'bspline_tanh': 5, 'rbf': 8, 'cheb': 7}[basis])  # cùng 8 hàm basis/cạnh


def loss_orig(d, P, idx):
    """Loss theo gốc cho DM: bình phương sai số theo std-train của giá trị gốc, TB các biến trên ô quan sát -> (n, H)."""
    n, m = len(idx), P.shape[-1]; j = idx[:, None] + np.arange(H)
    X = d['sc'].inverse(P.reshape(-1, m)).reshape(n, H, m)
    return np.nanmean(np.where(d['M'][j], ((X - d['X'][j]) / d['sd']) ** 2, np.nan), 2)
