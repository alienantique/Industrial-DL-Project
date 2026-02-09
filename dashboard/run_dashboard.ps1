# Quick launcher for YOLO Detection Dashboard (PowerShell version)
# Run this script from PowerShell

Write-Host ""
Write-Host "============================================================================"
Write-Host "YOLO LIVE DETECTION DASHBOARD LAUNCHER (PowerShell)"
Write-Host "============================================================================"
Write-Host ""

# Get project root directory
$projectRoot = Split-Path -Parent $PSScriptRoot

# Check if virtual environment exists
$venvPath = Join-Path $projectRoot "venv5070"
$activateScript = Join-Path $venvPath "Scripts" "Activate.ps1"

if (-not (Test-Path $activateScript)) {
    Write-Host "ERROR: Virtual environment not found!"
    Write-Host "Expected path: $activateScript"
    Write-Host ""
    Write-Host "Please create virtual environment first:"
    Write-Host "  python -m venv venv5070"
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
& $activateScript

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to activate virtual environment"
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "============================================================================"
Write-Host "Select Dashboard Option:"
Write-Host "============================================================================"
Write-Host ""
Write-Host "[1] Desktop Dashboard (Tkinter) - Fast, standalone, no web needed"
Write-Host "[2] Web Dashboard (Flask) - Modern UI, browser-based, mobile access"
Write-Host "[3] Exit"
Write-Host ""

$choice = Read-Host "Enter your choice (1, 2, or 3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Starting Desktop Dashboard..."
        Write-Host "============================================================================"
        Write-Host ""
        $dashboardPath = Join-Path $projectRoot "dashboard" "live_camera_dashboard.py"
        & python $dashboardPath
        break
    }
    "2" {
        Write-Host ""
        Write-Host "Starting Web Dashboard..."
        Write-Host "============================================================================"
        Write-Host ""
        Write-Host "Opening http://localhost:5000 in your browser..."
        Write-Host ""
        Start-Process "http://localhost:5000"
        Start-Sleep -Seconds 2
        $dashboardPath = Join-Path $projectRoot "dashboard" "web_dashboard.py"
        & python $dashboardPath
        break
    }
    "3" {
        Write-Host "Exiting..."
        exit 0
    }
    default {
        Write-Host "Invalid choice. Please run the script again."
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Host "Dashboard closed."
Read-Host "Press Enter to exit"
