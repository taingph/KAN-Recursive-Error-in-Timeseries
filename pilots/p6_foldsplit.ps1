# Kiem tra xac nhan GD5 muc 5: bao cao rieng 3 fold chua dung cho thiet ke (2020H1, 2021H2, 2022H1) va 3 fold da dung.
# Chay: powershell -File pilots/p6_foldsplit.ps1 -> results/main/report_fold_{unseen,seen}.txt
$proj = Split-Path $PSScriptRoot; Set-Location $proj
$base = @('run', '--no-project', '--index', 'https://download.pytorch.org/whl/cu130', '--with', 'pandas', '--with', 'openpyxl', '--with', 'numpy',
  '--with', 'scipy', '--with', 'arch', '--with', 'torch==2.14.1', 'python', 'pilots/p6_report.py', 'results\main', '--B', '2000', '--mcs', '--e1',
  '--pair', 'main|KAN+curv|rec|sel;main|Ridge|rec|', '--pair', 'main|KAN+curv|rec|sel;main|KAN+curv|mimo|sel')
$variants = [ordered]@{ unseen = '2020H2,2021H1,2022H2'; seen = '2020H1,2021H2,2022H1' }  # gia tri = cac fold BI BO
foreach ($k in $variants.Keys) {
  foreach ($try in 1..4) {  # uv doi khi loi trampoline -> thu lai
    & uv @base '--drop-folds' $variants[$k] 2>"results\main\report_fold_$k.err" | Out-File -Encoding utf8 "results\main\report_fold_$k.txt"
    if (-not (Select-String -Path "results\main\report_fold_$k.err" -Pattern 'trampoline' -Quiet)) { break }; Start-Sleep 10 }
  "xong $k $(Get-Date -Format HH:mm:ss)"
}
