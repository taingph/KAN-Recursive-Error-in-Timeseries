# Do nhay cho co lo 2 (phase6 muc 8): kiem dinh voi loss da cat (mac dinh), bo fold 2020H1, va loss tuong doi theo bien.
# Chay: powershell -File pilots/p6_flags.ps1   -> results/main/report_flag_{clip,no2020H1,rel}.txt
$proj = Split-Path $PSScriptRoot; Set-Location $proj
$base = @('run', '--no-project', '--with', 'pandas', '--with', 'openpyxl', '--with', 'numpy', '--with', 'scipy', '--with', 'torch', 'python',
  'pilots/p6_report.py', 'results\main', '--B', '2000',
  '--pair', 'main|KAN+curv|rec|sel;main|Ridge|rec|', '--pair', 'main|KAN+curv|rec|sel;main|MLP|rec|sel',
  '--pair', 'main|KAN+curv|rec|sel;main|KAN+curv|mimo|sel')
$variants = [ordered]@{ clip = @(); no2020H1 = @('--drop-folds', '2020H1'); rel = @('--loss', 'rel') }
foreach ($k in $variants.Keys) {
  & uv @base @($variants[$k]) 2>$null | Out-File -Encoding utf8 "results\main\report_flag_$k.txt"
  "xong $k $(Get-Date -Format HH:mm:ss)"
}
