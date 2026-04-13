@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   AI Workflow Platform - Quick Start
echo ========================================
echo.
echo Choose setup mode:
echo   [1] Docker (Recommended - requires Docker Desktop)
echo   [2] Local Development (requires PostgreSQL installed)
echo.
set /p choice="Enter 1 or 2: "

if "%choice%"=="1" (
    echo.
    echo Starting Docker setup...
    powershell -ExecutionPolicy Bypass -File "%~dp0start.ps1" -Mode docker
) else if "%choice%"=="2" (
    echo.
    echo Starting Local Development setup...
    set /p dbpass="Enter PostgreSQL password (default: postgres): "
    if "!dbpass!"=="" set dbpass=postgres
    powershell -ExecutionPolicy Bypass -File "%~dp0start.ps1" -Mode local -DbPassword !dbpass!
) else (
    echo Invalid choice. Please run again and select 1 or 2.
    pause
    exit /b 1
)

pause
