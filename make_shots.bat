@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
title Снимки экрана для записки
venv\Scripts\python.exe -m pip install selenium
venv\Scripts\python.exe make_shots_v3.py > shots_log.txt 2>&1
type shots_log.txt
echo.
echo Окно можно закрыть.
pause
