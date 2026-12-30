"""Tạo lại toàn bộ bảng, kiểm định và hình trong results/ từ results/main/jobs và results/main/sens (không huấn luyện lại).
Chạy từ thư mục gốc: python analysis/run_all.py [tên bước ...]   (không ghi tên bước = chạy hết)"""
import os, subprocess, sys

P, M = 'main|KAN+curv|rec|sel', 'results/main'
pair = lambda *cfgs: [x for c in cfgs for x in ('--pair', f'{P};{c}')]
RIDGE, MLP, MIMO = 'main|Ridge|rec|', 'main|MLP|rec|sel', 'main|KAN+curv|mimo|sel'
FINAL = ['report.py', M, '--mcs', *pair(RIDGE, MIMO)]
FLAG = ['report.py', M, '--max-seed', '4', *pair(RIDGE, MLP, MIMO)]  # phân tích độ nhạy: 5 seed cho mọi cấu hình
STEPS = {
    'report_final_mse': FINAL + ['--e1'], 'report_final_rel': FINAL + ['--loss', 'rel'],
    'report_fold_unseen': FINAL + ['--e1', '--drop-folds', '2020H2,2021H1,2022H2'],
    'report_fold_seen': FINAL + ['--e1', '--drop-folds', '2020H1,2021H2,2022H1'],
    'report_flag_no2020H1': FLAG + ['--drop-folds', '2020H1'],
    'report_decomp': ['decomposition.py', M, '--cf'], 'report_units': ['tables.py', M],
    'report_extra_tests': ['extra_tests.py'], 'report_linearity': ['linearity.py'], 'figures': ['figures.py']}

for name in sys.argv[1:] or STEPS:
    script, *args = STEPS[name]; print(name, flush=True)
    out = None if name == 'figures' else open(f'{M}/{name}.txt', 'w', encoding='utf-8')
    subprocess.run([sys.executable, '-X', 'utf8', f'analysis/{script}', *args], stdout=out, check=True, env={**os.environ, 'PYTHONUTF8': '1'})
