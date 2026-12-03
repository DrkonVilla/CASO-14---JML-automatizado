@echo off
title JML Security Platform Launcher
echo ===================================================
echo  Iniciando JML Security Automation Platform
echo ===================================================
echo [1/2] Iniciando Backend FastAPI en http://127.0.0.1:8000 ...
start "JML Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [2/2] Iniciando Frontend React Vite en http://localhost:5173 ...
start "JML Frontend (React + Vite)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 4 /nobreak >nul
echo Abriendo aplicacion en el navegador: http://localhost:5173 ...
start http://localhost:5173
echo.
echo Plataforma en ejecucion correctamente.
echo Credenciales predeterminadas: admin / Admin12345!
echo.
pause
