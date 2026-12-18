# Ma tran benchmark GD6. Ket qua: pilots/results/p6_bench.jsonl (moi dong 1 cau hinh). Tien do: so dong / tong so cau hinh.
# Chay: powershell -File pilots/p6_bench.ps1
$root = Split-Path $PSScriptRoot; Set-Location $root
$x = "data/raw/CLN_SG_V2.xlsx"; $out = "pilots/results/p6_bench.jsonl"
$cpu = "uv run --no-project --with pandas --with openpyxl --with numpy --with torch --with scipy python pilots/p6_bench.py"
$gpu = "uv run --no-project --index https://download.pytorch.org/whl/cu130 --with pandas --with openpyxl --with numpy --with torch --with scipy python pilots/p6_bench.py"
$jobs = @(
  # CPU, KAN 1 buoc, nhieu tien trinh x so luong (fit goc, khong vmap)
  "$cpu par $x 1 kan 1 8 cpu 100", "$cpu par $x 2 kan 1 8 cpu 100", "$cpu par $x 3 kan 1 4 cpu 100", "$cpu par $x 4 kan 1 4 cpu 100",
  "$cpu par $x 8 kan 1 2 cpu 100", "$cpu par $x 8 kan 1 1 cpu 100", "$cpu par $x 12 kan 1 1 cpu 100", "$cpu par $x 16 kan 1 1 cpu 100",
  # CPU, vmap trong moi tien trinh
  "$cpu par $x 8 kan 5 2 cpu 100", "$cpu par $x 16 kan 5 1 cpu 100",
  # GPU, vmap
  "$gpu one $x kan 1 1 cuda 100", "$gpu one $x kan 5 1 cuda 100", "$gpu one $x kan 15 1 cuda 100", "$gpu one $x kan 30 1 cuda 100",
  "$gpu one $x kan 60 1 cuda 100", "$gpu one $x kan_curv 30 1 cuda 100", "$gpu one $x mimo_kan 30 1 cuda 100",
  "$gpu one $x mlp 30 1 cuda 100", "$gpu one $x mlp 120 1 cuda 100", "$gpu one $x roll14 5 1 cuda 20", "$gpu one $x roll14 15 1 cuda 20",
  "$gpu one $x roll14 30 1 cuda 20",
  # CPU, cac workload khac o cau hinh 16 x 1 luong (don gia)
  "$cpu par $x 16 mlp 1 1 cpu 100", "$cpu par $x 16 kan_curv 1 1 cpu 100", "$cpu par $x 16 mimo_kan 1 1 cpu 100",
  "$cpu par $x 16 gru 1 1 cpu 50", "$cpu par $x 16 roll14 1 1 cpu 20", "$cpu par $x 8 roll14 1 2 cpu 20"
)
"# start $(Get-Date -Format s) total=$($jobs.Count)" | Out-File -Append -Encoding utf8 "$out.log"
$i = 0
foreach ($j in $jobs) {
  $i++; $t = Get-Date
  $r = Invoke-Expression $j 2>&1 | Select-Object -Last 1
  "$r" | Out-File -Append -Encoding utf8 $out
  "[$i/$($jobs.Count)] $([int]((Get-Date) - $t).TotalSeconds)s $j" | Out-File -Append -Encoding utf8 "$out.log"
}
"done $(Get-Date -Format s)" | Out-File -Append -Encoding utf8 "$out.log"
