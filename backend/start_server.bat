@echo off
echo Starting NutriHeal Backend...
echo API Docs: http://localhost:8000/docs
echo Press Ctrl+C to stop
echo.
python -m uvicorn main:app --reload --port 8000
pause

