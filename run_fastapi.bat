@echo off
TITLE LifeOps AI - FastAPI & Apple-Design Frontend
echo ========================================================
echo Starting LifeOps AI FastAPI Server...
echo Opening Web App at http://127.0.0.1:8000
echo ========================================================
start http://127.0.0.1:8000
".venv\Scripts\python.exe" -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload
pause
