<#
Deploy StudyAI publicly with a temporary localtunnel URL.
Requires backend running (start.ps1) and MySQL available.
The URL changes each time unless --subdomain is specified.
#>
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"

# Start the backend + built frontend if nothing is listening on 8000
$listening = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    $python = Join-Path $backend "venv\Scripts\python.exe"
    if (-not (Test-Path $python)) { $python = "python" }
    Push-Location $backend
    Start-Process -FilePath $python -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000" -WorkingDirectory $backend -WindowStyle Hidden
    Pop-Location
    Start-Sleep -Seconds 3
}

Write-Host "Starting public tunnel to http://127.0.0.1:8000 ..."
npx --yes localtunnel --port 8000
