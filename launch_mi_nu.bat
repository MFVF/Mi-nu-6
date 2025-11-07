@echo off
REM Lanzador de mi Nu (Windows)
SETLOCAL
cd /d %~dp0
pip install -r requirements.txt
streamlit run app.py
ENDLOCAL
pause
