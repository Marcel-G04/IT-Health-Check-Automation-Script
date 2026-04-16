# IT Health Check & Automation Script - PowerShell Runner
# Run in PowerShell: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then: .\run_script.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " IT HEALTH CHECK & AUTOMATION SCRIPT" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[INFO] Checking Python..." -ForegroundColor Yellow
$python = python --version 2>&1
if ($?) {
    Write-Host "[OK] Python found: $python" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Python is not installed!" -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/" -ForegroundColor Yellow
    Read-Host "Press Enter to close"
    exit 1
}

# Check psutil
Write-Host "[INFO] Checking psutil package..." -ForegroundColor Yellow
pip show psutil 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[INFO] Installing psutil..." -ForegroundColor Yellow
    pip install psutil --quiet
}

# Run script
Write-Host ""
Write-Host "[INFO] Running script..." -ForegroundColor Green
Write-Host ""

$env:PYTHONIOENCODING = "utf-8"
python health_check.py

if ($?) {
    Write-Host ""
    Write-Host "[SUCCESS] Script completed successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[ERROR] Script completed with errors!" -ForegroundColor Red
    exit 1
}

Read-Host "Press Enter to close"
