@echo off
REM IT Health Check & Automation Script - Batch Runner
REM This file allows running the script by double-clicking in File Explorer

setlocal enabledelayedexpansion

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Download Python from https://www.python.org/
    pause
    exit /b 1
)

REM Install required packages
echo [INFO] Checking required packages...
pip show psutil >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing psutil...
    pip install psutil
)

REM Run script
echo.
echo ========================================
echo  IT HEALTH CHECK & AUTOMATION SCRIPT
echo ========================================
echo.

set PYTHONIOENCODING=utf-8
python health_check.py

if errorlevel 1 (
    echo.
    echo [ERROR] Script completed with errors!
    pause
    exit /b 1
) else (
    echo.
    echo [SUCCESS] Script completed successfully!
    echo.
    pause
    exit /b 0
)
