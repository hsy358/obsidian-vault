@echo off
cd /d D:\Obsidian\EngineLab-20261222\manual4 || exit /b 1
"%LOCALAPPDATA%\Programs\Python\Python313\python.exe" -X utf8 manual_lab.py %*
if errorlevel 1 pause
