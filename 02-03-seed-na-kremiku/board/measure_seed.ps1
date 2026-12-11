# measure_seed.ps1 -Seed N [-Lo 84] [-Hi 132] [-Seconds 8] [-SelfTest]
# Najde pro dany seed prah A (nejnizsi bod mrizky PLL s trvalymi chybami, sum E >= 5 x oken)
# a prah B (prvni chyba, mereni 2x delsi) na desce iCESugar. Zapisuje silicon.csv a thresholds.csv.
param(
  [int]$Seed = 0,
  [double]$Lo = 84,
  [double]$Hi = 132,
  [double]$Seconds = 8,
  [switch]$SelfTest
)
$ErrorActionPreference = "Stop"
$inv = [Globalization.CultureInfo]::InvariantCulture
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$bash = "C:\Program Files\Git\bin\bash.exe"

# Parsuje jeden radek z flash_read ("HH:mm:ss.fff F=.. L=.. T=.. E=.. S=.."). Neuplny/vadny radek -> $null.
function ConvertFrom-MeasLine([string]$Line) {
  if ($Line -match '^(?:\d\d:\d\d:\d\d\.\d+\s+)?F=(\d+) L=(\d) T=(\d+) E=(\d+) S=(\d)\s*$') {
    return [pscustomobject]@{ F = [int]$Matches[1]; L = [int]$Matches[2]; T = [long]$Matches[3]; E = [int]$Matches[4]; S = [int]$Matches[5] }
  }
  return $null
}

# Kontrola oken: vrati text chyby, nebo $null kdyz je vse v poradi (L=1 vsude, F do +-0,5 % od nastaveneho).
function Test-Windows($Win, [double]$FSetKhz) {
  if (-not $Win -or $Win.Count -eq 0) { return "zadna uplna okna" }
  foreach ($w in $Win) {
    if ($w.L -ne 1) { return "L=$($w.L) (PLL nezamkla) v okne F=$($w.F)" }
    if ([math]::Abs($w.F - $FSetKhz) -gt 0.005 * $FSetKhz) { return "F=$($w.F) kHz mimo +-0,5 % od $FSetKhz kHz" }
  }
  return $null
}

if ($SelfTest) {
  $ok = $true
  function Assert-True($c, $m) { if ($c) { Write-Host "OK   $m" } else { Write-Host "FAIL $m"; $script:ok = $false } }
  $good = ConvertFrom-MeasLine "09:21:04.217 F=100504 L=1 T=06432256 E=00000 S=0"
  Assert-True ($good -and $good.F -eq 100504 -and $good.E -eq 0) "dobry radek se rozparsuje"
  Assert-True ($null -eq (Test-Windows @($good) 100500)) "dobry radek projde kontrolou"
  $badL = ConvertFrom-MeasLine "09:21:04.217 F=100504 L=0 T=06432256 E=00000 S=0"
  Assert-True ($null -ne (Test-Windows @($badL) 100500)) "L=0 selze: $(Test-Windows @($badL) 100500)"
  $badF = ConvertFrom-MeasLine "09:21:04.217 F=096000 L=1 T=06432256 E=00000 S=0"
  Assert-True ($null -ne (Test-Windows @($badF) 100500)) "spatne F selze: $(Test-Windows @($badF) 100500)"
  Assert-True ($null -eq (ConvertFrom-MeasLine "09:21:04.217 F=1005")) "useknuty radek -> `$null"
  Assert-True ($null -ne (Test-Windows @() 100500)) "prazdna sada oken selze"
  if ($ok) { Write-Host "SELFTEST OK"; exit 0 } else { exit 1 }
}

if ($Seed -le 0) { throw "Zadej -Seed N (N >= 1)" }
$sw = [Diagnostics.Stopwatch]::StartNew()
$flashScript = Join-Path $here "flash_read.ps1"

# --- mrizka: body z freqs.txt v <Lo,Hi>, ke kazdemu celociselne FMHZ, ktere na nej icepll zaokrouhli ---
$grid = foreach ($l in Get-Content (Join-Path $here "freqs.txt")) {
  if ($l -match '^\s*(\d+\.\d+)\s+\d+\s+\d+\s+\d+') { [double]::Parse($Matches[1], $inv) }
}
$grid = @($grid | Where-Object { $_ -ge $Lo - 1e-9 -and $_ -le $Hi + 1e-9 } | Sort-Object)
if ($grid.Count -lt 2) { throw "mrizka v <$Lo,$Hi> ma < 2 body" }
$allGridFull = @(foreach ($l in Get-Content (Join-Path $here "freqs.txt")) { if ($l -match '^\s*(\d+\.\d+)\s+\d+\s+\d+\s+\d+') { [double]::Parse($Matches[1], $inv) } })
function Get-NearestGrid([int]$n) { ($allGridFull | Sort-Object { [math]::Abs($_ - $n) } | Select-Object -First 1) }
$points = New-Object System.Collections.Generic.List[object]
$dropped = @()
foreach ($g in $grid) {
  $cands = @((([int][math]::Floor($g) - 1)..([int][math]::Ceiling($g) + 1)) | Where-Object { (Get-NearestGrid $_) -eq $g })
  if ($cands.Count -eq 0) { $dropped += $g; continue }
  $existing = @($cands | Where-Object { Test-Path (Join-Path $here "out\s${Seed}_f$_.bin") })
  $pick = if ($existing.Count) { $existing[0] } else { ($cands | Sort-Object { [math]::Abs($_ - $g) })[0] }
  $points.Add([pscustomobject]@{ Mhz = $g; Fmhz = $pick; Khz = $g * 1000 })
}
Write-Host ("Mrizka: {0} bodu, vynechano: {1}" -f $points.Count, $(if ($dropped) { $dropped -join ',' } else { 'zadny' }))

$siliconCsv = Join-Path $here "silicon.csv"
$threshCsv = Join-Path $here "thresholds.csv"
if (-not (Test-Path $siliconCsv)) { "cas_iso,seed,fmhz_zadano,f_set_khz,f_mereno_khz,oken,soucet_E,max_E,oken_s_chybou,lock_ok,soubor_raw" | Out-File -Encoding ascii $siliconCsv }
if (-not (Test-Path $threshCsv)) { "cas_iso,seed,prah_A_mhz,prah_B_mhz,nejvyssi_bez_chyby_mhz,pocet_nahrani,trvani_s" | Out-File -Encoding ascii $threshCsv }

$cache = @{}      # index bodu -> vysledek mereni (8 s)
$flashes = 0

function Invoke-Measure([int]$Idx, [double]$Secs) {
  $p = $points[$Idx]
  $bin = Join-Path $here "out\s${Seed}_f$($p.Fmhz).bin"
  if (-not (Test-Path $bin)) {
    Write-Host "build s$Seed f$($p.Fmhz) ..."
    & $bash -lc "cd /d/servers/weby/aixp/_arena/claude/02-03-seed-na-kremiku/board && bash build.sh $Seed $($p.Fmhz)" | Out-Null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $bin)) { throw "build.sh selhal pro seed $Seed FMHZ $($p.Fmhz)" }
  }
  $out = @(& $flashScript -Bin $bin -Seconds $Secs)
  $script:flashes++
  $rawLine = $out | Where-Object { $_ -like 'ULOZENO:*' } | Select-Object -Last 1
  $raw = if ($rawLine -match '^ULOZENO: (.+?) \(\d+ radku\)') { Split-Path -Leaf $Matches[1] } else { "?" }
  $win = @($out | Where-Object { $_ -notlike 'ULOZENO:*' } | ForEach-Object { ConvertFrom-MeasLine "$_" } | Where-Object { $_ })
  $err = Test-Windows $win $p.Khz
  $fs = @($win | ForEach-Object { $_.F } | Sort-Object)
  $med = if ($fs.Count) { if ($fs.Count % 2) { $fs[($fs.Count - 1) / 2] } else { ($fs[$fs.Count / 2 - 1] + $fs[$fs.Count / 2]) / 2 } } else { 0 }
  $sumE = ($win | Measure-Object E -Sum).Sum; if (-not $sumE) { $sumE = 0 }
  $maxE = ($win | Measure-Object E -Maximum).Maximum; if (-not $maxE) { $maxE = 0 }
  $withErr = @($win | Where-Object { $_.E -gt 0 }).Count
  $row = "{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10}" -f (Get-Date -Format "yyyy-MM-ddTHH:mm:ss"), $Seed, $p.Fmhz, $p.Khz.ToString("0", $inv), $med.ToString("0.#", $inv), $win.Count, $sumE, $maxE, $withErr, $(if ($err) { 0 } else { 1 }), $raw
  Add-Content -Encoding ascii $siliconCsv $row
  if ($err) { throw "Neplatne mereni v bode $($p.Mhz) MHz (FMHZ $($p.Fmhz)): $err" }
  $r = [pscustomobject]@{ Idx = $Idx; Mhz = $p.Mhz; Windows = $win.Count; SumE = [long]$sumE; MaxE = $maxE; WithErr = $withErr }
  Write-Host ("{0,7} MHz  oken={1,3}  sumE={2,6}  maxE={3,5}  oken_s_chybou={4}" -f $p.Mhz, $r.Windows, $r.SumE, $r.MaxE, $r.WithErr)
  return $r
}
function Test-Persistent($r) { $r.SumE -ge 5 * $r.Windows }
function Get-Cached([int]$i) { if (-not $cache.ContainsKey($i)) { $cache[$i] = Invoke-Measure $i $Seconds }; $cache[$i] }

# --- prah A: pul enim, nejnizsi trvaly bod ---
$n = $points.Count
if (-not (Test-Persistent (Get-Cached ($n - 1)))) { throw "Horni bod $($points[$n-1].Mhz) MHz nema trvale chyby; prah A v <$Lo,$Hi> nenalezen" }
$lo = -1; $hi = $n - 1     # invariant: lo neni trvaly (nebo -1), hi je trvaly
while ($hi - $lo -gt 1) {
  $mid = [int][math]::Floor(($lo + $hi) / 2)
  if (Test-Persistent (Get-Cached $mid)) { $hi = $mid } else { $lo = $mid }
}
$A = [int]$hi   # pozor: $hi/$lo kolidují s typovanými parametry -Hi/-Lo (double); klíče hashtable musí být int
Write-Host ("Prah A = {0} MHz" -f $points[$A].Mhz)

# --- prah B: body pod A, 2x delsi mereni ---
$fine = @{}
function Get-Fine([int]$i) { if (-not $fine.ContainsKey($i)) { $fine[$i] = Invoke-Measure $i (2 * $Seconds) }; $fine[$i] }
$lowest = $A
foreach ($k in 1..3) { $i = $A - $k; if ($i -ge 0) { [void](Get-Fine $i); $lowest = $i } }
$extra = 0
while ($lowest -gt 0 -and $fine[$lowest].SumE -gt 0 -and $extra -lt 4) { $lowest--; [void](Get-Fine $lowest); $extra++ }
$measured = @($fine.Keys | Sort-Object)
$B = $A; $noErrBelow = $null; $uncertain = $false
if ($measured.Count) {
  $first = $measured[0]
  if ($fine[$first].SumE -gt 0) { $uncertain = $true; $B = $first }
  else {
    $B = ($measured | Where-Object { $fine[$_].SumE -gt 0 } | Select-Object -First 1)
    if ($null -eq $B) { $B = $A }
  }
  $below = @($measured | Where-Object { $_ -lt $B -and $fine[$_].SumE -eq 0 })
  if ($below.Count) { $noErrBelow = $below[-1] }
}
$sec = [math]::Round($sw.Elapsed.TotalSeconds)
$bTxt = $points[$B].Mhz.ToString("0.0", $inv)
$nbTxt = if ($null -ne $noErrBelow) { $points[$noErrBelow].Mhz.ToString("0.0", $inv) } else { "" }
Add-Content -Encoding ascii $threshCsv ("{0},{1},{2},{3},{4},{5},{6}" -f (Get-Date -Format "yyyy-MM-ddTHH:mm:ss"), $Seed, $points[$A].Mhz.ToString("0.0", $inv), $bTxt, $nbTxt, $flashes, $sec)
Write-Host "---- seed $Seed ----"
Write-Host ("prah A (trvale chyby)        : {0} MHz" -f $points[$A].Mhz)
Write-Host ("prah B (prvni chyba)         : {0} MHz{1}" -f $bTxt, $(if ($uncertain) { "  (NEJISTE: i nejnizsi zmereny bod ma chyby, dolu to nejde (limit 4 kroku))" } else { "" }))
Write-Host ("nejvyssi bez chyby pod B     : {0} MHz" -f $(if ($nbTxt) { $nbTxt } else { "-" }))
Write-Host ("nahrani: $flashes, trvani: $sec s")
