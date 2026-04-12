@echo off
echo Starting NutriHeal Frontend...
echo Open in browser: http://localhost:3000
echo Press Ctrl+C to stop
echo.
start http://localhost:3000
"C:\Users\Pooja\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m http.server 3000
pause
