# Start all Reddit Intelligence services locally (no Docker).
# Usage: .\scripts\start-local.ps1

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

Write-Host "Starting Go vector DB on :8081..."
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "cd '$Root\vector-db'; go run ./cmd/server"
) -WindowStyle Minimized

Start-Sleep -Seconds 2

Write-Host "Starting FastAPI on http://localhost:8000 ..."
Write-Host "Press Ctrl+C to stop."
Push-Location "$Root\backend"
try {
    if (Test-Path ".\.venv\Scripts\Activate.ps1") {
        & .\.venv\Scripts\Activate.ps1
    }
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
} finally {
    Pop-Location
}
