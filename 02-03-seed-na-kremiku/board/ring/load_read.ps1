# Pouziti: .\load_read.ps1 -Bin out\s1.bin -Sec 40 -Tag nazev [-NoLoad]
# Kopie .bin na E: (iCELink, zapisuje flash), cekani, kontrola FAIL.TXT, cteni COM12 115200, ulozeni do raw\.
param([string]$Bin, [int]$Sec = 20, [string]$Port = "COM12", [string]$Tag = "", [int]$Wait = 12, [switch]$NoLoad)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($Tag -eq "") { $Tag = [IO.Path]::GetFileNameWithoutExtension($Bin) }
if (-not $NoLoad) {
  Copy-Item (Resolve-Path $Bin).Path "E:\" -Force
  Start-Sleep -Seconds $Wait
  if (Test-Path "E:\FAIL.TXT") { throw ("FAIL.TXT: " + (Get-Content "E:\FAIL.TXT" -Raw)) }
}
$sp = New-Object System.IO.Ports.SerialPort $Port, 115200, ([IO.Ports.Parity]::None), 8, ([IO.Ports.StopBits]::One)
$sp.ReadTimeout = 200; $sp.Open(); $sp.DiscardInBuffer()
$end = (Get-Date).AddSeconds($Sec); $buf = ""
while ((Get-Date) -lt $end) { try { $buf += $sp.ReadExisting() } catch {}; Start-Sleep -Milliseconds 50 }
$sp.Close()
$ts = Get-Date -Format "yyyyMMdd-HHmmss"
$out = Join-Path $here "raw\$Tag-$ts.txt"
$lines = $buf -split "`r?`n" | Where-Object { $_ -match '^R N=' }
$lines | Set-Content -Encoding ascii $out
$lines | Select-Object -Last 16 | ForEach-Object { Write-Host $_ }
Write-Host "[saved] $out ($($lines.Count) radku)"
