# Progress of a pilot run: counts finished model runs in the log, prints done/total, elapsed, ETA.
# Usage: .\progress.ps1 [-Log results\log.txt] [-Total 40]
param([string]$Log = "$PSScriptRoot\results\log.txt", [int]$Total = 40)
if (-not (Test-Path $Log)) { "Chua co log: $Log"; exit }
$lines = @(Get-Content $Log)  # @() keeps a 1-line log an array, so $lines[-1] is a line, not a char
if ($lines | Select-String '^done') { "XONG. Tong thoi gian: $((($lines | Select-String '^done') -split ' ')[1]) s"; exit }
$runs = $lines | Select-String '\((\d+)s\)\s*$'
$done = $runs.Count
if ($done -eq 0) { "Dang khoi dong (chua xong run nao)."; exit }
$elapsed = [int]$runs[-1].Matches[0].Groups[1].Value
$eta = [int]($elapsed / $done * ($Total - $done))
"{0}/{1} run xong ({2:P0}) | da chay {3} s | con khoang {4} s (~{5:N1} phut)" -f $done, $Total, ($done / $Total), $elapsed, $eta, ($eta / 60)
"Dong cuoi: $($lines[-1])"
if ($lines | Select-String 'Traceback|Error') { "CANH BAO: log co loi, xem $Log" }
