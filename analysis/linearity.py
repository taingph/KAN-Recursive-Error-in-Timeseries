"""Mức phi tuyến của mạng sau huấn luyện (mục 4.5.3): phần phương sai đầu ra không khớp được bằng hồi quy tuyến tính, và tỷ lệ nút ẩn ngoài [-1, 1].
Chạy từ thư mục gốc: python -X utf8 analysis/linearity.py"""
import sys,json; sys.path[:0]=['src','analysis']
import numpy as np,torch
from experiment import load_meta,build,data; from forecast import inputs
from report import configs
R=configs(load_meta('results/main')); R=R[(R.abl=='main')&(R.strat=='rec')&(R.seed<=4)]
for c in ['KAN+curv|rec|sel','KAN+L2|rec|sel','KAN-bspline|rec|','MLP|rec|sel']:
    o=[];hid=[]
    for r in R[R.cfg=='main|'+c].itertuples():
        d=data(r.fold,'main'); j=json.loads(str(np.load(r.file)['meta'])); X=inputs(d,np.r_[d['tr'],d['te']]); n=len(d['tr'])
        net=build(j,X.shape[1],13); net.load_state_dict(torch.load(r.file[:-4]+'.pt')); net.eval()
        with torch.no_grad(): Y=net(X).numpy(); 
        if hasattr(net,'l1') : hid.append(float((net.l1(X).abs()>1).float().mean()))
        A=np.c_[X.numpy(),np.ones(len(X))]; B=np.linalg.lstsq(A[:n],Y[:n],rcond=None)[0]; E=Y-A@B
        o.append([ (E[:n]**2).sum()/((Y[:n]-Y[:n].mean(0))**2).sum(), (E[n:]**2).sum()/((Y[n:]-Y[n:].mean(0))**2).sum()])
    print(c,len(o),'phần phi tuyến của g: train %.4f test %.4f'%tuple(np.median(o,0)),'max',np.max(o,0).round(3),'nút ẩn ngoài [-1,1]: %.4f'%(np.median(hid) if hid else -1))
