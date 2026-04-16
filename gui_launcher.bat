@echo off
REM IT Health Check & Automation Script - GUI Launcher
REM Launch GUI without showing console window

setlocal enabledelayedexpansion

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not installed!
    echo Download from https://www.python.org/
    pause
    exit /b 1
)

REM Install psutil if needed
pip show psutil >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install psutil --quiet
)

REM Launch GUI (without console window)
set PYTHONIOENCODING=utf-8
start "" pythonw.exe gui_launcher.py
exit /b 0
