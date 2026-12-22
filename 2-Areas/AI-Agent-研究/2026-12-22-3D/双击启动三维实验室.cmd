@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not exist "%PY%" (
 echo Python 3.13 not found
 pause
 exit /b 1
)
if "%~1"=="--verify-ui" (
 "%PY%" -X utf8 manual_lab.py --verify-ui
 exit /b
)
"%PY%" -X utf8 manual_lab.py
if errorlevel 1 pause
