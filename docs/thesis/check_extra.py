"""Hai phép tính bổ sung sau khi có kết quả (mục 4.3 và 4.5.1), dùng dự báo đã lưu và đúng hàm kiểm định của pilots/p6_report.py:
(1) KAN + phạt so với các đối chứng khi bỏ độ dẫn điện khỏi mất mát (12 biến); (2) KAN + phạt so với MLP + wd đủ 10 seed.
Chạy từ gốc repo: uv run --no-project --with pandas --with numpy --with scipy --with torch --with openpyxl python -X utf8 docs/thesis/check_extra.py > docs/thesis/check_extra_output.txt"""
import sys; sys.path[:0] = ['src', 'pilots']
import numpy as np
from experiment import load_meta, data
from preprocess import VARS
from p6_report import configs, clip_diverged, rel_loss, dm_pooled, boot2
P = 'main|KAN+curv|rec|sel'; B = {'KAN-bspline': 'main|KAN-bspline|rec|', 'KAN+L2': 'main|KAN+L2|rec|sel', 'KAN+l15': 'main|KAN+l15|rec|sel', 'KAN+drop': 'main|KAN+drop|rec|sel', 'MLP+wd': 'main|MLP|rec|sel', 'Ridge': 'main|Ridge|rec|'}
R = load_meta('results/main', arrays=('rmse', 'loss')); R = R[(R.abl == 'main') & (R.strat == 'rec') & R.model.isin(['Persistence', 'KAN+curv', 'KAN-bspline', 'KAN+L2', 'KAN+l15', 'KAN+drop', 'MLP', 'Ridge'])].reset_index(drop=True)


def var_loss(R, keep):
    """Mất mát ở từng gốc, trung bình trên các biến trong keep, cùng định nghĩa với cột loss đã lưu."""
    R = R.copy()
    for i, r in R.iterrows():
        d = data(r.fold, r.abl); Q = np.load(r.file)['P']; j = d['te'][:, None] + np.arange(Q.shape[1])
        X = d['sc'].inverse(Q.reshape(-1, 13)).reshape(Q.shape); e = np.where(d['M'][j], ((X - d['X'][j]) / d['sd']) ** 2, np.nan)
        R.at[i, 'loss'] = np.nanmean(e[:, :, keep], 2)
    return R


def show(tag, R, names):
    R = configs(clip_diverged(R))
    for n in names:
        for hz in ('h14', 'h1-30'):
            z, b = dm_pooled(R, P, B[n], hz), boot2(R, P, B[n], hz); s = [R[(R.cfg == c)].groupby('fold').size().unique().tolist() for c in (P, B[n])]
            print(f"{tag} | {n} | {hz} | {b['est']:+.5f} ({b['lo']:+.5f}; {b['hi']:+.5f}) | z={z['z']:+.3f} p2={z['p_two']:.4f} | seed {s}", flush=True)


if __name__ == '__main__':
    W = var_loss(R, list(range(13))); print('kiểm: mất mát 13 biến tính lại lệch bản đã lưu tối đa (tương đối)', f"{max(np.nanmax(np.abs(a - b) / np.maximum(np.abs(b), 1e-9)) for a, b in zip(W.loss, R.loss)):.1e}")
    show('bỏ độ dẫn điện', var_loss(R, [i for i, v in enumerate(VARS) if v != 'Dodan_vao_nha_may']), B)
    show('10 seed, thước đo chính', R, ['MLP+wd']); show('10 seed, bỏ 2020H1', R[R.fold != '2020H1'].reset_index(drop=True), ['MLP+wd']); show('10 seed, loss tương đối', rel_loss(R), ['MLP+wd'])
