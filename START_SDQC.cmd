@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" goto ready
py -3.11 -m venv .venv
if not errorlevel 1 goto ready
echo Python 3.11 was not found by the Windows launcher.
echo See README.md to create .venv with your Python 3.11 interpreter path.
goto failed
:ready
".venv\Scripts\python.exe" -B -m scripts.start_local --install
if errorlevel 1 goto failed
exit /b 0
:failed
echo SDQC did not start. See README.md for setup and troubleshooting.
pause
exit /b 1
