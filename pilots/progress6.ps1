# Tien do thuc nghiem chinh (src/experiment.py). Chay bat ky luc nao, ke ca khi tien trinh dang chay ngam.
# Usage: powershell -File pilots/progress6.ps1 [-Root results\main] [-Errors 3]
# Doc: <Root>\status.json (tien trinh ghi), <Root>\plan_b*.csv (danh sach job + don gia), <Root>\jobs\*.npz (job da xong),
#      <Root>\errors.jsonl (job hong). ETA = phan chi phi con lai / toc do (chi phi da xong trong phien nay / thoi gian da chay).
param([string]$Root = "$PSScriptRoot\..\results\main", [int]$Errors = 3)
if (-not (Test-Path "$Root\status.json")) { "Chua co status.json trong $Root (chua chay?)"; exit }
$st = Get-Content "$Root\status.json" -Raw | ConvertFrom-Json
$now = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$done = @{}; $sess = @{}
Get-ChildItem "$Root\jobs\*.npz" -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike '*.tmp.npz' } | ForEach-Object {
  $k = $_.BaseName; $done[$k] = 1
  if (([DateTimeOffset]$_.LastWriteTimeUtc).ToUnixTimeSeconds() -ge $st.started) { $sess[$k] = 1 } }
$alive = $null -ne (Get-Process -Id $st.pid -ErrorAction SilentlyContinue)
$state = if ($st.finished) { 'DA KET THUC' } elseif ($alive) { 'DANG CHAY' } else { 'DA DUNG (tien trinh khong con) -> chay lai cung lenh de resume' }
"Phien {0} | dot {1} | {2} | pid {3} | device {4} | code {5} | torch {6}" -f $st.session, $st.batch, $state, $st.pid, $st.device, $st.code, $st.torch
foreach ($p in Get-ChildItem "$Root\plan_b*.csv" | Sort-Object Name) {
  $rows = Import-Csv $p.FullName; $b = $rows[0].batch
  $n = $rows.Count; $nd = @($rows | Where-Object { $done.ContainsKey($_.fid) }).Count
  $c = ($rows | Measure-Object -Property cost -Sum).Sum
  $cd = (@($rows | Where-Object { $done.ContainsKey($_.fid) }) | Measure-Object -Property cost -Sum).Sum
  $line = "  Dot {0}: {1}/{2} job ({3:P0}), chi phi {4:P0}" -f $b, $nd, $n, ($nd / [math]::Max($n, 1)), ($cd / [math]::Max($c, 1))
  if ("$b" -eq "$($st.batch)") {
    $el = $(if ($st.finished) { $st.finished } else { $now }) - $st.started
    $cs = (@($rows | Where-Object { $sess.ContainsKey($_.fid) }) | Measure-Object -Property cost -Sum).Sum
    $line += " | da chay {0:N1} phut" -f ($el / 60)
    if ($cs -gt 0 -and -not $st.finished -and $alive) { $eta = ($c - $cd) / ($cs / $el); $line += " | ETA ~{0:N0} phut (~{1:HH:mm})" -f ($eta / 60), (Get-Date).AddSeconds($eta) }
    elseif (-not $st.finished -and $alive) { $line += " | ETA: chua co job nao xong trong phien nay" }
  }
  $line }
if (-not $st.finished) {
  "  Dang lam: {0} | heartbeat {1} s truoc" -f $st.group_now, ($now - [int]$st.heartbeat)
  if ($alive -and ($now - $st.heartbeat) -gt 300) { "  CANH BAO: heartbeat > 5 phut (vong chinh ghi moi 5 s) -> tien trinh co the bi treo" } }
if (Test-Path "$Root\errors.jsonl") {
  $er = @(Get-Content "$Root\errors.jsonl" -Encoding UTF8 | Where-Object { $_ } | ForEach-Object { $_ | ConvertFrom-Json })
  $es = @($er | Where-Object { $_.session -eq $st.session })
  "  Loi: {0} trong phien nay, {1} tong (chi tiet: errors.jsonl; job loi se chay lai khi resume)" -f $es.Count, $er.Count
  $es | Select-Object -Last $Errors | ForEach-Object { "    - {0}: {1}" -f $_.job, (($_.tb -split "`n") | Where-Object { $_.Trim() } | Select-Object -Last 1) } }
else { "  Loi: 0" }
if (Test-Path "$Root\run.log") { "  Dong log cuoi: " + (Get-Content "$Root\run.log" -Encoding UTF8 -Tail 1) }
