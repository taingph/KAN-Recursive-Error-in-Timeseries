# Bao cao sau lo 6: E1, MCS (loss dang ky truoc va loss tuong doi), C3-C6 voi 10 seed cho KAN goc/MLP.
# Chay: powershell -File pilots/p6_final.ps1 -> results/main/report_final_{mse,rel}.txt
$proj = Split-Path $PSScriptRoot; Set-Location $proj
$base = @('run', '--no-project', '--index', 'https://download.pytorch.org/whl/cu130', '--with', 'pandas', '--with', 'openpyxl', '--with', 'numpy',
  '--with', 'scipy', '--with', 'arch', '--with', 'torch==2.14.1', 'python', 'pilots/p6_report.py', 'results\main', '--B', '2000', '--mcs',
  '--pair', 'main|KAN+curv|rec|sel;main|Ridge|rec|', '--pair', 'main|KAN+curv|rec|sel;main|KAN+curv|mimo|sel')
$variants = [ordered]@{ mse = @('--e1'); rel = @('--loss', 'rel') }
foreach ($k in $variants.Keys) {
  foreach ($try in 1..4) {  # uv doi khi loi "Failed to update Windows PE resources" (trampoline) -> thu lai
    & uv @base @($variants[$k]) 2>"results\main\report_final_$k.err" | Out-File -Encoding utf8 "results\main\report_final_$k.txt"
    if (-not (Select-String -Path "results\main\report_final_$k.err" -Pattern 'trampoline' -Quiet)) { break }; Start-Sleep 10 }
  "xong $k $(Get-Date -Format HH:mm:ss)"
}
