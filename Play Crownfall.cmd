@echo off
setlocal
set "engine=D:\programs\Godot\Godot_v4.8-stable_win64"
if not exist "%engine%.exe" (
    echo Godot was not found at "%engine%.exe".
    echo Open project.godot in Godot 4.8 to play.
    pause
    exit /b 1
)
set "needs_import="
if not exist "%~dp0.godot\imported\field.png-*.ctex" set "needs_import=1"
for %%S in ("%~dp0assets\*.ogg") do if not exist "%~dp0.godot\imported\%%~nxS-*.oggvorbisstr" set "needs_import=1"
if defined needs_import (
    "%engine%_console.exe" --headless --path "%~dp0." --import
    if errorlevel 1 (
        echo The asset import failed.
        pause
        exit /b 1
    )
)
start "" "%engine%.exe" --path "%~dp0."

