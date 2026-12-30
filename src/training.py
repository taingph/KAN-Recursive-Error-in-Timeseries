"""Huấn luyện từng mạng riêng lẻ (dùng cho GRU và để đối chiếu với bản vmap trong vtrain.py), mạng GRU và dropout theo cạnh cho KAN."""
import copy, types, torch, torch.nn as nn, torch.nn.functional as F
from forecast import T, inputs, rec_step, rollout, val_score


class GRUNet(nn.Module):
    """GRU 1 bước trên cửa sổ L ngày (cũ -> mới) + lịch của ngày dự báo ở đầu ra. Cùng giao diện F(s, c) để phân rã được."""
    def __init__(s, L, m, c, hid=56):
        super().__init__(); s.L, s.m = L, m; s.gru = nn.GRU(m, hid, batch_first=True); s.head = nn.Linear(hid + c, m)
    def forward(s, x):
        w = x[:, :s.L * s.m].reshape(-1, s.L, s.m).flip(1); _, h = s.gru(w)
        return s.head(torch.cat([h[0], x[:, s.L * s.m:]], 1))


def fit(net, d, loss_fn, lr=3e-3, wd=1e-4, max_ep=4000, every=10, patience=40):
    """Vòng huấn luyện chung: full-batch Adam (weight_decay = L2 coupled ≡ + wd/2·‖θ‖²), dừng sớm theo MSE rollout val."""
    pred = lambda idx: rollout(rec_step(net, 1), d, idx)
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=wd); best, state, bad = 1e9, None, 0
    for ep in range(max_ep):
        net.train(); opt.zero_grad(); loss_fn(net, ep).backward(); opt.step()
        if ep % every == 0:
            net.eval(); v = val_score(d, pred)
            if v < best - 1e-6: best, state, bad = v, copy.deepcopy(net.state_dict()), 0
            else: bad += 1
            if bad > patience: break
    net.load_state_dict(state); net.eval(); return best, ep


def one_step(A, Y, Mk, base, lam=0., reg='curvature'):
    def f(net, ep):
        l = (((net(A) + base - Y) ** 2) * Mk).sum() / Mk.sum()
        return l + lam * getattr(net, reg)() if lam else l
    return f


def one_step_d(d, **kw):
    tr = d['tr']; return one_step(inputs(d, tr), T(d['Z'][tr]), T(d['M'][tr]), T(d['Z'][tr - 1]), **kw)


def dropkan(net, p):
    """Dropout theo cạnh cho KAN (kiểu DropKAN): tắt ngẫu nhiên từng hàm cạnh φ_oi khi học, chia (1−p); tắt khi eval."""
    def fwd(s, x):
        e = F.silu(x).unsqueeze(-2) * s.base.weight + torch.einsum('...ij,oij->...oi', s.phi(x), s.coef)
        if s.training: e = e * (torch.rand_like(e) > p) / (1 - p)
        return e.sum(-1)
    for l in (net.l1, net.l2): l.forward = types.MethodType(fwd, l)
    return net
