@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if not exist .venv\ready (
 .venv\Scripts\python.exe -m pip install -r requirements.txt
 if errorlevel 1 goto error
 echo yes > .venv\ready
)
.venv\Scripts\python.exe -m streamlit run app.py
:error
pause
