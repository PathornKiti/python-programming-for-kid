@echo off
REM Ember Woods launcher for Windows -- double-click me in File Explorer!
REM
REM The first time, this builds the project's toolbox (.venv) and installs
REM pygame. After that it just starts the game. It never installs Python
REM itself -- a grown-up does that once from python.org.

setlocal
cd /d "%~dp0..\.."

if exist ".venv\Scripts\python.exe" goto check_pygame

set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY (
    echo [!] Python 3 was not found.
    echo Ask a grown-up to install Python 3.10+ from https://www.python.org/downloads/
    echo IMPORTANT: tick "Add python.exe to PATH" during install.
    pause
    exit /b 1
)

echo First time setup: building the toolbox ^(this takes a minute^)...
%PY% -m venv .venv || goto failed
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\pip install -r requirements.txt || goto failed

:check_pygame
.venv\Scripts\python -c "import pygame" >nul 2>nul
if errorlevel 1 (
    echo Installing pygame...
    .venv\Scripts\pip install "pygame>=2.5" || goto failed
)

echo Starting Ember Woods...
.venv\Scripts\python games\ember_woods\main.py
if errorlevel 1 pause
endlocal
exit /b 0

:failed
echo [!] Setup failed. Check your internet connection and try again.
pause
exit /b 1
