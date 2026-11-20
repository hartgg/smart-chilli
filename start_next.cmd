@echo off
cd /d "%~dp0"
echo Starting Smart Chilli: Next.js + FastAPI
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_next.ps1"
pause
