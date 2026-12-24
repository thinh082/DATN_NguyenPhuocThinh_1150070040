# Cho moi may Android dang cam (MuMu + dien thoai that) goi Backend va Metro cua may tinh qua localhost.
# Chay lai moi khi cam lai cap, khoi dong lai MuMu hoac app bao "Unable to load script".
$devices = adb devices | Select-String '\tdevice$' | ForEach-Object { ($_ -split "`t")[0] } | Sort-Object -Unique
if (-not $devices) { Write-Warning 'Khong thay may Android nao. Mo MuMu / cam dien thoai (bat USB debugging) roi chay lai.'; return }
foreach ($d in $devices) {
    adb -s $d reverse tcp:5056 tcp:5056 | Out-Null
    adb -s $d reverse tcp:8081 tcp:8081 | Out-Null
    Write-Host "OK $d -> localhost:5056 (Backend), localhost:8081 (Metro)"
}
