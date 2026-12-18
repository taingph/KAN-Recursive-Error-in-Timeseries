"""Họ KAN cho GĐ4 (docs/phase4_method.md, mục 2): một lớp KAN = nhánh nền SiLU tuyến tính + tổ hợp basis theo từng cạnh.
    y_o = Σ_i [ w_oi·silu(x_i) + Σ_j c_oij·φ_j(x_i) ]
Ba basis, cùng cấu trúc, chỉ khác φ:
  'bspline' : B-spline bậc k trên lưới đều [-1, 1] mở rộng k ô mỗi phía (như efficient-kan) — cục bộ.
  'rbf'     : Gauss tâm đều trên [-1, 1], độ rộng = khoảng cách tâm (như FastKAN, không LayerNorm) — cục bộ.
  'cheb'    : Chebyshev T_0..T_G của tanh(x) (như ChebyKAN) — toàn cục; tanh bắt buộc vì T_n nổ ngoài [-1, 1].
Phạt độ cong (RQ2): R = mean_{cạnh} mean_{u∈lưới dày [-1,1]} (∂²φ_cạnh(u)/∂u²)², φ gồm cả nhánh SiLU, tính bằng sai phân bậc 2 trên lưới dày,
dùng chung cho cả ba basis để so sánh công bằng. Với B-spline lưới đều đây là phạt kiểu O'Sullivan (∫f''²), họ hàng gần
của P-spline sai phân bậc 2 (Eilers & Marx 1996).
Self-check (đối chiếu efficient-kan, pykan):  uv run --no-project --with torch --with numpy --with pykan
    --with git+https://github.com/Blealtan/efficient-kan python src/kan_family.py
"""
import math, torch, torch.nn as nn, torch.nn.functional as F


class KANLayer(nn.Module):
    def __init__(s, i, o, basis='bspline', G=5, k=3):
        super().__init__(); s.basis, s.k = basis, k
        if basis in ('bspline', 'bspline_tanh'):  # bspline_tanh: B-spline trên tanh(x) — nhánh kiểm soát cho Chebyshev (GĐ4 mục 2)
            h = 2 / G; s.register_buffer('grid', torch.arange(-k, G + k + 1, dtype=torch.float32) * h - 1); nb = G + k
        elif basis == 'rbf':
            s.register_buffer('ctr', torch.linspace(-1, 1, G)); s.width = 2 / (G - 1); nb = G
        elif basis == 'cheb':
            nb = G + 1
        else: raise ValueError(basis)
        s.base = nn.Linear(i, o, bias=False)
        s.coef = nn.Parameter(torch.randn(o, i, nb) * 0.1 / math.sqrt(i))
        s.register_buffer('u', torch.linspace(-1, 1, 101))  # lưới dày để đo/phạt độ cong

    def phi(s, x):  # x (..., i) -> (..., i, nb)
        if s.basis.startswith('bspline'):
            g, x = s.grid, (torch.tanh(x) if s.basis == 'bspline_tanh' else x).unsqueeze(-1)
            B = ((x >= g[:-1]) & (x < g[1:])).to(x.dtype)
            for p in range(1, s.k + 1):
                B = (x - g[:-(p + 1)]) / (g[p:-1] - g[:-(p + 1)]) * B[..., :-1] + \
                    (g[p + 1:] - x) / (g[p + 1:] - g[1:-p]) * B[..., 1:]
            return B
        if s.basis == 'rbf':
            return torch.exp(-((x.unsqueeze(-1) - s.ctr) / s.width) ** 2)
        t = torch.tanh(x); T = [torch.ones_like(t), t]
        for _ in range(2, s.coef.shape[-1]): T.append(2 * t * T[-1] - T[-2])
        return torch.stack(T[:s.coef.shape[-1]], -1)

    def forward(s, x):
        return s.base(F.silu(x)) + torch.einsum('...ij,oij->...o', s.phi(x), s.coef)

    def curvature(s):
        """mean (φ''(u))² trên lưới dày cho TOÀN BỘ φ_oi(u) = w_oi·silu(u) + Σ_n c_oin·B_n(u) của mọi cạnh.
        Phạt cả nhánh SiLU (Bagrow 2026, mục 3 và 7): nếu bỏ, w_oi gánh độ cong mà không tốn phạt."""
        P = torch.cat([s.phi(s.u[:, None]).squeeze(1), F.silu(s.u)[:, None]], 1)  # (101, nb+1)
        d = s.u[1] - s.u[0]
        D2 = (P[2:] - 2 * P[1:-1] + P[:-2]) / d ** 2  # (99, nb+1)
        W = torch.cat([s.coef, s.base.weight.unsqueeze(-1)], -1)                 # (o, i, nb+1)
        return torch.einsum('un,oin->uoi', D2, W).pow(2).mean()

    def l15(s):
        """Chuẩn (2,2,1) của Wᵀ theo LipKAN (Li et al., NeurIPS 2025, Alg. 1): Σ_o ‖W_o‖_F, nhóm theo nơ-ron ra
        (giống ‖Wᵀ‖_{2,1} của Bartlett 2017). Giả định của ta: gộp w_oi của nhánh SiLU như một hàm cơ sở nữa, cho khớp curvature()."""
        return torch.cat([s.coef, s.base.weight.unsqueeze(-1)], -1).flatten(1).norm(dim=1).sum()


class KAN(nn.Module):
    def __init__(s, i, hidden, o, basis='bspline', G=5):
        super().__init__(); s.l1, s.l2 = KANLayer(i, hidden, basis, G), KANLayer(hidden, o, basis, G)
    def forward(s, x): return s.l2(s.l1(x))
    def curvature(s): return s.l1.curvature() + s.l2.curvature()
    def l15(s): return s.l1.l15() + s.l2.l15()


def mlp(i, hidden, o): return nn.Sequential(nn.Linear(i, hidden), nn.SiLU(), nn.Linear(hidden, o))


def _self_check():
    torch.manual_seed(0)
    # 1) B-spline: phân hoạch đơn vị trong lưới; khớp efficient-kan khi chép cùng tham số
    L = KANLayer(4, 3, 'bspline', G=5); x = torch.rand(64, 4) * 1.98 - 0.99
    assert torch.allclose(L.phi(x).sum(-1), torch.ones(64, 4), atol=1e-5)
    try:
        from efficient_kan import KANLinear as EK
        ek = EK(4, 3, grid_size=5, spline_order=3, grid_range=[-1, 1], enable_standalone_scale_spline=False)
        with torch.no_grad():
            ek.base_weight.copy_(L.base.weight); ek.spline_weight.copy_(L.coef)
            assert torch.allclose(ek.grid[0], L.grid, atol=1e-6)
            assert torch.allclose(ek(x), L(x), atol=1e-5), 'lệch efficient-kan'
        print('efficient-kan: khớp tới 1e-5')
    except ImportError: print('bỏ qua efficient-kan (chưa cài)')
    try:
        from kan.spline import B_batch
        Bp = B_batch(x[:, :1], L.grid[None], k=3, extend=False)  # pykan: lưới đã mở rộng
        assert torch.allclose(Bp[:, 0], L.phi(x[:, :1])[:, 0], atol=1e-5), 'lệch pykan B_batch'
        print('pykan B_batch: khớp tới 1e-5')
    except ImportError: print('bỏ qua pykan (chưa cài)')
    Lt = KANLayer(4, 3, 'bspline_tanh', G=5)
    assert torch.allclose(Lt.phi(x), L.phi(torch.tanh(x)), atol=1e-6)
    # 2) Chebyshev: T_n(cos θ) = cos(nθ) trên miền tanh
    C = KANLayer(1, 1, 'cheb', G=4); th = torch.rand(20, 1) * 3
    xx = torch.atanh(torch.cos(th).clamp(-0.999, 0.999)); P = C.phi(xx)[:, 0]
    assert torch.allclose(P, torch.cos(torch.arange(5) * torch.acos(torch.tanh(xx))), atol=1e-4)
    # 3) phạt độ cong: = 0 khi φ tuyến tính (B-spline tái tạo đa thức bậc ≤ k: hệ số = tâm Greville), > 0 khi cong
    B = KANLayer(1, 1, 'bspline', G=5)
    with torch.no_grad():
        gre = torch.stack([B.grid[j + 1:j + 4].mean() for j in range(B.coef.shape[-1])]); B.coef.copy_(gre.view(1, 1, -1))
    assert torch.allclose(B(torch.tensor([[0.3]])) - B.base(F.silu(torch.tensor([[0.3]]))), torch.tensor([[0.3]]), atol=1e-5)
    with torch.no_grad(): B.base.weight.zero_()
    assert B.curvature() < 1e-6 and KANLayer(1, 1, 'bspline').curvature() > 0
    with torch.no_grad(): B.base.weight.fill_(1.)   # nhánh SiLU cong -> phải bị phạt
    assert B.curvature() > 1e-3
    # 4) L1.5: khớp cách tính tay
    Q = KANLayer(2, 3)
    assert torch.isclose(Q.l15(), sum(torch.sqrt((Q.coef[o] ** 2).sum() + (Q.base.weight[o] ** 2).sum()) for o in range(3)))
    print('self-check OK')


if __name__ == '__main__':
    _self_check()
