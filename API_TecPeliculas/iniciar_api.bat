@echo off
REM Inicia la API TEC_PELICULAS en http://127.0.0.1:8000
setlocal
cd /d "%~dp0app"

if exist "..\.venv\Scripts\python.exe" (
    set "PY=..\.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

"%PY%" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
