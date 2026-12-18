@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist venv\Scripts\python.exe goto ok
echo Сначала запустите start.bat
pause
exit /b 1
:ok
venv\Scripts\python.exe db\init_db.py --reset
pause
