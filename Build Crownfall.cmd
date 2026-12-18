@echo off
setlocal
rem Let Windows PowerShell load its own modules when launched from PowerShell 7.
set "PSModulePath="
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0build.ps1" %*
if errorlevel 1 (
    pause
    exit /b 1
)
