# Mo moi thanh phan trong 1 cua so rieng: Backend (5056), Web Admin (5173), Metro (8081), ngrok (VNPAY).
# Chay: powershell -ExecutionPolicy Bypass -File D:\SB\scripts\chay_demo.ps1   (them -KhongNgrok neu khong demo VNPAY)
param([switch]$KhongNgrok)
$Root = Split-Path $PSScriptRoot -Parent
$NgrokDomain = 'celtic-rebuff-trekker.ngrok-free.dev'

function Mo-CuaSo($tieuDe, $thuMuc, $lenh) {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "`$Host.UI.RawUI.WindowTitle='$tieuDe'; Set-Location '$thuMuc'; $lenh"
}

if (-not (Test-Path "$Root\Admin\node_modules")) { Push-Location "$Root\Admin"; npm ci --no-audit --no-fund; Pop-Location }
if (-not (Test-Path "$Root\Client\node_modules")) { Push-Location "$Root\Client"; npm ci --no-audit --no-fund; Pop-Location }

Mo-CuaSo 'SmartBus Backend :5056' $Root 'dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"'
Mo-CuaSo 'SmartBus Web Admin :5173' "$Root\Admin" 'npm run dev'
Mo-CuaSo 'SmartBus Metro :8081' "$Root\Client" 'npx expo start --dev-client --port 8081'
if (-not $KhongNgrok) { Mo-CuaSo 'ngrok VNPAY' $Root "ngrok http --url=$NgrokDomain 5056" }

& "$PSScriptRoot\ket_noi_thiet_bi.ps1"
Mo-CuaSo 'SmartBus giu ket noi Android' $Root "& '$PSScriptRoot\giu_ket_noi.ps1'"
Write-Host "Web Admin: http://localhost:5173   Swagger: http://localhost:5056/swagger   VNPAY: https://$NgrokDomain/swagger"
