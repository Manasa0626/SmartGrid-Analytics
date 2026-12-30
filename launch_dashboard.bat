@echo off
REM launch_dashboard.bat
REM Convenient launcher for Windows 11 that runs the Streamlit dashboard via WSL

echo ============================================================
echo   Launching SmartGrid Analytics Dashboard via WSL...
echo   Open your browser at: http://localhost:8501
echo ============================================================

wsl bash scripts/launch_dashboard.sh
pause
