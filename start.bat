@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Система учета медицинских работников
if exist venv\Scripts\python.exe goto run

echo Первый запуск: создаю виртуальное окружение и устанавливаю библиотеки...
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -m venv venv
goto check_venv
:use_python
python -m venv venv
:check_venv
if exist venv\Scripts\python.exe goto install
echo.
echo Python не найден. Установите Python 3.10 или новее с сайта https://www.python.org/downloads/
echo При установке отметьте галочку "Add python.exe to PATH", затем запустите этот файл снова.
pause
exit /b 1

:install
venv\Scripts\python.exe -m pip install --upgrade pip >nul
venv\Scripts\python.exe -m pip install -r requirements.txt
if not errorlevel 1 goto run
echo Не удалось установить библиотеки. Проверьте подключение к интернету и запустите файл снова.
rmdir /s /q venv
pause
exit /b 1

:run
venv\Scripts\python.exe run.py
pause
