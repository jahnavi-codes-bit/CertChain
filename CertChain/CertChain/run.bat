@echo off
title CertChain Server
cd /d "%~dp0"
echo ===============================================
echo   CertChain - Blockchain Certificate Project
echo ===============================================
echo.
where py >nul 2>nul
if %errorlevel%==0 (
    set PY=py
    goto found
)
where python >nul 2>nul
if %errorlevel%==0 (
    set PY=python
    goto found
)
echo [ERROR] Python is not installed or not in PATH.
echo.
echo 1. Download Python 3 from https://www.python.org/downloads/
echo 2. During install, TICK "Add Python to PATH"
echo 3. Close this window and double-click run.bat again.
echo.
pause
exit /b
:found
echo Using: %PY%
%PY% --version
echo.
echo Starting server... browser will open in a few seconds.
echo If it does not open, go to:  http://localhost:8000
echo Issuer password: admin123
echo Keep this window OPEN while using the project.
echo.
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8000"
%PY% app\server.py
echo.
echo [Server stopped or crashed. Read the message above.]
pause
