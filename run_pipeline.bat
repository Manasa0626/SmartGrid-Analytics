@echo off
REM run_pipeline.bat
REM Convenient launcher for Windows 11 that runs the entire Hadoop pipeline via WSL

echo ============================================================
echo   Executing Complete SmartGrid Hadoop Pipeline via WSL...
echo ============================================================

wsl bash scripts/run_pipeline.sh
pause
