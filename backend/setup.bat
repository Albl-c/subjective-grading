@echo off
REM 调用 setup.ps1，确保依赖只装进 .venv
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 exit /b 1
pause
