@echo off
setlocal
cd /d "%~dp0"
echo Starting SRIDHA CLASSES private website...
powershell.exe -NoLogo -NoProfile -NoExit -ExecutionPolicy Bypass -File "%~dp0start-private.ps1"
echo.
echo PowerShell has ended. Review any error shown above.
pause
