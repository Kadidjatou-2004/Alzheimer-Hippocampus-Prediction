@echo off
setlocal
cd /d "%~dp0"
echo === Installation Alzheimer axe 1 - Python 3.13 ===
if not exist .venv\Scripts\python.exe (
    py -3.13 -m venv .venv
    if errorlevel 1 goto erreur
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import sys; assert sys.version_info[:2]==(3,13), 'Python 3.13 requis'"
if errorlevel 1 goto erreur
"%PY%" -m pip install --upgrade pip setuptools==82.0.1 wheel
if errorlevel 1 goto erreur
"%PY%" -m pip install -r requirements-ml.txt
if errorlevel 1 goto erreur
"%PY%" -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 goto erreur
"%PY%" -m pip install -e ./alzheimer_gnn --config-settings editable_mode=compat --no-build-isolation --no-deps
if errorlevel 1 goto erreur
"%PY%" scripts\05_verifier_installation.py
if errorlevel 1 goto erreur
"%PY%" -m pytest alzheimer_gnn/tests -q
if errorlevel 1 goto erreur
echo INSTALLATION ET TESTS OK
pause
exit /b 0
:erreur
echo ECHEC : lire le premier message d'erreur au-dessus. Voir docs\GUIDE_WINDOWS.md
pause
exit /b 1
