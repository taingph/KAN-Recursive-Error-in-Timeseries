"""Khung đo năm kênh sai số đệ quy (RQ1) — định nghĩa: docs/phase4_method.md, mục 1.

Ký hiệu: s_h = cửa sổ trạng thái thật (L ngày) trước thời điểm t+h; ŝ_h = cửa sổ do mô hình tự sinh khi rollout;
δ_h = ŝ_h − s_h; F = ánh xạ 1 bước (cửa sổ, lịch) -> mức ngày kế tiếp (đã gồm "+ x_{t-1}" nếu dự báo sai phân).
Đồng nhất thức CHÍNH XÁC (không phần dư), với mỗi gốc và mỗi h:
    e_h = F(ŝ_h) − x_h = ε_h + odd_h + even_h
    ε_h    = F(s_h) − x_h                              kênh 1: sai số 1 bước tại trạng thái thật
    odd_h  = [F(s_h+δ_h) − F(s_h−δ_h)]/2 = J δ_h + O(δ³)   kênh 2: lan truyền (bậc nhất)
    even_h = [F(s_h+δ_h) + F(s_h−δ_h) − 2F(s_h)]/2 = ½ δᵀ∇²F δ + O(δ⁴)  kênh 3: độ cong
Phản thực tế tuyến tính hóa: e^lin_h = ε_h + J(s_h)·δ^lin_h (chỉ lan truyền bậc nhất sai số 1 bước, không có độ cong);
MSE(e) − MSE(e^lin) = phần do phi tuyến (độ cong + bậc cao) tích lũy qua các bước.
Kênh 4 (phương sai ước lượng) và kênh 5 (rời miền quan sát) tính ở `ensemble_split` và `ood`.
"""
import numpy as np, torch


def windows_at(Z, idx, L):
    return np.stack([Z[t - L:t] for t in idx])  # (n, L, m), cũ -> mới


def decompose(step, Z, CAL, origins, L, H, eps_override=None, keep=(1, 7, 14, 30)):
    """step(w (n,L,m), c (n,k)) -> (n,m) torch. Z: dữ liệu đã chuẩn hóa (đã điền), CAL: đặc trưng lịch theo ngày.
    Trả về dict các mảng (n,H,m): e, eps, odd, even, jd (=Jδ), elin; và 'states' {h: ŝ_h} để đo rời miền.
    eps_override (n,H,m): dùng ε của mô hình khác trong phản thực tế tuyến tính (tách 'ε lớn' khỏi 'lan truyền mạnh')."""
    T = lambda a: torch.tensor(a, dtype=torch.float32)
    hat = T(windows_at(Z, origins, L)); hat_lin = hat.clone()
    out = {k: [] for k in ['e', 'eps', 'odd', 'even', 'jd', 'elin']}; states = {}
    for h in range(H):
        s = T(windows_at(Z, origins + h, L)); x = T(Z[origins + h]); c = T(CAL[origins + h])
        f = lambda w: step(w, c)
        with torch.no_grad():
            d = hat - s; f0 = f(s); fp = f(s + d); fm = f(s - d)
        eps = f0 - x
        jd = torch.func.jvp(f, (s,), (d,))[1].detach()
        e_lin_eps = T(eps_override[:, h]) if eps_override is not None else eps
        elin = e_lin_eps + torch.func.jvp(f, (s,), (hat_lin - s,))[1].detach()
        for k, v in zip(out, [fp - x, eps, (fp - fm) / 2, (fp + fm - 2 * f0) / 2, jd, elin]): out[k].append(v.numpy())
        hat = torch.cat([hat[:, 1:], fp[:, None]], 1); hat_lin = torch.cat([hat_lin[:, 1:], (x + elin)[:, None]], 1)
        if h + 1 in keep: states[h + 1] = hat.numpy().copy()
    res = {k: np.stack(v, 1) for k, v in out.items()}; res['states'] = states
    return res


def mmse(A, Mk):
    """MSE theo h trên ô quan sát: A (n,H,m), Mk (n,H,m) bool -> (H,)."""
    return np.nanmean(np.where(Mk, A ** 2, np.nan), axis=(0, 2))


def bias_share(A, Mk):
    """tỷ trọng thiên lệch hệ thống: Σ_j (mean_gốc A)² / mean A², theo h. 1 = hoàn toàn thiên lệch, ~0 = nhiễu."""
    Am = np.where(Mk, A, np.nan); mu = np.nanmean(Am, 0)  # (H, m)
    return np.nanmean(mu ** 2, 1) / np.nanmean(np.nanmean(Am ** 2, 0), 1)


def ensemble_split(P, Ttrue, Mk):
    """Kênh 4. P (S seeds, n, H, m). Đồng nhất thức chính xác: mean_s MSE_s = MSE(trung bình seed) + EV,
    EV = phương sai giữa các seed (phương sai ước lượng do khởi tạo/tối ưu). Trả về (mean_mse, mse_of_mean, ev) theo h."""
    Pm = P.mean(0)
    return (np.mean([mmse(p - Ttrue, Mk) for p in P], 0), mmse(Pm - Ttrue, Mk),
            np.nanmean(np.where(Mk, P.var(0), np.nan), axis=(0, 2)))


def probe_auc(A, B, seed=0):
    """Kênh 5 (Green et al. 2026): probe tuyến tính phân biệt trạng thái thật A với trạng thái tự sinh B (cùng thời điểm).
    Hồi quy logistic L2, chia đôi theo thời gian (nửa đầu fit, nửa sau đo, rồi đổi), trả AUC trung bình. 0,5 = không phân biệt."""
    n = len(A); X = np.r_[A.reshape(n, -1), B.reshape(n, -1)]; y = np.r_[np.zeros(n), np.ones(n)]
    half = np.r_[np.arange(n) < n // 2, np.arange(n) < n // 2]; aucs = []
    for tr in [half, ~half]:
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6; Xs = torch.tensor((X - mu) / sd, dtype=torch.float32)
        w = torch.zeros(X.shape[1] + 1, requires_grad=True); yt = torch.tensor(y, dtype=torch.float32)
        opt = torch.optim.LBFGS([w], max_iter=200)
        def closure():
            opt.zero_grad(); z = Xs[tr] @ w[:-1] + w[-1]
            l = torch.nn.functional.binary_cross_entropy_with_logits(z, yt[tr]) + 1e-2 * w[:-1].pow(2).sum(); l.backward(); return l
        opt.step(closure)
        with torch.no_grad(): sc = (Xs[~tr] @ w[:-1] + w[-1]).numpy()
        yy = y[~tr]; r = sc.argsort().argsort() + 1  # AUC = thống kê Mann–Whitney
        aucs.append((r[yy == 1].sum() - (yy == 1).sum() * ((yy == 1).sum() + 1) / 2) / ((yy == 1).sum() * (yy == 0).sum()))
    return float(np.mean(aucs))


def knn_ratio(Wtrain, A, B):
    """Kênh 5: khoảng cách tới cửa sổ train gần nhất, tỷ số trung vị (tự sinh / thật). > 1 = rời xa dữ liệu đã thấy."""
    d = lambda Q: np.sqrt(((Q.reshape(len(Q), 1, -1) - Wtrain.reshape(1, len(Wtrain), -1)) ** 2).sum(-1)).min(1)
    return float(np.median(d(B)) / np.median(d(A)))


def sparse_frac(Wtrain, Q, G=5, thr=0.02):
    """Kênh 5 (đặc thù spline): tỷ lệ tọa độ đầu vào rơi vào ô lưới (G ô đều trên [-1,1] + 2 ô ngoài) mà train
    chiếm < thr số điểm của tọa độ đó — ô 'thưa dữ liệu', nơi hệ số spline được ước lượng từ ít mẫu (GĐ2, mục 2.2)."""
    edges = np.r_[-np.inf, np.linspace(-1, 1, G + 1), np.inf]
    a, q = Wtrain.reshape(len(Wtrain), -1), Q.reshape(len(Q), -1)
    occ = np.stack([np.histogram(a[:, j], edges)[0] / len(a) for j in range(a.shape[1])])  # (dim, G+2)
    cell = np.stack([np.clip(np.searchsorted(edges, q[:, j]) - 1, 0, G + 1) for j in range(q.shape[1])], 1)
    return float((occ[np.arange(q.shape[1])[None], cell] < thr).mean())


def _self_check():
    """Đồng nhất thức e = ε + odd + even đúng tới sai số máy; mô hình tuyến tính có even = 0 và e = e^lin."""
    rng = np.random.default_rng(0); L, m, H = 3, 2, 6; Z = rng.normal(size=(60, m)) * 0.3; CAL = np.zeros((60, 1))
    A = torch.tensor(rng.normal(size=(L * m, m)) * 0.3, dtype=torch.float32)
    lin = lambda w, c: w.flip(1).flatten(1) @ A
    nl = lambda w, c: torch.tanh(w.flip(1).flatten(1) @ A) + 0.3 * (w[:, -1] ** 2)
    org = np.arange(L, 40)
    for fn, linear in [(lin, True), (nl, False)]:
        r = decompose(fn, Z, CAL, org, L, H)
        assert np.allclose(r['e'], r['eps'] + r['odd'] + r['even'], atol=1e-5)
        if linear: assert np.abs(r['even']).max() < 1e-5 and np.allclose(r['e'], r['elin'], atol=1e-5)
        else: assert np.abs(r['even']).max() > 1e-3
    P = rng.normal(size=(4, 5, H, m)); Tt = rng.normal(size=(5, H, m)); Mk = np.ones_like(Tt, bool)
    a, b, ev = ensemble_split(P, Tt, Mk); assert np.allclose(a, b + ev)
    S = rng.normal(size=(200, L, m)); assert abs(probe_auc(S, rng.normal(size=(200, L, m))) - 0.5) < 0.1
    assert probe_auc(S, S + 2) > 0.95
    print('self-check OK')


if __name__ == '__main__':
    _self_check()
