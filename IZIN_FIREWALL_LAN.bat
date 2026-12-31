@echo off
setlocal EnableExtensions
chcp 65001 >nul
title IZIN FIREWALL LAN - CekPC (pusat/anak)
cd /d "%~dp0"

echo ==============================================================
echo   IZIN FIREWALL LAN untuk CekPC   (dijalankan SEKALI saja)
echo ==============================================================
echo   Membuka di Windows Firewall:
echo     TCP 8900-8909 : pusat - server pembaruan + laporan anak
echo     UDP 8901      : siaran "aku pusat" di LAN
echo ==============================================================
echo.

net session >nul 2>nul
if errorlevel 1 (
    echo [X] Harus dijalankan sebagai administrator.
    echo     Klik kanan berkas ini, lalu pilih "Run as administrator".
    echo.
    pause
    exit /b 1
)

netsh advfirewall firewall delete rule name="CekPC Pusat TCP 8900" >nul 2>nul
netsh advfirewall firewall delete rule name="CekPC Siaran UDP 8901" >nul 2>nul
netsh advfirewall firewall add rule name="CekPC Pusat TCP 8900" dir=in action=allow protocol=TCP localport=8900-8909 profile=any >nul
netsh advfirewall firewall add rule name="CekPC Siaran UDP 8901" dir=in action=allow protocol=UDP localport=8901 profile=any >nul
if errorlevel 1 (
    echo [X] Gagal menambah aturan firewall. Coba lagi sebagai administrator.
    echo.
    pause
    exit /b 1
)

echo [ok] Aturan firewall terpasang. PC lain di LAN sekarang bisa
echo     menemukan pusat ini dan mengambil pembaruan darinya.
echo.
echo     Bila PC lain tetap tidak menemukan pusat: pastikan jaringan
echo     itu bertanda "Private" (bukan "Public") di Windows.
echo.
pause
