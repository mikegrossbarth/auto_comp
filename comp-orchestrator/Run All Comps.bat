@echo off
setlocal
cd /d "%~dp0"
set PYTHON_EXE=C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
"%PYTHON_EXE%" app.py
if errorlevel 1 pause
