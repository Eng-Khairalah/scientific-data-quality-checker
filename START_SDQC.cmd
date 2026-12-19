@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "PYTHONHOME="
set "PYTHONPATH="
set "probe=import sys; sys.exit(0 if sys.version_info[:2] == (3,11) and sys.maxsize > 2**32 else 1)"

if exist ".venv" goto existing
if defined SDQC_PYTHON (
    set "candidate=%SDQC_PYTHON%"
    goto explicit
)
py -3.11 -I -S -c "%probe%" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -I -m venv .venv
    goto created
)
if defined CONDA_PREFIX (
    set "candidate=%CONDA_PREFIX%\python.exe"
    call :try_python
    if not errorlevel 1 goto create
)
for /f "delims=" %%P in ('where.exe "$PATH:python.exe" 2^>nul ^| findstr.exe /i /v /l "WindowsApps"') do (
    set "candidate=%%P"
    call :try_python
    if not errorlevel 1 goto create
)
if exist "%USERPROFILE%\.conda\environments.txt" (
    for /f "usebackq delims=" %%P in ("%USERPROFILE%\.conda\environments.txt") do (
        set "candidate=%%P\python.exe"
        call :try_python
        if not errorlevel 1 goto create
    )
)
goto missing

:try_python
if not exist "%candidate%" exit /b 1
"%candidate%" -I -S -c "%probe%" >nul 2>&1
exit /b %errorlevel%

:explicit
call :try_python
if errorlevel 1 goto missing
:create
"%candidate%" -I -m venv .venv
:created
if errorlevel 1 (
    echo Could not create .venv. Check write access, disk space and Python venv support.
    goto failed
)
:existing
if not exist ".venv\pyvenv.cfg" goto incompatible
if not exist ".venv\Scripts\python.exe" goto incompatible
".venv\Scripts\python.exe" -I -S -c "%probe%" >nul 2>&1
if errorlevel 1 goto incompatible
".venv\Scripts\python.exe" -B -X utf8 -m scripts.start_local --install %*
if errorlevel 1 goto failed
exit /b 0

:incompatible
echo Existing .venv is incomplete or incompatible. It was preserved.
echo Extract to a fresh folder or move the old environment after saving your work.
goto failed
:missing
echo No compatible 64-bit Python 3.11 found. Install it or set SDQC_PYTHON
echo to its full python.exe path without quotes. See README.md. Keep other versions.
:failed
echo SDQC did not start. See README.md for troubleshooting.
if "%~1"=="" pause
exit /b 1
