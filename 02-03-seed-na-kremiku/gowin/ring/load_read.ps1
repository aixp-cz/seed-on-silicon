# Pouziti: .\load_read.ps1 -Fs out\x.fs -Sec 10 [-Port COM16] [-Tag nazev] [-NoLoad]
# Nahraje .fs do SRAM (openFPGALoader -b tangprimer20k -m, bez -f = zadna flash), cte UART 115200, uklada do raw\.
param([string]$Fs, [int]$Sec = 8, [string]$Port = "COM16", [string]$Tag = "", [switch]$NoLoad)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ofl = "D:\servers\weby\aixp\_arena\claude\tools\oss-cad-suite\bin\openFPGALoader.exe"
$env:PATH = "D:\servers\weby\aixp\_arena\claude\tools\oss-cad-suite\bin;D:\servers\weby\aixp\_arena\claude\tools\oss-cad-suite\lib;" + $env:PATH
if ($Tag -eq "") { $Tag = [IO.Path]::GetFileNameWithoutExtension($Fs) }
$sp = New-Object System.IO.Ports.SerialPort $Port, 115200, ([IO.Ports.Parity]::None), 8, ([IO.Ports.StopBits]::One)
$sp.ReadTimeout = 200
$sp.Open(); $sp.DiscardInBuffer()
if (-not $NoLoad) {
  $t0 = Get-Date
  & $ofl -b tangprimer20k -m $Fs 2>&1 | ForEach-Object { "$_" } | Select-String -Pattern "error|Error|done|DONE|Load SRAM" | ForEach-Object { Write-Host "[ofl] $_" }
  Write-Host ("[load] exit={0} t={1:N1}s" -f $LASTEXITCODE, ((Get-Date) - $t0).TotalSeconds)
  # zbytky z predchozi konfigurace mohou dorazit se zpozdenim FTDI; pockat a zahodit
  Start-Sleep -Milliseconds 400; try { $null = $sp.ReadExisting() } catch {}; $sp.DiscardInBuffer()
}
$end = (Get-Date).AddSeconds($Sec); $buf = ""
while ((Get-Date) -lt $end) { try { $buf += $sp.ReadExisting() } catch {}; Start-Sleep -Milliseconds 50 }
$sp.Close()
$ts = Get-Date -Format "yyyyMMdd-HHmmss"
New-Item -ItemType Directory -Force (Join-Path $here "raw") | Out-Null
$out = Join-Path $here "raw\$Tag-$ts.txt"
$buf | Set-Content -Encoding ascii $out
$buf -split "`r?`n" | Where-Object { $_ -ne "" } | ForEach-Object { Write-Host $_ }
Write-Host "[saved] $out"

