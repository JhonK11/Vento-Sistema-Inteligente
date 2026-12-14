@echo off
chcp 65001 > nul
title Iniciando Vento ERP
color 0b

echo ====================================================
echo             INICIANDO SISTEMA ERP VENTO
echo ====================================================
echo.

echo [1/2] Iniciando Backend en modo Servidor (0.0.0.0:8000)...
start "Vento Backend (FastAPI)" /d "%~dp0vento-backend" cmd /k "venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo [2/2] Iniciando Frontend en modo Red (0.0.0.0:5173)...
start "Vento Frontend (Vite/React)" /d "%~dp0vento-frontend" cmd /k "npm run dev -- --host 0.0.0.0 --port 5173"

echo.
echo ====================================================
echo  Servidores iniciados en modo Red / Servidor:
echo    - En esta PC:       http://localhost:5173
echo    - API Docs:         http://127.0.0.1:8000/docs
echo    - Desde otras PCs:  http://^<IP-DE-ESTA-PC^>:5173
echo ====================================================
echo  IPs locales detectadas:
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do echo    - http://%%b:5173
)
echo ====================================================
echo.
echo Presiona cualquier tecla para cerrar esta ventana auxiliar...
pause > nul
