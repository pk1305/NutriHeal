@echo off
echo ============================================
echo  NutriHeal - Create MySQL Database
echo ============================================
echo.
echo This will create the nutriheal_db database and all tables.
echo Enter your MySQL root password when prompted.
echo.
"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < schema.sql
echo.
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] Database created! Verifying tables...
    "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p -e "USE nutriheal_db; SHOW TABLES;"
) else (
    echo [ERROR] Something went wrong. Check your password and try again.
)
pause
