@echo off
cd /d "%~dp0"
set USE_MOCK_MODEL=0
echo Mobile: connect to the same Wi-Fi, then open http://YOUR-PC-IP:8000
echo Find the Wi-Fi IPv4 address below:
ipconfig
echo Keep this window open. Press Ctrl+C to stop.
"%~dp0..\..\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
