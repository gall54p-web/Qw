@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Cek Kondisi PC - pantau dari iPhone
cd /d "%~dp0"

echo ==============================================================
echo    CEK KONDISI PC  --  pantau PC dari iPhone
echo ==============================================================
echo.

rem ---- [1/4] Cari Python yang benar-benar bisa jalan ----
set "PY="
python -c "print(1)" >nul 2>nul && set "PY=python"
if not defined PY py -c "print(1)" >nul 2>nul && set "PY=py"
if not defined PY (
    echo [i] Python belum terpasang. Menginstal otomatis lewat winget...
    winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)
if not defined PY if exist "%ProgramFiles%\Python312\python.exe" set "PY=%ProgramFiles%\Python312\python.exe"
if not defined PY (
    echo.
    echo [X] Python tidak ditemukan di PC ini.
    echo     Silakan instal dari https://www.python.org/downloads/
    echo     SAAT INSTAL, CENTANG pilihan "Add python.exe to PATH".
    start "" https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)
echo [1/4] Python ............ OK

rem ---- [2/4] Siapkan modul Python (butuh internet, hanya sekali) ----
"%PY%" -c "import psutil" >nul 2>nul || "%PY%" -m pip install --quiet --disable-pip-version-check psutil
"%PY%" -c "import qrcode, PIL" >nul 2>nul || "%PY%" -m pip install --quiet --disable-pip-version-check "qrcode[pil]"
"%PY%" -c "import psutil" >nul 2>nul || (
    echo [X] Gagal memasang modul psutil. Pastikan internet aktif lalu coba lagi.
    pause
    exit /b 1
)
echo [2/4] Modul Python ...... OK

rem ---- [3/4] Siapkan Cloudflare Tunnel (untuk akses internet) ----
set "PATH=%PATH%;%LOCALAPPDATA%\Microsoft\WinGet\Links"
where cloudflared >nul 2>nul || (
    echo [i] Menginstal Cloudflare Tunnel sekali saja...
    winget install -e --id Cloudflare.cloudflared --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
)
where cloudflared >nul 2>nul && (
    echo [3/4] Cloudflare ....... OK
) || (
    echo [3/4] Cloudflare ....... belum ada, nanti diunduh otomatis
)
echo.

rem ---- [4/4] Sensor suhu: LibreHardwareMonitor, gratis ----
echo [4/4] Sensor suhu ......
"%PY%" cek_pc.py --setup-suhu
echo.

rem ---- Jalankan di latar belakang, tanpa jendela ----
"%PY%" cek_pc.py --background --internet
if errorlevel 1 (
    echo.
    pause
    exit /b 1
)
echo.
echo ==============================================================
echo  Program TETAP BERJALAN di latar belakang.
echo  Jendela ini boleh ditutup, atau tertutup sendiri 60 detik lagi.
echo  Untuk menghentikan: klik dua kali STOP_CEK_PC.bat
echo  Alamat PC juga dikirim ke Telegram (bila config_telegram.txt
echo  sudah diisi) dan tersimpan di alamat_ip.txt
echo ==============================================================
timeout /t 60