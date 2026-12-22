"""Kiểm lớp KAN tự cài với SciPy (hàm cơ sở B-spline và công thức 3.3). Chạy từ gốc repo:
uv run --no-project --with torch --with numpy --with scipy python -X utf8 docs/thesis/check_spline.py"""
import sys; sys.path.insert(0,'src')
import torch,numpy as np
from scipy.interpolate import BSpline
from kan_family import KANLayer,_self_check
L=KANLayer(4,3,'bspline',G=5).double(); x=torch.rand(500,4,dtype=torch.float64)*2-1; g=L.grid.numpy(); n=L.coef.shape[-1]
B=np.stack([BSpline.basis_element(g[j:j+5],extrapolate=False)(x.numpy()) for j in range(n)],-1); B=np.nan_to_num(B)
print('n basis',n,'max |basis - scipy|',np.abs(B-L.phi(x).detach().numpy()).max())
c=L.coef.detach().numpy(); w=L.base.weight.detach().numpy(); X=x.numpy(); si=X/(1+np.exp(-X))
print('max |forward - CT(3.3)|',np.abs(si@w.T+np.einsum('sij,oij->so',B,c)-L(x).detach().numpy()).max()); _self_check()
