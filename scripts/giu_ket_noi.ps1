# Chay nen: cu 5 giay kiem tra moi may Android dang cam, mat adb reverse (MuMu khoi dong lai, cam lai cap) thi tu noi lai.
# Chay: powershell -ExecutionPolicy Bypass -File D:\SB\scripts\giu_ket_noi.ps1   (Ctrl+C de dung)
param([int]$ChuKyGiay = 5, [string]$MuMu = '127.0.0.1:16384')
Write-Host "Dang giu ket noi Backend :5056 va Metro :8081 cho may Android (Ctrl+C de dung)..."
while ($true) {
    if (-not ((adb devices) -match 'emulator-|127\.0\.0\.1:')) { adb connect $MuMu | Out-Null }
    $devices = adb devices | Select-String '\tdevice$' | ForEach-Object { ($_ -split "`t")[0] } | Sort-Object -Unique
    foreach ($d in $devices) {
        $ds = (adb -s $d reverse --list) -join "`n"
        if ($ds -notmatch 'tcp:5056' -or $ds -notmatch 'tcp:8081') {
            adb -s $d reverse tcp:5056 tcp:5056 | Out-Null
            adb -s $d reverse tcp:8081 tcp:8081 | Out-Null
            Write-Host "$(Get-Date -Format HH:mm:ss) Noi lai $d -> localhost:5056, localhost:8081"
        }
    }
    Start-Sleep -Seconds $ChuKyGiay
}
