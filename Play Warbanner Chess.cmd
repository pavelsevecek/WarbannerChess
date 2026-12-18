@echo off
setlocal
set "engine=%GODOT%"
for %%G in (godot.exe godot4.exe) do if not defined engine set "engine=%%~$PATH:G"
if not exist "%engine%" (
    echo Godot 4.8 not found. Set GODOT to the executable path or put godot.exe or godot4.exe on PATH.
    echo Open project.godot in Godot 4.8 to play.
    pause
    exit /b 1
)
set "needs_import="
if not exist "%~dp0.godot\imported\field.png-*.ctex" set "needs_import=1"
if not exist "%~dp0.godot\imported\warbanner_chess.svg-*.ctex" set "needs_import=1"
for %%S in ("%~dp0assets\*.glb") do if not exist "%~dp0.godot\imported\%%~nxS-*.scn" set "needs_import=1"
for %%S in ("%~dp0assets\*.ogg") do if not exist "%~dp0.godot\imported\%%~nxS-*.oggvorbisstr" set "needs_import=1"
if defined needs_import (
    "%engine%" --headless --path "%~dp0." --import
    if errorlevel 1 (
        echo The asset import failed.
        pause
        exit /b 1
    )
)
start "" "%engine%" --path "%~dp0."

