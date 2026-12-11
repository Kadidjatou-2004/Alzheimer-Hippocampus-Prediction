@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Lancez INSTALLER_WINDOWS.bat d'abord.
 pause
 exit /b 1
)
set "OUT=results\demo_rapide_%RANDOM%_%RANDOM%"
.venv\Scripts\python.exe scripts\03_entrainer.py --epochs 10 --folds 0 --out "%OUT%"
if errorlevel 1 (
 echo Echec - lire les messages.
 pause
 exit /b 1
)
start "" "%CD%\%OUT%\DEMO.html"
pause
