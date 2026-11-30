@echo off
cd /d "%~dp0"
echo === Building Antenna Theory Studio (.exe) ===
powershell -ExecutionPolicy Bypass -File "%~dp0build_exe.ps1"
if errorlevel 1 (
    echo.
    echo Build failed! See error above.
    pause
    exit /b 1
)
echo.
echo Done! Executable is in dist\AntennaTheoryStudio.exe
pause
