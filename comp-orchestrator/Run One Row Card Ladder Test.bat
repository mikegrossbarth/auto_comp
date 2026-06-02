@echo off
setlocal
cd /d "%~dp0"
set PYTHON_EXE=C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
set TEST_WORKBOOK=C:\Users\User\Documents\Codex\2026-06-01\seller-determination\outputs\cardladder-one-row-test.xlsx
"%PYTHON_EXE%" app.py --workbook "%TEST_WORKBOOK%" --sheet 612026
if errorlevel 1 pause
