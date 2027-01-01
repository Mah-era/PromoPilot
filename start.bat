@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -q -r requirements.txt || exit /b 1
.venv\Scripts\python.exe launch.py
