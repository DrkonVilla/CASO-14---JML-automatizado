# Script de inicio para JML Security Automation Platform
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "  Iniciando JML Security Automation Platform" -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Cyan

$backendDir = Join-Path $PSScriptRoot "backend"
$frontendDir = Join-Path $PSScriptRoot "frontend"

Write-Host "[1/2] Iniciando Backend FastAPI (http://127.0.0.1:8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$backendDir'; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

Write-Host "[2/2] Iniciando Frontend React Vite (http://localhost:5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$frontendDir'; npm run dev"

Start-Sleep -Seconds 4
Write-Host "Abriendo http://localhost:5173 en su navegador predeterminado..." -ForegroundColor Green
Start-Process "http://localhost:5173"
