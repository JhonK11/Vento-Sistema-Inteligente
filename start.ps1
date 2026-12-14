# start.ps1
# Script robusto para iniciar backend y frontend simultáneamente

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $rootDir) { $rootDir = Get-Location }

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "      INICIANDO SISTEMA ERP VENTO         " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# 1. Iniciar Backend en modo servidor (escucha en toda la red)
Write-Host "`n[1/2] Iniciando Vento Backend (FastAPI - 0.0.0.0:8000)..." -ForegroundColor Cyan
Start-Process powershell -WorkingDirectory "$rootDir\vento-backend" -ArgumentList "-NoExit", "-Command", "& '.\venv\Scripts\python.exe' -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

# 2. Iniciar Frontend en modo red
Write-Host "[2/2] Iniciando Vento Frontend (React/Vite - 0.0.0.0:5173)..." -ForegroundColor Green
Start-Process powershell -WorkingDirectory "$rootDir\vento-frontend" -ArgumentList "-NoExit", "-Command", "npm run dev -- --host 0.0.0.0 --port 5173"

$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } |
    Select-Object -ExpandProperty IPAddress

Write-Host "`nAmbos servidores se estan iniciando en modo Servidor Local:" -ForegroundColor Yellow
Write-Host "  -> En esta PC:      http://localhost:5173" -ForegroundColor White
Write-Host "  -> Backend / Docs:  http://127.0.0.1:8000/docs" -ForegroundColor White
foreach ($ip in $ips) {
    Write-Host "  -> Otras PCs / Cel: http://$($ip):5173" -ForegroundColor Cyan
}
