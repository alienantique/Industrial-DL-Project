@echo off
REM Quick launcher for YOLO Detection Dashboard on Windows
REM This script automatically activates the virtual environment and runs the dashboard

setlocal enabledelayedexpansion

cls
echo.
echo ============================================================================
echo YOLO LIVE DETECTION DASHBOARD LAUNCHER (Windows)
echo ============================================================================
echo.

REM Get project root directory
for %%I in ("%~dp0..") do set "PROJECT_ROOT=%%~fI"

REM Check if virtual environment exists
if not exist "%PROJECT_ROOT%\venv5070\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Expected path: %PROJECT_ROOT%\venv5070\Scripts\activate.bat
    echo.
    echo Please create virtual environment first:
    echo   python -m venv venv5070
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call "%PROJECT_ROOT%\venv5070\Scripts\activate.bat"

if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo Select Dashboard Option:
echo ============================================================================
echo.
echo [1] Desktop Dashboard (Tkinter) - Fast, standalone, no web needed
echo [2] Web Dashboard (Flask) - Modern UI, browser-based, mobile access
echo [3] Exit
echo.

set /p choice="Enter your choice (1, 2, or 3): "

if "%choice%"=="1" (
    echo.
    echo Starting Desktop Dashboard...
    echo ============================================================================
    echo.
    python "%PROJECT_ROOT%\dashboard\live_camera_dashboard.py"
    goto end
) else if "%choice%"=="2" (
    echo.
    echo Starting Web Dashboard...
    echo ============================================================================
    echo.
    echo Opening http://localhost:5000 in your browser...
    echo.
    start http://localhost:5000
    timeout /t 2 /nobreak
    python "%PROJECT_ROOT%\dashboard\web_dashboard.py"
    goto end
) else if "%choice%"=="3" (
    echo Exiting...
    goto end
) else (
    echo Invalid choice. Please run the script again.
    pause
    goto end
)

:end
echo.
echo Dashboard closed.
pause
