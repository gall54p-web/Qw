@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Cek Kondisi PC - hentikan
cd /d "%~dp0"

set "PY="
python -c "print(1)" >nul 2>nul && set "PY=python"
if not defined PY py -c "print(1)" >nul 2>nul && set "PY=py"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY if exist "%ProgramFiles%\Python312\python.exe" set "PY=%ProgramFiles%\Python312\python.exe"
if not defined PY (
    echo [X] Python tidak ditemukan.
    pause
    exit /b 1
)
"%PY%" cek_pc.py --stop
timeout /t 5