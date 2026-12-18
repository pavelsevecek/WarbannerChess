@echo off
setlocal
set "engine=D:\programs\Godot\Godot_v4.8-stable_win64"
if not exist "%engine%.exe" (
    echo Godot was not found at "%engine%.exe".
    echo Open project.godot in Godot 4.8 to play.
    pause
    exit /b 1
)
if not exist "%~dp0.godot\imported\field.png-*.ctex" (
    "%engine%_console.exe" --headless --path "%~dp0." --import
    if errorlevel 1 (
        echo The asset import failed.
        pause
        exit /b 1
    )
)
start "" "%engine%.exe" --path "%~dp0."

