# Khoi dong (hoac chay tiep) mot dot thuc nghiem chinh, chay ngam, doc lap voi cua so hien tai.
# Usage: powershell -File pilots/run_main.ps1 -Batch 1 [-Root results\main] [-Extra "--seeds 0-4 --cpu-workers 12"]
# Resume: chay lai dung lenh nay; job da xong duoc bo qua. Theo doi: powershell -File pilots/progress6.ps1 -Root <Root>
# Dung: Stop-Process -Id (Get-Content <Root>\status.json | ConvertFrom-Json).pid  (job dang do se chay lai khi resume)
param([int]$Batch = 1, [string]$Root = "results\main", [string]$Extra = "")
$proj = Split-Path $PSScriptRoot; Set-Location $proj
New-Item -ItemType Directory -Force $Root | Out-Null
if (Test-Path "$Root\status.json") {
  $st = Get-Content "$Root\status.json" -Raw | ConvertFrom-Json
  if (-not $st.finished -and (Get-Process -Id $st.pid -ErrorAction SilentlyContinue)) { "Dot $($st.batch) dang chay (pid $($st.pid)); khong khoi dong them."; exit 1 } }
# torch ban CUDA 13.0 (benchmark GD6); ghim phien ban de tai lap
$cmd = "uv run --no-project --index https://download.pytorch.org/whl/cu130 --with pandas --with openpyxl --with numpy --with scipy --with torch==2.14.1 python src/experiment.py run --batch $Batch --root $Root $Extra *> $Root\console_b$Batch.txt"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile", "-Command", $cmd
"Da khoi dong dot $Batch -> $Root. Theo doi: powershell -File pilots/progress6.ps1 -Root $Root"
