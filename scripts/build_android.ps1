# Build ban development va cai len 1 may Android (chi can khi doi thu vien native / app.json / may moi).
# Vi du: powershell -ExecutionPolicy Bypass -File D:\SB\scripts\build_android.ps1 -Device emulator-5554
param([Parameter(Mandatory = $true)][string]$Device)
$Root = Split-Path $PSScriptRoot -Parent
& "$PSScriptRoot\ket_noi_thiet_bi.ps1"
Set-Location "$Root\Client"
npx expo run:android --device $Device --no-bundler
