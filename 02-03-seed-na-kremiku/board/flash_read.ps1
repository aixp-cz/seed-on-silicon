# flash_read.ps1 -Bin <soubor.bin> [-Seconds 10] [-Port COM12] [-NoFlash]
# Nahraje .bin na disk E: (iCELink), pocka, zkontroluje E:\FAIL.TXT, cte COM12,
# zahodi hlasky programatoru a vrati radky navrhu (zacinaji "F="). Ulozi je do board\raw\.
param(
  [Parameter(Mandatory=$true)][string]$Bin,
  [double]$Seconds = 10,
  [string]$Port = "COM12",
  [int]$Wait = 12,
  [switch]$NoFlash
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$raw = Join-Path $here "raw"
New-Item -ItemType Directory -Force $raw | Out-Null
$binFull = (Resolve-Path $Bin).Path
$name = [IO.Path]::GetFileNameWithoutExtension($binFull)
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$out = Join-Path $raw "${name}_$stamp.txt"

if (-not $NoFlash) {
  if (Test-Path "E:\FAIL.TXT") { Write-Host "pozor: E:\FAIL.TXT existoval uz pred nahranim" }
  Copy-Item $binFull "E:\" -Force
  Start-Sleep -Seconds $Wait
  if (Test-Path "E:\FAIL.TXT") {
    $f = Get-Content "E:\FAIL.TXT" -Raw
    throw "Nahrani selhalo: E:\FAIL.TXT: $f"
  }
}

$sp = New-Object System.IO.Ports.SerialPort $Port, 115200, ([System.IO.Ports.Parity]::None), 8, ([System.IO.Ports.StopBits]::One)
$sp.ReadTimeout = 200
$sp.NewLine = "`n"
$sp.Open()
$lines = New-Object System.Collections.Generic.List[string]
$buf = ""
try {
  $sp.DiscardInBuffer()
  $t0 = Get-Date
  while (((Get-Date) - $t0).TotalSeconds -lt $Seconds) {
    $s = $sp.ReadExisting()
    if ($s) {
      $buf += $s
      while ($buf.Contains("`n")) {
        $i = $buf.IndexOf("`n")
        $ln = $buf.Substring(0, $i).Trim()
        $buf = $buf.Substring($i + 1)
        # jen radky navrhu; hlasky programatoru (@init, @prog...) zahodit
        if ($ln -match '^F=\d+ L=\d') {
          $line = "{0} {1}" -f (Get-Date -Format "HH:mm:ss.fff"), $ln
          $lines.Add($line); Write-Output $line
        }
      }
    } else { Start-Sleep -Milliseconds 50 }
  }
} finally { $sp.Close() }
"# bin=$binFull flashed=$(-not $NoFlash) read=${Seconds}s" | Out-File -Encoding ascii $out
$lines | Out-File -Encoding ascii -Append $out
Write-Output "ULOZENO: $out ($($lines.Count) radku)"
