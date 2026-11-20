@echo off
cd /d "%~dp0"
set USE_MOCK_MODEL=0
echo Open http://127.0.0.1:8000
"%~dp0..\..\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
