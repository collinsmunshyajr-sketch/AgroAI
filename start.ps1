$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$Python = "python"
if (Test-Path ".\venv\Scripts\python.exe") {
    $Python = ".\venv\Scripts\python.exe"
}

$HostAddress = "127.0.0.1"
$Port = 8000
while ($true) {
    $InUse = Get-NetTCPConnection -LocalAddress $HostAddress -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if (-not $InUse) {
        break
    }
    Write-Host "Port $Port is already in use. Trying $($Port + 1)..."
    $Port++
}

Write-Host "Starting AgroAI website..."
Write-Host "Website: http://$HostAddress`:$Port"
Write-Host "API docs: http://$HostAddress`:$Port/docs"
Write-Host ""
Write-Host "Press Ctrl+C to stop the server."

& $Python -m uvicorn main:app --reload --host $HostAddress --port $Port
