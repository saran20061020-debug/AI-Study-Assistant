<#
Start StudyAI locally (backend + built frontend) on http://127.0.0.1:8000
Requires MySQL with studyai_db available and backend/.env configured.
#>
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"

Push-Location $backend
try {
    $python = Join-Path $backend "venv\Scripts\python.exe"
    if (-not (Test-Path $python)) {
        $python = "python"
    }
    Write-Host "Starting StudyAI at http://127.0.0.1:8000"
    & $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
} finally {
    Pop-Location
}
