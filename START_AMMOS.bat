@echo off
setlocal EnableExtensions
title AI Money Machine OS (AMMOS) - Master Production Launcher

echo.
echo =================================================================
echo        AI MONEY MACHINE OS (AMMOS) - MASTER LAUNCHER
echo =================================================================
echo.

:: 1. Verify Project Root Automatically
set "PYTHONUNBUFFERED=1"
set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"
cd /d "%SCRIPT_DIR%"

if not exist "%SCRIPT_DIR%\START_AMMOS.bat" (
    echo [ERROR] Working directory verification failed. Expected directory: %SCRIPT_DIR%
    pause
    exit /b 1
)
echo [1/6] Root Directory Verified : %SCRIPT_DIR%

:: 2. Verify Python Virtual Environment Executable (Strict: Never Global Python)
set "VENV_PYTHON=%SCRIPT_DIR%\.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo [ERROR] Virtual environment Python not found at:
    echo         %VENV_PYTHON%
    echo Please ensure .venv is created and contains Scripts\python.exe.
    pause
    exit /b 1
)
echo [2/6] Python Virtualenv Verified: %VENV_PYTHON%

:: 3. Verify Backend and Frontend Component Paths
set "BACKEND_DIR=%SCRIPT_DIR%\backend"
set "FRONTEND_DIR=%SCRIPT_DIR%\frontend"
set "SUPERVISOR_SCRIPT=%SCRIPT_DIR%\scripts\bootstrap_supervisor.py"
set "AUTOSTART_SCRIPT=%SCRIPT_DIR%\scripts\autostart_installer.py"

if not exist "%BACKEND_DIR%" (
    echo [ERROR] Backend directory not found at: %BACKEND_DIR%
    pause
    exit /b 1
)
echo [3/6] Backend Component Verified : %BACKEND_DIR%

if not exist "%FRONTEND_DIR%" (
    echo [ERROR] Frontend directory not found at: %FRONTEND_DIR%
    pause
    exit /b 1
)
echo [4/6] Frontend Component Verified: %FRONTEND_DIR%

if not exist "%SUPERVISOR_SCRIPT%" (
    echo [ERROR] Supervisor script not found at: %SUPERVISOR_SCRIPT%
    pause
    exit /b 1
)

:: 4. Check Windows Auto-Start preferences
if exist "%AUTOSTART_SCRIPT%" (
    echo [5/6] Checking Windows Auto-Start preferences...
    "%VENV_PYTHON%" "%AUTOSTART_SCRIPT%" --prompt
)

:: 5. Launch Master Bootstrap Supervisor
echo.
echo [6/6] Launching AMMOS Bootstrap Supervisor...
echo =================================================================
echo.

"%VENV_PYTHON%" "%SUPERVISOR_SCRIPT%" %*

set "EXIT_CODE=%errorlevel%"
if %EXIT_CODE% neq 0 (
    echo.
    echo =================================================================
    echo [ERROR] AMMOS STARTUP ENCOUNTERED AN ERROR (Exit Code: %EXIT_CODE%)
    echo =================================================================
    echo.
    pause
    exit /b %EXIT_CODE%
)
