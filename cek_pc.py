#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEK KONDISI PC - pantau PC Anda dari iPhone / HP
=================================================
Menampilkan CPU, RAM, disk, suhu, jaringan, aplikasi paling berat,
dan grafik CPU/RAM 24 jam terakhir (bisa diperinci 60 menit) pada
halaman web yang bisa dibuka lewat Safari iPhone, dari Wi-Fi lokal
maupun dari mana saja lewat internet (tunnel Cloudflare).

CARA PAKAI
----------
  Mode internet (dari mana saja) : python cek_pc.py --internet
  Mode lokal    (Wi-Fi sama)     : python cek_pc.py
  Ganti port                     : python cek_pc.py --port 8080
  Dengan PIN (opsional)          : python cek_pc.py --internet --pin 123456
  Jalan di latar belakang        : python cek_pc.py --background --internet
  Hentikan yang di latar belakang: python cek_pc.py --stop
  Pasang sensor suhu (Windows)   : python cek_pc.py --setup-suhu
  Periksa pembaruan dari GitHub  : python cek_pc.py --update
  Periksa hubungan ke repo       : python cek_pc.py --cek-github
  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test

BARU DI VERSI 1.9  (perbaikan: gagal kirim ke Telegram karena sertifikat SSL)
--------------------------------------------------------------------------------
  - GAGAL KIRIM "CERTIFICATE_VERIFY_FAILED ... self-signed certificate in
    certificate chain". Sebagian jaringan (kantor, sekolah, hotspot,
    maupun antivirus yang memeriksa HTTPS) menyisipkan sertifikat
    buatan sendiri di tiap koneksi HTTPS, sehingga Python menolak
    mengirim apa pun dan bot Telegram diam padahal internetnya sehat.
    Sekarang pengiriman otomatis dicoba ulang tanpa pemeriksaan
    sertifikat (dicatat di log; koneksi tetap terenkripsi HTTPS, hanya
    keaslian sertifikatnya tidak bisa diperiksa pada jaringan itu) -
    berlaku juga untuk pendengaran chat_id baru, unduhan file sensor/
    cloudflared, dan pembaruan otomatis. Keadaan itu diingat selama
    program jalan, jadi hanya percobaan pertama yang dua kali.
  - PC KANTOR BISA TETAP TERPERIKSA PENUH: simpan sertifikat akar
    jaringan (dari IT kantor) sebagai file CA_SERTIFIKAT.pem di
    folder program - sertifikatnya ikut dipercaya dan pemeriksaan
    sertifikat jalan normal (lihat PANDUAN.txt).

BARU DI VERSI 1.8  (perbaikan: bot Telegram diam di satu PC, suhu mati di PC lain)
--------------------------------------------------------------------------------
  - BOT YANG DIAM KARENA config_telegram.txt. Ternyata config yang disimpan
    dengan Notepad bisa berawalan tanda BOM (disimpan sebagai "UTF-8 with
    BOM" / "Unicode") sehingga token & chat_id-nya tidak terbaca - bot
    diam total tanpa pesan apa pun. Sekarang semua format simpanan
    Notepad terbaca benar.
  - BOT LANGSUNG AKTIF TANPA RESTART. Dulu token/chat_id hanya dibaca
    sekali saat program menyala; bila config diisi SETELAH program
    jalan, bot tetap diam sampai di-restart. Sekarang perubahan
    config_telegram.txt terbaca otomatis (dicek tiap 15 detik).
  - PC YANG BUTUH PROXY. Bila PC ini internetnya lewat proxy, kirim ke
    api.telegram.org kini dicoba juga lewat pengaturan proxy Windows
    setelah koneksi langsung gagal (dulu: langsung menyerah).
  - PESAN TIDAK MENUNDA DASHBOARD. Semua pengiriman Telegram pindah ke
    thread sendiri; pesan yang gagal terus dicoba ulang tiap 30 detik
    sampai terkirim, tanpa pernah membuat statistik/dashboard tersendat.
  - STATUS TELEGRAM TERLIHAT. Baris "Telegram" di dashboard (kartu
    Jaringan) dan di alamat_ip.txt kini menuliskan keadaan sebenarnya:
    terkirim / belum diisi / gagal kirim + sebabnya (mis. token salah).
  - SUHU MATI KARENA PORT 8085 DIPAKAI PROGRAM LAIN. Web server sensor
    (LibreHardwareMonitor) kini otomatis memakai port bebas berikutnya
    bila 8085 sedang dipakai program lain - dulu suhu mati diam-diam.
  - SUHU MATI KARENA LHM LAMA TIDAK BISA DITUTUP. LibreHardwareMonitor
    yang berjalan sebagai administrator tidak bisa dihentikan program
    ini; kini tetap dijalankan ulang dengan pengaturan benar + kotak
    Suhu menjelaskan cara menutupnya sendiri bila perlu.
  - PENCOBAAN SUHU TIDAK BERHENTI DI 3X. Bila jendela izin Windows
    terlewat, sensor dicoba nyalakan lagi setiap +-1 jam (dulu: menyerah
    sampai program dijalankan ulang). Bila .NET Framework terlalu lama,
    halaman unduhnya dibuka otomatis saat MULAI_CEK_PC.bat dijalankan.

BARU DI VERSI 1.7.1  (perbaikan untuk PC yang internetnya lama siap)
-------------------------------------------------------------------
  - ALAMAT IP KINI PASTI SAMPAI KE TELEGRAM. Bila internet PC baru
    menyala lama (mis. Wi-Fi butuh beberapa menit untuk terhubung),
    pesan alamat yang gagal terkirim saat program menyala kini
    dicoba lagi otomatis tiap 30 detik sampai benar-benar terkirim.
    (Dulu: bila IP lokal tidak berubah, pesan yang gagal itu tidak
    pernah dicoba lagi sehingga bot Telegram tidak pernah memberi
    alamat IP.)
  - SENSOR SUHU TIDAK LAGI MATI HANYA KARENA INTERNET LAMBAR.
    File sensor (LibreHardwareMonitor) yang gagal diunduh saat
    program menyala (internet belum siap) kini dicoba lagi otomatis
    tiap beberapa menit tanpa batas, tanpa jendela izin apa pun;
    begitu unduhan selesai, sensor dinyalakan sendiri. Kotak Suhu
    juga kini menjelaskan bila penyebabnya file belum terunduh.
  - PERIKSA .NET FRAMEWORK LEBIH ANDAL. Windows 10 yang baru
    menyala sering menjalankan PowerShell sangat lambat sehingga
    pemeriksaan .NET 4.7.2 (syarat sensor suhu) tidak sempat
    memberi jawaban dan penyebab suhu mati tidak ketahuan. Kini
    dibaca langsung dari registry Windows - instan dan pasti.
  - Bila internet belum siap, alamat IP lokal tetap ditampilkan
    (diambil dari kartu Wi-Fi/LAN), bukan "tidak terhubung".

BARU DI VERSI 1.7
-----------------
  - GRAFIK 24 JAM. Grafik CPU/RAM kini menampilkan 24 jam terakhir
    (satu titik = rata-rata per menit). Ada tombol kecil di kotak
    grafik untuk berganti tampilan 24 jam <-> 60 menit; pilihan
    terakhir diingat di HP Anda.
  - SUHU LEBIH TANGGUH DI WINDOWS 10. Penyebab suhu mati yang paling
    umum kini ditangani sendiri oleh program: .NET Framework 4.7.2
    (syarat LibreHardwareMonitor 0.9.6 yang belum ada di Windows 10
    lama) diperiksa lebih dulu lengkap dengan petunjuk memasangnya;
    LibreHardwareMonitor yang mati atau salah atur dinyalakan ulang
    otomatis; dan kotak Suhu kini menuliskan penyebab yang
    sebenarnya, bukan pesan umum saja.

BARU DI VERSI 1.6
-----------------
  - PORT TIDAK LAGI MEMBUAT PROGRAM GAGAL. Dulu, bila port 8000 masih
    dipakai (sisa proses lama / program lain), program langsung mati.
    Sekarang: sisa Cek PC lama dihentikan dulu; bila port cuma
    tertahan bekas koneksi lama (TIME_WAIT) tetap dipakai; bila
    benar-benar dipakai program lain, otomatis pindah ke port bebas
    berikutnya. Alamat terbaru selalu dikirim ke Telegram dan tertulis
    di alamat_ip.txt.
  - STOP dan deteksi "sudah berjalan" kini mengenali Cek PC dari
    folder mana pun di PC itu (dulu hanya folder yang sama).

BARU DI VERSI 1.5
-----------------
  - GRAFIK CPU/RAM DIPERBAIKI. Grafik 60 menit ternyata tidak pernah
    menggambar sama sekali sejak versi pertama: data CPU & RAM yang
    sudah dikumpulkan selalu terbuang karena penampung riwayatnya
    salah tulis ukuran (nol). Sekarang data tersimpan dan grafik
    menggambar garis CPU & RAM seperti mestinya.
  - Grafik kini memakai waktu PC sebagai patokan sumbu waktu, jadi
    tetap benar walaupun jam HP dan jam PC berbeda; dan bila terjadi
    kesalahan menggambar, pesannya tampil di kotak grafik (tidak
    gagal diam-diam lagi).
  - Sumber pembaruan pindah ke repo privat gall54p-web/Qw dengan repo
    cadangan publik gall54p-web/CPU. Repo privat butuh token sekali
    isi di config_github.txt (caranya di PANDUAN.txt); tanpa token,
    pembaruan tetap jalan lewat repo cadangan.
  - Perintah baru:  python cek_pc.py --cek-github  untuk memeriksa
    hubungan ke repo pembaruan dan kebenaran token.

BARU DI VERSI 1.4
-----------------
  - Pesan Telegram "program aktif" kini dikirim SEGERA saat program
    dinyalakan. Dulu ia menunggu tunnel Cloudflare siap dulu (bisa
    puluhan detik) sehingga pesan lama sampai; sekarang pesan pertama
    berisi alamat lokal langsung meluncur, lalu alamat internet
    dikirim menyusul begitu tunnel siap.
  - Browser di PC TIDAK lagi dibuka otomatis saat program dinyalakan
    atau dijalankan ulang setelah pembaruan (dashboard memang dipakai
    dari HP/iPhone).
  - cloudflared (tunnel Cloudflare) otomatis diganti versi terbaru
    bila salinan di folder program sudah lebih tua dari +-120 hari.

BARU DI VERSI 1.3
-----------------
  - Analisa 24 jam: program terus mencatat beban CPU dan RAM tiap
    aplikasi selama 24 jam terakhir. Hasilnya tampil di dashboard
    (bagian "Analisa 24 Jam"), tersimpan di laporan_24jam.txt, dan
    ringkasannya dikirim ke Telegram sekali sehari (jam 20:00).

BARU DI VERSI 1.2
-----------------
  - Alamat PC (IP lokal + alamat internet) otomatis dikirim ke bot
    Telegram setiap program dinyalakan dan setiap kali alamatnya
    berubah. Pengaturannya ada di file config_telegram.txt.
  - Pembaruan otomatis: program mengecek repo GitHub
    (gall54p-web/CPU) saat dinyalakan dan setiap 6 jam; bila ada
    versi baru, ia mengunduh, memasang sendiri, lalu menjalankan
    ulang dirinya.

Kebutuhan : Python 3.7+ dan modul psutil  (python -m pip install psutil)
            Modul qrcode opsional, untuk kode QR di terminal.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import re
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode

try:
    import psutil
except ImportError:
    print("Modul 'psutil' belum terpasang.")
    print("Jalankan perintah berikut, lalu coba lagi:")
    print("    python -m pip install psutil")
    sys.exit(1)

__version__ = "1.9"
IS_WINDOWS = platform.system() == "Windows"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TUNNEL_URL_RE = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")

SAMPLE_INTERVAL = 2.0      # detik - pembaruan statistik
HISTORY_INTERVAL = 5.0      # detik - satu titik grafik (tampilan 60 mnt)
HISTORY_SECONDS = 3600.0    # rentang tampilan rinci: 60 menit
# v1.7: tampilan utama grafik = 24 jam; tiap titik = rata-rata per menit
HISTORY24_INTERVAL = 60.0
HISTORY24_MINUTES = 24 * 60
DISK_INTERVAL = 5.0
TEMP_INTERVAL = 30.0
COOKIE_OK = "cekpc_ok"

ADDR_FILE = os.path.join(BASE_DIR, "alamat_ip.txt")
QR_FILE = os.path.join(BASE_DIR, "qr_cek_pc.png")
LOG_FILE = os.path.join(BASE_DIR, "cek_pc.log")

# Notifikasi Telegram: pengaturan di config_telegram.txt
TELEGRAM_FILE = os.path.join(BASE_DIR, "config_telegram.txt")
TELEGRAM_API = "https://api.telegram.org/bot%s/%s"

# v1.5: token akses repo privat (opsional), pengaturan di config_github.txt
GITHUB_FILE = os.path.join(BASE_DIR, "config_github.txt")

# Pembaruan otomatis dari GitHub (repo tempat versi terbaru disimpan).
# v1.5: repo utama Qw bersifat PRIVAT - butuh token di config_github.txt
# agar bisa dibaca; bila tidak terbaca, program memakai repo cadangan CPU.
REPO_OWNER = "gall54p-web"
REPO_NAME = "Qw"
REPO_CADANGAN = "CPU"
REPO_BRANCH = "main"
UPDATE_INTERVAL = 6 * 3600.0      # cek pembaruan tiap 6 jam
UPDATE_DELAY = 20.0               # jeda sebelum cek pertama setelah mulai

# v1.4: salinan cloudflared milik kita diganti versi terbaru bila lebih tua dari ini
CLOUDFLARED_MAKS_UMUR = 120 * 86400.0
ARGS_FILE = os.path.join(BASE_DIR, ".cekpc_argumen.json")

# Analisa pemakaian per aplikasi: jendela 24 jam (v1.3)
ANALISA_FILE = os.path.join(BASE_DIR, "analisa_proses.json")
LAPORAN_FILE = os.path.join(BASE_DIR, "laporan_24jam.txt")
ANALISA_JENDELA = 24 * 3600.0     # data lebih tua dari ini dibuang
ANALISA_SIMPAN = 300.0            # simpan ke file tiap 5 menit
LAPOR_JAM = 20                    # jam kirim laporan harian ke Telegram

# LibreHardwareMonitor: program gratis sumber data suhu di Windows.
LHM_DIR = os.path.join(BASE_DIR, "LibreHardwareMonitor")
LHM_EXE = os.path.join(LHM_DIR, "LibreHardwareMonitor.exe")
LHM_CONFIG = os.path.join(LHM_DIR, "LibreHardwareMonitor.config")
LHM_PORT = 8085
LHM_URL = ("https://github.com/LibreHardwareMonitor/LibreHardwareMonitor"
           "/releases/download/v0.9.6/LibreHardwareMonitor.zip")
LHM_SHA256 = "086d9f1b5a99e643edc2cfaaac16051685b551e4c5ac0b32a57c58c0e529c001"

# v1.7: LHM 0.9.6 butuh .NET Framework 4.7.2 (bawaan Windows 10 1803+ /
# Windows 11). Angka "Release" registry 461808 = 4.7.2; lebih kecil
# berarti LHM tidak akan bisa berjalan (penyebab suhu mati yang paling
# sering di Windows 10 yang belum pernah di-update).
DOTNET_MIN = 461808
# v1.8: halaman unduh .NET 4.7.2 (dibuka di browser saat .NET terlalu lama)
DOTNET_HALAMAN = "https://dotnet.microsoft.com/download/dotnet-framework/net472"

# v1.8: pesan peringatan .NET hanya sekali per sesi (tidak tiap percobaan)
_DOTNET_SUDAH = False

PORT = 8000
TUNNEL_URL = None
PIN = None
MONITOR = None
TUNNEL_PROC = None
LATAR = False        # True bila ini instance server yang berjalan di latar belakang

# Keadaan notifikasi Telegram (diisi saat program mulai)
# v1.8: err/ok_time/pakai_proxy untuk status di dashboard; kunci agar
# pengiriman tidak pernah menumpuk; kirim_ip/kirim_key pesan yang sedang
# menunggu terkirim (dikirim ulang oleh telegram_loop sampai sampai).
TG = {"token": "", "chat": "", "on": False, "siap": False,
      "last_key": None, "last_time": 0.0, "err_time": 0.0,
      "err": "", "ok_time": 0.0, "pakai_proxy": False, "dari_cli": False,
      "mulai_terkirim": False, "kirim_ip": None, "kirim_key": None,
      "kunci": threading.Lock()}

# v1.8: waktu modifikasi config_telegram.txt yang terakhir dibaca
TG_MTIME = None

# v1.5: token GitHub untuk membaca repo privat (diisi saat program mulai)
GH = {"token": ""}

# v1.7: sebab terakhir sensor suhu tidak terbaca - dipakai supaya pesan
# di kotak Suhu menjelaskan masalah yang sebenarnya, bukan tebak-tebakan
SUHU_SEBAB = ""


def log(msg):
    print(msg, flush=True)


# ==================================================================
#  SERTIFIKAT SSL JARINGAN YANG MENYISIPKAN SIJILNYA SENDIRI (v1.9)
# ==================================================================
# Sebagian jaringan (kantor, sekolah, hotspot, maupun antivirus yang
# memeriksa HTTPS) mengganti sertifikat situs dengan sertifikat buatan
# sendiri. Python lalu menolak koneksi dengan pesan
#   "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed:
#    self-signed certificate in certificate chain"
# sehingga pengiriman Telegram kandas padahal internetnya sehat.
# Ditangani berurutan:
#   1. kirim dengan pemeriksaan sertifikat normal (termasuk toko
#      sertifikat Windows); file CA_SERTIFIKAT.pem di folder program
#      (mis. sertifikat kantor dari IT) ikut dipercaya bila ada
#   2. bila yang menolak memang sertifikatnya: kirim ulang sekali tanpa
#      pemeriksaan sertifikat (dicatat di log; koneksi tetap terenkripsi
#      HTTPS, hanya keaslian sertifikatnya tak bisa diperiksa)
# Keadaan "jaringan ini memaksa sertifikat sendiri" diingat selama
# program jalan, jadi hanya percobaan pertama yang dua kali.
CA_FILE = os.path.join(BASE_DIR, "CA_SERTIFIKAT.pem")
_SSL_SANTAI = False          # True = jaringan ini menyisipkan sertifikat


def _ssl_context():
    """Context SSL yang dipakai semua koneksi https program ini.

    Dipasang ke ssl._create_default_https_context (titik yang dibaca
    urllib setiap kali membangun koneksi https) sehingga pengiriman
    Telegram, pendengaran bot, pembaruan otomatis, dan unduhan file
    semuanya memakai pengaturan yang sama.
    """
    if _SSL_SANTAI:
        return ssl._create_unverified_context()
    ctx = ssl.create_default_context()
    if os.path.isfile(CA_FILE):
        try:
            ctx.load_verify_locations(cafile=CA_FILE)
        except (OSError, ssl.SSLError):
            pass                  # isinya bukan sertifikat yang bisa dibaca
    return ctx


def _ssl_pakai_santai():
    """Catat: jaringan ini menyisipkan sertifikat sendiri (lihat atas)."""
    global _SSL_SANTAI
    if _SSL_SANTAI:
        return
    _SSL_SANTAI = True
    urllib.request._opener = None    # opener lama (masih memeriksa) dibuang
    log("[!] Sertifikat SSL jaringan ini tidak dikenal (biasanya kantor,")
    log("    sekolah, hotspot, atau antivirus menyisipkan sertifikatnya")
    log("    sendiri). Program melanjutkan tanpa pemeriksaan sertifikat")
    log("    supaya pengiriman tetap jalan; koneksi tetap terenkripsi")
    log("    (HTTPS). Bila ini PC kantor: minta sertifikat akarnya pada")
    log("    IT, simpan sebagai CA_SERTIFIKAT.pem di folder program, lalu")
    log("    jalankan ulang - pemeriksaan sertifikat jalan penuh lagi.")


def _ssl_gagal_sertifikat(pesan):
    """Apakah kegagalan ini karena sertifikat SSL tidak bisa diperiksa?"""
    return ("CERTIFICATE_VERIFY_FAILED" in pesan
            or "certificate verify failed" in pesan.lower())


def unduh_url(url, tujuan, reporthook=None):
    """Unduh file ke jalur tujuan (pengganti urlretrieve; v1.9).

    Bila sertifikat SSL jaringan ini tidak bisa diperiksa, unduhan
    diulang sekali tanpa pemeriksaan sertifikat supaya file tetap
    terunduh.
    """
    for ulang in (False, True):
        try:
            urllib.request.urlretrieve(url, tujuan, reporthook=reporthook)
            return
        except Exception as e:
            if ulang or not _ssl_gagal_sertifikat(str(e)):
                raise
            _ssl_pakai_santai()


ssl._create_default_https_context = _ssl_context


def local_ip():
    """Cari IP lokal PC (tanpa benar-benar mengirim paket).

    v1.7.1: cara utama (socket ke 8.8.8.8) butuh rute internet yang
    sudah siap. Di PC yang internetnya lama terhubungnya, IP lokal
    sebenarnya sudah ada sejak Wi-Fi/LAN tersambung - jadi bila cara
    utama gagal, ambil dari daftar kartu jaringan (Wi-Fi/LAN) supaya
    dashboard tetap bisa dibuka dari HP satu Wi-Fi.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and ip != "127.0.0.1":
            return ip
    except Exception:
        pass