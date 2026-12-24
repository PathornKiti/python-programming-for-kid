@echo off
REM Windows: double-click me! Pick a game or the lessons.
setlocal
cd /d "%~dp0"
if not exist launch.py goto unzip

set "CHECK=import sys; sys.exit(sys.version_info<(3,10))"
set "PY="
py -3 -c "%CHECK%" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "%CHECK%" >nul 2>nul && set "PY=python"
if not defined PY goto private_python

%PY% launch.py %*
if errorlevel 1 goto failed
exit /b 0

:private_python
REM No Python: keep a private copy inside this folder. Nothing else on the computer changes.
set "UV_UNMANAGED_INSTALL=%~dp0.tools"
set "UV_PYTHON_INSTALL_DIR=%~dp0.tools\python"
set "UV_CACHE_DIR=%~dp0.tools\cache"
if exist ".tools\uv.exe" goto run_private
echo Python 3.10 or newer is not on this computer.
echo I can download a private copy into this folder (from astral.sh, needs internet).
echo Grown-up: press any key to download, or close this window to stop.
pause >nul
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if not exist ".tools\uv.exe" goto failed

:run_private
".tools\uv.exe" run --no-project --python 3.12 launch.py %*
if errorlevel 1 goto failed
exit /b 0

:unzip
echo [!] Unzip the whole project folder first (right-click, Extract All), then try again.
pause
exit /b 1

:failed
echo [!] Something went wrong. Read the message above.
pause
exit /b 1
