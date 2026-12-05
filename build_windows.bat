@echo off
setlocal
echo === Building Auto Charting for Cosmetic Data (Windows Installer) ===
if not exist .venv (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r build_requirements.txt
python build_windows_installer.py
echo Done! Check the dist\ folder for Windows Setup .exe and Portable .zip.
pause
