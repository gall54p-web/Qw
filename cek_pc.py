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
    try:
        for alamat in psutil.net_if_addrs().values():
            for a in alamat:
                if (a.family == socket.AF_INET and a.address != "127.0.0.1"
                        and not a.address.startswith("169.254.")):
                    return a.address
    except Exception:
        pass
    return "127.0.0.1"


def write_address_file(ip):
    """Tulis alamat terbaru ke alamat_ip.txt di folder program."""
    baris = [
        "Diperbarui    : " + time.strftime("%Y-%m-%d %H:%M:%S"),
        "IP Lokal      : " + (ip if ip != "127.0.0.1" else "tidak terhubung ke jaringan"),
        "Satu Wi-Fi    : " + ("http://%s:%d" % (ip, PORT) if ip != "127.0.0.1" else "-"),
        "Dari internet : " + (TUNNEL_URL or "belum tersedia / tidak aktif"),
        "Telegram      : " + telegram_status(),   # v1.8: keadaan sebenarnya
    ]
    with open(ADDR_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")


def save_qr(url):
    try:
        import qrcode
        qrcode.make(url).save(QR_FILE)
    except Exception:
        pass    # modul qrcode opsional


def ps_run(cmd, timeout=4.0):
    """Jalankan PowerShell, kembalikan stdout atau None (khusus Windows)."""
    if not IS_WINDOWS:
        return None
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive",
             "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0 and r.stdout and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return None


def ps_json(cmd, timeout=4.0):
    """Jalankan PowerShell dengan keluaran JSON, kembalikan list/None."""
    out = ps_run(cmd + " | ConvertTo-Json -Compress", timeout)
    if not out:
        return None
    try:
        data = json.loads(out)
    except Exception:
        return None
    if isinstance(data, dict):
        data = [data]
    return data or None


# ==================================================================
#  TELEGRAM - kirim alamat PC ke bot Telegram Anda
# ==================================================================

TEMPLATE_TELEGRAM = """\
# CekPC - pengaturan notifikasi Telegram
# --------------------------------------
# token   : token bot Anda dari @BotFather
# chat_id : angka ID Anda (cara mencarinya ada di PANDUAN.txt)
# Isi keduanya lalu simpan file ini. Program mengirim alamat PC
# ke Telegram setiap dinyalakan dan setiap alamat berubah.
token=
chat_id=
"""


def _baca_config(path):
    """Baca file config "kunci=nilai" apa pun format simpanannya.

    v1.8: Notepad bisa menyimpan file sebagai "UTF-8 with BOM" atau
    "Unicode" (UTF-16). Dulu file begini dibaca sebagai sampah sehingga
    token & chat_id tidak ketemu - bot Telegram diam total tanpa pesan
    apa pun, tanpa jejak error. Sekarang BOM UTF-8/UTF-16/UTF-32
    dikenali dan isinya terbaca benar.
    """
    try:
        with open(path, "rb") as f:
            mentah = f.read()
    except OSError:
        return {}
    if mentah.startswith(b"\xef\xbb\xbf"):          # UTF-8 with BOM
        teks = mentah[3:].decode("utf-8", "replace")
    elif mentah.startswith(b"\xff\xfe\xff\xfe") or mentah.startswith(b"\xff\xfe\x00\x00"):
        teks = mentah[4:].decode("utf-16-le", "replace")   # UTF-32 LE (jarang)
    elif mentah.startswith(b"\xff\xfe"):            # UTF-16 LE ("Unicode")
        teks = mentah[2:].decode("utf-16-le", "replace")
    elif mentah.startswith(b"\xfe\xff"):            # UTF-16 BE
        teks = mentah[2:].decode("utf-16-be", "replace")
    elif mentah.startswith(b"\x00\x00\xfe\xff"):
        teks = mentah[4:].decode("utf-32-be", "replace")
    else:
        try:
            teks = mentah.decode("utf-8")
        except UnicodeDecodeError:
            teks = mentah.decode("latin-1", "replace")     # ANSI
    hasil = {}
    for line in teks.splitlines():
        line = line.strip().lstrip("\ufeff")
        if not line or line.startswith("#") or "=" not in line:
            continue
        kunci, _, nilai = line.partition("=")
        hasil[kunci.strip().lower()] = nilai.strip()
    return hasil


def baca_config_telegram():
    """Baca config_telegram.txt; buatkan contoh bila belum ada."""
    if not os.path.isfile(TELEGRAM_FILE):
        try:
            with open(TELEGRAM_FILE, "w", encoding="utf-8") as f:
                f.write(TEMPLATE_TELEGRAM)
        except OSError:
            pass
        return {}
    return _baca_config(TELEGRAM_FILE)


def gabung_telegram(args=None):
    """Pengaturan Telegram: argumen baris perintah menimpa config file."""
    cfg = baca_config_telegram()
    token = (getattr(args, "telegram_token", None) or "").strip() or cfg.get("token", "")
    chat = (getattr(args, "telegram_chat_id", None) or "").strip() or cfg.get("chat_id", "")
    return token, chat


TEMPLATE_GITHUB = """\
# CekPC - pengaturan pembaruan dari repo GitHub privat
# ----------------------------------------------------
# Repo utama program (gall54p-web/Qw) bersifat privat. Supaya
# pembaruan otomatis bisa membacanya, isi token di bawah ini.
#
# Cara membuat token (gratis, sekali saja):
#   1. Masuk GitHub -> klik foto profil -> Settings
#   2. Paling bawah: Developer settings -> Personal access tokens
#      -> Fine-grained tokens -> Generate new token
#   3. Repository access : Only select repositories -> gall54p-web/Qw
#      Permissions       : Contents -> Read-only
#   4. Salin token (berawalan ghp_) ke baris di bawah, lalu simpan.
#
# Token hanya dikirim ke github.com, tidak ke pihak lain, dan tidak
# pernah ikut terunggah ke repo. Bila dikosongkan, pembaruan otomatis
# memakai repo cadangan publik gall54p-web/CPU.
token=
"""


def baca_config_github():
    """Baca config_github.txt; buatkan contoh bila belum ada (v1.5)."""
    if not os.path.isfile(GITHUB_FILE):
        try:
            with open(GITHUB_FILE, "w", encoding="utf-8") as f:
                f.write(TEMPLATE_GITHUB)
        except OSError:
            pass
        return {}
    hasil = {}
    token = _baca_config(GITHUB_FILE).get("token", "")
    if token:
        hasil["token"] = token
    return hasil


def kirim_telegram(teks):
    """Kirim pesan ke chat Telegram yang terdaftar. True bila berhasil.

    v1.8: bila masih ada pengiriman yang sedang berjalan, percobaan ini
    langsung dilewati (False) - tidak pernah menumpuk dan tidak pernah
    membuat pemanggilnya menunggu lama.
    """
    if not TG["on"]:
        return False
    if not TG["kunci"].acquire(blocking=False):
        return False                # masih ada yang sedang dikirim
    try:
        return _kirim_telegram(teks)
    finally:
        TG["kunci"].release()


def _kirim_telegram(teks):
    """Pengiriman yang sebenarnya (dipanggil kirim_telegram, sudah terkunci).

    v1.9: jaringan yang menyisipkan sertifikat SSL sendiri (kantor,
    antivirus, hotspot) dulu membuat pengiriman kandas di pesan Python
    "CERTIFICATE_VERIFY_FAILED" - kini otomatis dicoba ulang tanpa
    pemeriksaan sertifikat supaya pesan tetap sampai.
    """
    data = urlencode({"chat_id": TG["chat"], "text": teks[:4000]}).encode("utf-8")
    err = ""
    for ulang in (False, True):     # ulang=True: tanpa pemeriksaan sertifikat
        langsung = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        sistem = urllib.request.build_opener()      # ikut proxy Windows bila ada
        daftar = ([sistem, langsung] if TG["pakai_proxy"] else [langsung, sistem])
        for buka in daftar:
            try:
                req = urllib.request.Request(TELEGRAM_API % (TG["token"], "sendMessage"),
                                             data=data)
                with buka.open(req, timeout=12) as r:
                    hasil = json.loads(r.read().decode("utf-8"))
                if hasil.get("ok"):
                    # v1.8: ingat jalur yang berhasil (proxy atau langsung)
                    TG["pakai_proxy"] = (buka is sistem)
                    TG["err"] = ""
                    TG["ok_time"] = time.time()
                    return True
                err = str(hasil.get("description") or "pesan ditolak Telegram")
            except Exception as e:
                err = str(e)
        if ulang or not _ssl_gagal_sertifikat(err):
            break                    # bukan soal sertifikat: ulang tak akan menolong
        _ssl_pakai_santai()          # jaringan paksa sertifikat sendiri: coba lagi
    TG["err"] = err[:160]
    if time.time() - TG["err_time"] > 300:   # catat error paling sering tiap 5 menit
        TG["err_time"] = time.time()
        log("[!] Gagal mengirim ke Telegram: %s" % err)
    return False


def pesan_alamat(ip):
    """Susun pesan alamat PC untuk Telegram."""
    baris = ["[CekPC] " + (platform.node() or "PC")]
    baris.append("IP lokal      : " + ip)
    if ip != "127.0.0.1":
        baris.append("Satu Wi-Fi    : http://%s:%d" % (ip, PORT))
    baris.append("Dari internet : " + (TUNNEL_URL or "belum tersedia"))
    return "\n".join(baris)


def pesan_mulai(st, ip):
    """Pesan pertama saat program dinyalakan.

    v1.4: dikirim SEBELUM tunnel siap supaya sampai cepat - alamat
    internet dikirim lagi lewat telegram_alamat begitu tunnel siap.
    """
    baris = ["[CekPC] v%s aktif" % __version__]
    if st.get("hostname"):
        baris.append("PC            : %s" % st["hostname"])
    if st.get("os"):
        baris.append("Sistem        : %s" % st["os"])
    baris.append("IP lokal      : " + ip)
    if ip != "127.0.0.1":
        baris.append("Satu Wi-Fi    : http://%s:%d" % (ip, PORT))
    if TUNNEL_URL:
        baris.append("Dari internet : " + TUNNEL_URL)
    else:
        baris.append("Dari internet : menyusul - dikirim lagi begitu siap")
    return "\n".join(baris)


def telegram_alamat(ip):
    """Catat alamat yang harus sampai ke Telegram (dikirim telegram_loop)."""
    TG["kirim_ip"], TG["kirim_key"] = ip, (ip, TUNNEL_URL)


def muat_ulang_telegram():
    """v1.8: baca ulang config_telegram.txt begitu isinya berubah.

    Dulu token/chat_id hanya dibaca sekali saat program menyala - bila
    diisi setelah program jalan, bot tetap diam sampai program di-
    restart. Sekarang perubahan langsung aktif tanpa restart.
    """
    global TG_MTIME
    if TG["dari_cli"]:
        return                      # token dari baris perintah menang selamanya
    try:
        m = os.stat(TELEGRAM_FILE).st_mtime
    except OSError:
        return
    if m == TG_MTIME:
        return
    TG_MTIME = m
    cfg = baca_config_telegram()
    token, chat = cfg.get("token", ""), cfg.get("chat_id", "")
    if not (token and chat):
        if TG["on"]:
            TG["on"] = False
            log("[i] Notifikasi Telegram dimatikan (config_telegram.txt dikosongkan).")
        return
    if TG["on"] and (token, chat) == (TG["token"], TG["chat"]):
        return                      # isinya tidak berubah
    if not TG["on"]:
        log("[ok] config_telegram.txt terbaca - notifikasi Telegram aktif (chat %s)." % chat)
    else:
        log("[ok] Pengaturan Telegram diperbarui (chat %s)." % chat)
    TG.update(token=token, chat=chat, on=True, siap=True, last_key=None,
              mulai_terkirim=False, last_time=0.0, err="", ok_time=0.0)


def telegram_kirim_pesanan():
    """Kirim pesan Telegram yang belum sampai (dipanggil tiap 15 detik).

    v1.7.1: pesan yang gagal (internet belum siap) dicoba lagi tiap 30
    detik sampai terkirim. v1.8: berjalan di thread sendiri sehingga
    tidak pernah menghalangi dashboard/statistik.
    """
    if not (TG["on"] and TG["siap"]):
        return
    ip = TG["kirim_ip"] or local_ip()
    kunci = TG["kirim_key"] or (ip, TUNNEL_URL)
    if not TG["mulai_terkirim"]:
        # pesan pertama "program aktif" (alamat lokal sudah termasuk)
        if time.time() - TG["last_time"] < 30:
            return
        if kirim_telegram(pesan_mulai((MONITOR and MONITOR.state) or {}, ip)):
            TG["mulai_terkirim"] = True
            TG["last_key"] = kunci      # alamat di pesan itu sudah cukup
        TG["last_time"] = time.time()
        return
    if kunci != TG["last_key"]:         # alamat berubah -> kabari lagi
        if time.time() - TG["last_time"] < 30:
            return
        if kirim_telegram(pesan_alamat(ip)):
            TG["last_key"] = kunci      # terkirim: tidak perlu dikirim lagi
        TG["last_time"] = time.time()


def telegram_loop():
    """Thread pengirim Telegram: muat ulang config + kirim sampai terkirim."""
    while True:
        try:
            muat_ulang_telegram()
            telegram_kirim_pesanan()
            if MONITOR is not None:
                MONITOR.laporan_harian()
        except Exception:
            pass
        time.sleep(15)


def telegram_status():
    """Ringkasan keadaan Telegram untuk dashboard & alamat_ip.txt (v1.8)."""
    if not TG["on"]:
        return "nonaktif - isi token & chat_id di config_telegram.txt"
    if TG["err"]:
        return "aktif - gagal kirim: " + TG["err"]
    if TG["ok_time"]:
        return "aktif - terkirim (chat %s)" % TG["chat"]
    return "aktif - pesan pertama sedang dicoba..."


def telegram_test():
    """Kirim pesan percobaan; untuk memeriksa token dan chat_id."""
    if not TG["on"]:
        log("[X] Token / chat_id Telegram belum terisi.")
        log("    Isi file berikut ini: " + TELEGRAM_FILE)
        log("    Cara lengkap ada di PANDUAN.txt, bagian TELEGRAM.")
        return 1
    log("[i] Mengirim pesan percobaan ke chat %s ..." % TG["chat"])
    if kirim_telegram("[CekPC] Percobaan kirim berhasil.\n"
                      "Program siap mengirim alamat PC ke sini."):
        log("[ok] Terkirim. Cek aplikasi Telegram Anda.")
        return 0
    log("[X] Gagal terkirim." + (" Sebab: %s." % TG["err"] if TG["err"] else ""))
    log("    Periksa token, chat_id, dan koneksi internet, lalu jalankan lagi:")
    log("    python cek_pc.py --telegram-test")
    return 1


def telegram_dengar(token):
    """Tunggu pesan masuk ke bot lalu tampilkan chat_id pengirimnya.

    v1.9: jaringan yang menyisipkan sertifikat SSL sendiri tidak lagi
    menghentikan pendengaran ini (dicoba lagi tanpa pemeriksaan
    sertifikat).
    """
    log("[i] Sekarang kirim pesan apa saja ke bot Anda dari Telegram,")
    log("    misal tulis: halo")
    log("    (tekan Ctrl+C untuk berhenti)")
    offset = 0
    while True:
        try:
            data = urlencode({"offset": offset, "timeout": 25}).encode("utf-8")
            req = urllib.request.Request(TELEGRAM_API % (token, "getUpdates"), data=data)
            # dibangun tiap putaran: context SSL ikut mode terbaru (v1.9)
            buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
            with buka(req, timeout=35) as r:
                hasil = json.loads(r.read().decode("utf-8"))
            for u in hasil.get("result") or []:
                offset = max(offset, u["update_id"] + 1)
                m = u.get("message") or u.get("channel_post") or {}
                chat = m.get("chat") or {}
                if chat.get("id"):
                    log("")
                    log("[ok] Pesan diterima dari %s" % (
                        chat.get("first_name") or chat.get("title")
                        or chat.get("username") or "-"))
                    log("    chat_id Anda : %s" % chat["id"])
                    log("    Tulis angka itu pada baris chat_id di config_telegram.txt")
                    return 0
        except KeyboardInterrupt:
            log("")
            log("[i] Dihentikan.")
            return 0
        except Exception as e:
            if _ssl_gagal_sertifikat(str(e)):
                _ssl_pakai_santai()      # coba lagi dengan context SSL terbaru
            else:
                log("[!] %s (mencoba lagi)" % e)
                time.sleep(5)


# ==================================================================
#  PEMBARUAN OTOMATIS DARI GITHUB
# ==================================================================

def url_file(nama):
    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik)."""
    alamat = [
        "https://raw.githubusercontent.com/%s/%s/%s/%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://raw.githubusercontent.com/%s/%s/%s/%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),
            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),
        ]
    return alamat


def ambil_teks(url, timeout=15.0):
    headers = {"User-Agent": "CekPC/" + __version__}
    # v1.5: token hanya untuk github.com - tidak dikirim ke layanan lain
    if GH["token"] and "githubusercontent.com" in url:
        headers["Authorization"] = "Bearer " + GH["token"]
    for ulang in (False, True):    # ulang=True: tanpa pemeriksaan sertifikat
        req = urllib.request.Request(url, headers=headers)
        try:
            buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
            with buka(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            if isinstance(e, urllib.error.HTTPError) or ulang \
                    or not _ssl_gagal_sertifikat(str(e)):
                raise               # 401/404/bukan soal sertifikat: memang gagal
            _ssl_pakai_santai()     # jaringan paksa sertifikat sendiri: ulang


# alamat terakhir yang berhasil dibaca (dipakai --cek-github sebagai info)
_sumber_terakhir = None
_hint_privat_sudah = False


def _hint_repo_privat():
    """Ingatkan sekali bahwa repo utama privat dan belum ada token (v1.5)."""
    global _hint_privat_sudah
    if _hint_privat_sudah:
        return
    _hint_privat_sudah = True
    log("[i] Repo utama github.com/%s/%s tidak terbaca (privat, token belum diisi)."
        % (REPO_OWNER, REPO_NAME))
    log("    Isi token di config_github.txt agar pembaruan diambil dari repo")
    log("    privat itu - langkahnya ada di PANDUAN.txt bagian REPO PRIVAT.")
    log("    Sementara ini pembaruan memakai repo cadangan github.com/%s/%s."
        % (REPO_OWNER, REPO_CADANGAN))


def ambil_dari_repo(nama, timeout=15.0):
    """Baca file dari repo utama; bila gagal, dari repo cadangan."""
    global _sumber_terakhir
    for url in url_file(nama):
        try:
            isi = ambil_teks(url, timeout)
        except urllib.error.HTTPError as e:
            if (e.code in (401, 403, 404) and not GH["token"]
                    and ("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in url):
                _hint_repo_privat()     # kemungkinan besar privat tanpa token
            continue
        except Exception:
            continue
        _sumber_terakhir = url
        return isi
    return None


def versi_tuple(v):
    """Ubah '1.10' menjadi (1,10) supaya pembandingan versi benar."""
    try:
        angka = re.findall(r"\d+", str(v))
        return tuple(int(x) for x in angka[:3])
    except Exception:
        return (0,)


def cek_versi_baru():
    """Baca version.txt di repo; kembalikan nomor versi baru (teks) atau None."""
    isi = ambil_dari_repo("version.txt")
    if not isi:
        return None
    v = isi.strip()
    return v if versi_tuple(v) > versi_tuple(__version__) else None


def terapkan_pembaruan(v_baru):
    """Unduh cek_pc.py terbaru dari repo lalu ganti file ini. True bila berhasil."""
    kode = ambil_dari_repo("cek_pc.py", timeout=60.0)
    if not kode:
        log("[X] Gagal mengunduh cek_pc.py dari GitHub.")
        return False
    if _sumber_terakhir:
        log("[i] Sumber unduhan: " + _sumber_terakhir)
    try:
        compile(kode, "cek_pc.py", "exec")       # pastikan file tidak rusak
    except SyntaxError as e:
        log("[X] File di repo tidak valid (%s). Pembaruan dibatalkan." % e)
        return False
    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):
        log("[X] File di repo bukan versi lebih baru. Pembaruan dibatalkan.")
        return False
    skrip = os.path.abspath(__file__)
    try:
        shutil.copy2(skrip, skrip + ".lama")      # cadangan versi lama
    except OSError:
        pass
    sementara = skrip + ".baru"
    try:
        with open(sementara, "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        os.replace(sementara, skrip)
    except OSError as e:
        log("[X] Gagal menulis file baru: %s" % e)
        return False
    log("[ok] cek_pc.py diperbarui: v%s -> v%s (cadangan: cek_pc.py.lama)"
        % (__version__, v_baru))
    return True


def mulai_ulang_otomatis():
    """Jalankan instance baru (file sudah diperbarui), lalu matikan yang ini."""
    global TUNNEL_PROC
    log("[i] Menjalankan ulang program dengan versi baru...")
    try:
        if TUNNEL_PROC:
            TUNNEL_PROC.kill()         # instance baru membuat tunnel sendiri
    except Exception:
        pass
    argumen = [a for a in sys.argv[1:] if a != "--menunggu-restart"]
    cmd = [sys.executable, os.path.abspath(__file__)] + argumen + ["--menunggu-restart"]
    opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
            else {"start_new_session": True})
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, **opsi)
    except OSError as e:
        log("[!] Gagal menjalankan ulang: %s" % e)
        log("    Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
        return
    os._exit(0)


def simpan_args(port_berlaku=None):
    """Ingat argumen awal agar instance latar belakang bisa dinyalakan ulang.

    v1.6: bila port dipindah otomatis karena sibuk, yang disimpan adalah
    port yang benar-benar dipakai - supaya nyalakan ulang tetap konsisten.
    """
    a = [x for x in sys.argv[1:] if x != "--menunggu-restart"]
    if port_berlaku is not None:
        for i, x in enumerate(a):
            if x == "--port" and i + 1 < len(a):
                a[i + 1] = str(port_berlaku)
            elif x.startswith("--port="):
                a[i] = "--port=" + str(port_berlaku)
        if "--port" not in a and not any(x.startswith("--port=") for x in a):
            a += ["--port", str(port_berlaku)]
    try:
        with open(ARGS_FILE, "w", encoding="utf-8") as f:
            json.dump(a, f)
    except OSError:
        pass


def baca_args_tersimpan():
    try:
        with open(ARGS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else None
    except (OSError, ValueError):
        return None


def nyalakan_latar_belakang(argumen):
    """Nyalakan instance server tanpa jendela dengan argumen yang diberikan."""
    cmd = [sys.executable, os.path.abspath(__file__)] + list(argumen) + ["--menunggu-restart"]
    opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
            else {"start_new_session": True})
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                         stdout=f, stderr=subprocess.STDOUT, **opsi)


_sudah_dipasang = None


def update_loop():
    """Cek pembaruan secara berkala; pasang dan jalankan ulang bila ada."""
    global _sudah_dipasang
    time.sleep(UPDATE_DELAY)
    while True:
        try:
            v = cek_versi_baru()
            if v and v != _sudah_dipasang:
                log("[i] Versi baru di GitHub: v%s. Memasang..." % v)
                kirim_telegram("[CekPC] Memasang pembaruan v%s dari GitHub..." % v)
                if terapkan_pembaruan(v):
                    _sudah_dipasang = v
                    if LATAR:
                        mulai_ulang_otomatis()
                        return
                    log("[i] Versi baru sudah terpasang. Jalankan ulang program")
                    log("    (atau MULAI_CEK_PC.bat) untuk memakainya.")
        except Exception as e:
            log("[!] Pemeriksaan pembaruan gagal: %s" % e)
        time.sleep(UPDATE_INTERVAL)


def cek_github():
    """python cek_pc.py --cek-github : periksa hubungan ke repo pembaruan (v1.5)."""
    log("[i] Memeriksa hubungan ke GitHub...")
    log("[i] Repo utama    : github.com/%s/%s (%s)"
        % (REPO_OWNER, REPO_NAME,
           "token terpasang" if GH["token"] else "TANPA token"))
    log("[i] Repo cadangan : github.com/%s/%s (publik)"
        % (REPO_OWNER, REPO_CADANGAN))
    isi = ambil_dari_repo("version.txt")
    if not isi:
        log("[X] Belum ada repo yang terbaca. Periksa koneksi internet PC.")
        log("    Bila repo utama privat, isi token di config_github.txt")
        log("    (langkahnya ada di PANDUAN.txt bagian REPO PRIVAT).")
        return 1
    v = isi.strip() or "?"
    utama = bool(_sumber_terakhir
                 and ("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in _sumber_terakhir)
    log("[ok] Terbaca dari repo %s: versi terbaru v%s (di PC ini v%s)."
        % ("utama" if utama else "cadangan", v, __version__))
    if not utama and not GH["token"]:
        log("[i] Repo utama tidak terbaca karena privat dan token belum diisi.")
        log("    Agar pembaruan diambil dari repo privat, isi token di")
        log("    config_github.txt lalu jalankan lagi perintah ini.")
    if versi_tuple(v) > versi_tuple(__version__):
        log("[i] Ada versi baru. Pasang sekarang:  python cek_pc.py --update")
    else:
        log("[ok] Program sudah versi terbaru.")
    return 0


def jalankan_update_manual():
    """python cek_pc.py --update : periksa dan pasang pembaruan sekarang."""
    log("[i] Memeriksa pembaruan dari github.com/%s/%s (utama) ..."
        % (REPO_OWNER, REPO_NAME))
    v = cek_versi_baru()
    if not v:
        log("[ok] Program sudah versi terbaru (v%s)." % __version__)
        return 0
    log("[i] Versi baru ditemukan: v%s" % v)
    if not terapkan_pembaruan(v):
        return 1
    if cari_instance():
        log("[i] Menyalakan ulang program yang berjalan di latar belakang...")
        stop_background()
        argumen = baca_args_tersimpan()
        if argumen:
            nyalakan_latar_belakang(argumen)
            log("[ok] Selesai. Versi baru sudah berjalan.")
        else:
            log("[i] Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
    else:
        log("[i] Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
    return 0


# ==================================================================
#  SUHU - LibreHardwareMonitor (web server lokal)
# ==================================================================

def suhu_dari_lhm(data):
    """Ambil sensor suhu dari isi data.json milik LibreHardwareMonitor."""
    hasil = []

    def telusuri(node, hw, urutan):
        if "HardwareId" in node:
            hw = node.get("Text") or ""
            hid = node["HardwareId"]
            urutan = 0 if "cpu" in hid else (1 if "gpu" in hid else 2)
        nama = node.get("Text") or "Suhu"
        # batas/ambang suhu bukan suhu yang sedang terukur
        bukan_suhu = ("Limit", "Resolution", "Warning", "Critical", "Distance")
        if node.get("Type") == "Temperature" and not any(k in nama for k in bukan_suhu):
            # RawValue selalu Celsius; desimalnya bisa koma (Windows bahasa Indonesia)
            m = re.search(r"-?\d+(?:[.,]\d+)?", node.get("RawValue") or node.get("Value") or "")
            v = float(m.group(0).replace(",", ".")) if m else 0.0
            if 0 < v < 125:     # sensor yang tidak tersambung melapor 0 / 127 / minus
                if nama.startswith(("Temperature", "Composite")):   # nama terlalu umum
                    nama = "%s %s" % (hw[:20], nama.replace("Temperature", "").strip())
                hasil.append((urutan, {"label": nama.strip()[:24], "value": round(v, 1)}))
        for anak in node.get("Children") or []:
            telusuri(anak, hw, urutan)

    telusuri(data, "", 2)
    hasil.sort(key=lambda x: x[0])      # CPU dulu, lalu GPU, lalu lainnya
    return [item for _, item in hasil]


def baca_suhu_lhm():
    """Baca suhu dari LibreHardwareMonitor; kembalikan (daftar, alasan).

    v1.7: alasan menjelaskan mengapa daftar bisa kosong, supaya kotak
    Suhu di dashboard bisa menampilkan masalah yang sebenarnya:
      "mati"  - LibreHardwareMonitor / web servernya tidak merespons
      "sandi" - kata sandi tidak cocok (LHM perlu dinyalakan ulang)
      "kosong" - terbaca tapi belum ada satu pun sensor suhu
    """
    try:
        atur = {e.get("key"): e.get("value") for e in ET.parse(LHM_CONFIG).getroot().iter("add")}
    except (OSError, ET.ParseError):
        atur = {}
    req = urllib.request.Request(
        "http://127.0.0.1:%s/data.json" % (atur.get("listenerPort") or LHM_PORT))
    if atur.get("authenticationEnabled") == "true":
        # LHM 0.9.6 menyimpan hash sandi di config dan membandingkannya
        # dengan hash sandi yang dikirim - jadi "sandi"-nya memang persis
        # nilai yang sedang tertulis di file config itu.
        kunci = "%s:%s" % (atur.get("authenticationUserName", ""),
                           atur.get("authenticationPassword", ""))
        req.add_header("Authorization",
                       "Basic " + base64.b64encode(kunci.encode("utf-8")).decode("ascii"))
    try:
        buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        with buka(req, timeout=5) as r:
            data = json.loads(r.read().decode("utf-8-sig"))
    except urllib.error.HTTPError as e:
        return [], ("sandi" if e.code == 401 else "mati")
    except (OSError, ValueError):
        return [], "mati"
    hasil = suhu_dari_lhm(data)
    return (hasil, "") if hasil else ([], "kosong")


def port_lhm():
    """Port web server LHM: LHM_PORT bila bebas (atau dipakai LHM sendiri).

    v1.8: bila port 8085 dipakai program lain, web server sensor tidak
    bisa menyala dan suhu mati diam-diam. Kini otomatis memakai port
    bebas berikutnya (8086, 8087, ...) - baca_suhu_lhm membaca port
    yang tertulis di config, jadi keduanya selalu cocok.
    """
    for port in range(LHM_PORT, LHM_PORT + 20):
        pemegang = pemegang_port(port)
        if pemegang is not None:
            try:
                if (pemegang.name() or "").lower() == "librehardwaremonitor.exe":
                    return port       # dipakai LHM sendiri: bukan masalah
            except psutil.Error:
                pass
            continue                   # dipakai program lain: cari port lain
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", port))
            return port                # benar-benar bebas
        except OSError:
            pass                       # tertahan bekas koneksi lama
        finally:
            s.close()
    return LHM_PORT


def atur_lhm():
    """Nyalakan web server LHM (berkata sandi) dan mulai diam di system tray."""
    try:
        akar = ET.parse(LHM_CONFIG).getroot()
    except (OSError, ET.ParseError):
        akar = ET.Element("configuration")
    bagian = akar.find("appSettings")
    if bagian is None:
        bagian = ET.SubElement(akar, "appSettings")
    ada = {e.get("key"): e for e in bagian.findall("add")}
    lama = {kunci: e.get("value") for kunci, e in ada.items()}
    sandi = lama.get("authenticationPassword") if lama.get("authenticationUserName") == "cekpc" else ""
    for kunci, nilai in (
            ("runWebServerMenuItem", "true"),
            ("listenerPort", str(port_lhm())),
            ("authenticationEnabled", "true"),
            ("authenticationUserName", "cekpc"),
            ("authenticationPassword", sandi or secrets.token_hex(16)),
            ("startMinMenuItem", "true"),
            ("minTrayMenuItem", "true"),
            ("minCloseMenuItem", "true")):
        if kunci not in ada:
            ada[kunci] = ET.SubElement(bagian, "add", key=kunci)
        ada[kunci].set("value", nilai)
    ET.ElementTree(akar).write(LHM_CONFIG, encoding="utf-8", xml_declaration=True)


def unduh_lhm(hening=False):
    """Unduh LibreHardwareMonitor; hening=True tanpa mencetak kegagalan
    (dipakai untuk mencoba lagi diam-diam saat internet belum siap)."""
    if not hening:
        log("[i] Mengunduh LibreHardwareMonitor (gratis, sekali saja)...")
    arsip = LHM_DIR + ".zip"
    try:
        unduh_url(LHM_URL, arsip)          # v1.9: tahan sertifikat tak dikenal
        with open(arsip, "rb") as f:
            # file ini nanti dijalankan sebagai administrator: pastikan asli
            if hashlib.sha256(f.read()).hexdigest() != LHM_SHA256:
                raise ValueError("sidik jari (SHA-256) file tidak cocok")
        with zipfile.ZipFile(arsip) as z:
            z.extractall(LHM_DIR)
        return True
    except Exception as e:
        if not hening:
            log("[X] Gagal menyiapkan sensor suhu: %s" % e)
        return False
    finally:
        if os.path.isfile(arsip):
            os.remove(arsip)


def lhm_proses():
    """Proses LibreHardwareMonitor yang sedang berjalan (atau None)."""
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info.get("name") or "").lower() == "librehardwaremonitor.exe":
                return p
        except Exception:
            continue
    return None


def lhm_berjalan():
    return lhm_proses() is not None


def dotnet_release():
    """Angka "Release" .NET Framework 4.x dari registry Windows, atau None.

    Dipakai untuk mengetahui lebih dulu apakah LibreHardwareMonitor 0.9.6
    (butuh .NET 4.7.2) bisa berjalan. Di Windows 10 lama yang belum pernah
    di-update, .NET yang terpasang masih lebih tua sehingga LHM gagal
    menyala diam-diam - inilah penyebab suhu mati yang paling umum.
    None berarti tidak terbaca: jangan menghalangi, biarkan LHM mencoba.

    v1.7.1: dibaca langsung dari registry lewat modul winreg - instan
    dan pasti terbaca. (v1.7 memakai PowerShell; pada Windows 10 yang
    baru menyala PowerShell sering sekali lambat, lebih dari batas
    waktu 4 detik, sehingga pemeriksaan ini sering tidak memberi
    jawaban dan penyebab suhu mati tidak ketahuan.)
    """
    if not IS_WINDOWS:
        return None
    try:
        import winreg
        k = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full",
            0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
        try:
            nilai, _ = winreg.QueryValueEx(k, "Release")
            return int(nilai)
        finally:
            k.Close()
    except (ImportError, OSError, ValueError, TypeError):
        pass
    # cadangan: cara lama lewat PowerShell (PC tanpa modul winreg)
    out = ps_run("(Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\NET Framework"
                 " Setup\\NDP\\v4\\Full' -Name Release -ErrorAction SilentlyContinue)"
                 ".Release", 4.0)
    try:
        return int(out.strip())
    except (AttributeError, ValueError, TypeError):
        return None


def _restart_lhm(proses):
    """Hentikan LibreHardwareMonitor yang salah atur, lalu nyalakan ulang.

    v1.8: LHM yang dinyalakan lewat jendela izin Windows berjalan sebagai
    administrator sehingga TIDAK BISA dihentikan dari program ini. Dulu
    begitu itu terjadi suhu mati sampai program di-restart. Sekarang
    pengaturan tetap diperbaiki dan LHM tetap dijalankan ulang (instance
    baru memakai pengaturan yang benar); bila perlu menutup yang lama,
    catatannya ada di kotak Suhu dashboard.
    """
    log("[i] Menyalakan ulang LibreHardwareMonitor dengan pengaturan yang benar...")
    berhenti = False
    try:
        proses.terminate()
        proses.wait(timeout=8)
        berhenti = True
    except Exception:
        try:
            proses.kill()
            proses.wait(timeout=8)
            berhenti = True
        except Exception:
            berhenti = False
    atur_lhm()
    if not berhenti:
        log("[!] LibreHardwareMonitor yang lama tidak bisa dihentikan otomatis")
        log("    (ia berjalan sebagai administrator). Bila suhu belum juga")
        log("    terbaca: klik panah di pojok kanan bawah layar, klik kanan")
        log("    ikon LibreHardwareMonitor, pilih Exit, lalu jalankan")
        log("    MULAI_CEK_PC.bat lagi.")
    log("[i] Klik YES pada jendela izin Windows bila muncul.")
    try:
        os.startfile(LHM_EXE)       # Windows akan meminta izin administrator
        return True
    except OSError as e:
        log("[!] Sensor suhu tidak dijalankan: %s" % e)
        return False


def setup_suhu(otomatis=False, hanya_siapkan=False):
    """Pasang (sekali) dan jalankan LibreHardwareMonitor.

    v1.7: kini memeriksa dulu .NET Framework, dan bila LibreHardwareMonitor
    memang sudah berjalan ia tidak langsung menyerah - web servernya
    diperiksa dan bila perlu LHM dinyalakan ulang dengan pengaturan benar.
    v1.7.1: hanya_siapkan=True hanya memastikan file sensor siap
    (terunduh + teratur) TANPA menjalankannya - dipakai untuk mencoba
    unduhan berkali-kali saat internet PC baru menyala lama, tanpa
    memunculkan jendela izin Windows.
    Kembalikan True bila sensor suhu berpeluang terbaca.
    """
    global SUHU_SEBAB
    if otomatis and not hanya_siapkan:
        log("[i] Suhu masih kosong - mencoba menyalakan sensor otomatis...")
    if not IS_WINDOWS:
        if not hanya_siapkan:
            log("[i] Langkah ini hanya untuk Windows.")
        return False
    proses = lhm_proses()
    if proses:
        hasil, alasan = baca_suhu_lhm()
        if hasil or alasan == "kosong":
            if not hanya_siapkan:
                log("[i] LibreHardwareMonitor sudah berjalan.")
            SUHU_SEBAB = "" if hasil else alasan
            return True
        if hanya_siapkan:
            return True          # sudah terpasang; masalahnya di penyetelan
        log("[i] LibreHardwareMonitor berjalan tapi suhu tidak terbaca (%s)." % alasan)
        if _restart_lhm(proses):
            SUHU_SEBAB = ""
            return True
        SUHU_SEBAB = "restart"  # v1.8: gagal total dijalankan ulang
        return False
    rel = dotnet_release()
    if rel is not None and rel < DOTNET_MIN:
        global _DOTNET_SUDAH
        SUHU_SEBAB = "dotnet"
        if not _DOTNET_SUDAH:    # v1.8: pesan & halaman unduh cukup sekali
            _DOTNET_SUDAH = True
            log("[X] Sensor suhu butuh .NET Framework 4.7.2 atau lebih baru;")
            log("    yang terpasang di Windows ini lebih lama (Release=%s)." % rel)
            log("    Pasang gratis dari:")
            log("    " + DOTNET_HALAMAN)
            if not otomatis:     # jalankan manual: buka halamannya sekalian
                try:
                    os.startfile(DOTNET_HALAMAN)
                except OSError:
                    pass
            log("    (pilih \"Runtime\" lalu jalankan filenya), setelah itu")
            log("    jalankan MULAI_CEK_PC.bat lagi.")
        return False
    if not os.path.isfile(LHM_EXE) and not unduh_lhm(hening=otomatis):
        SUHU_SEBAB = "unduh"
        return False
    atur_lhm()
    if hanya_siapkan:
        SUHU_SEBAB = ""     # file siap; menjalankannya menyusul (jendela izin)
        return True
    log("[i] Klik YES pada jendela izin Windows.")
    log("    Jika ditanya memasang PawnIO, klik OK (driver gratis pembaca suhu CPU).")
    try:
        os.startfile(LHM_EXE)       # Windows akan meminta izin administrator
        SUHU_SEBAB = ""
        return True
    except OSError as e:
        log("[!] Sensor suhu tidak dijalankan: %s" % e)
        SUHU_SEBAB = "start"
        return False


# ==================================================================
#  ANALISA 24 JAM - aplikasi apa yang paling memberatkan PC
# ==================================================================

def fmt_size(b):
    """Ukuran byte menjadi teks ringkas, mis. 1.5 KB / 2.0 GB."""
    b = float(b or 0)
    for satuan in ("B", "KB", "MB", "GB"):
        if b < 1024 or satuan == "GB":
            return ("%.0f %s" % (b, satuan)) if satuan == "B" \
                else ("%.1f %s" % (b, satuan))
        b /= 1024.0


def analisa_baru():
    """Struktur data analisa yang kosong."""
    return {"diperbarui": 0.0, "lapor_hari": "", "bucket": {}}


def analisa_buka():
    """Muat analisa_proses.json; mulai dari kosong bila rusak / tidak ada."""
    try:
        with open(ANALISA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("bucket"), dict):
            data.setdefault("diperbarui", 0.0)
            data.setdefault("lapor_hari", "")
            return data
    except (OSError, ValueError):
        pass
    return analisa_baru()


def analisa_catat(data, agregat, now):
    """Tambah satu sampel pemakaian (agregat per nama aplikasi)."""
    jam = int(now // 3600)                    # satu bucket per jam
    bucket = data["bucket"].setdefault(str(jam), {})
    for nama, d in agregat.items():
        cpu, mem = d["cpu"], d["mem"]
        b = bucket.get(nama)
        if b is None:
            bucket[nama] = [cpu, cpu, mem, mem, 1]     # jumlah, puncak, n
        else:
            b[0] += cpu
            b[1] = max(b[1], cpu)
            b[2] += mem
            b[3] = max(b[3], mem)
            b[4] += 1
    data["diperbarui"] = now


def analisa_bersihkan(data, now):
    """Buang bucket yang lebih tua dari jendela 24 jam."""
    batas = int((now - ANALISA_JENDELA) // 3600)
    for k in [k for k in data["bucket"] if int(k) < batas]:
        del data["bucket"][k]


def analisa_ringkas(data, now):
    """Ringkasan 24 jam: aplikasi terberat menurut CPU dan RAM."""
    jumlah = {}      # nama -> [cpu_jumlah, cpu_puncak, n_sampel]
    memori = {}      # nama -> [mem_jumlah, mem_puncak]
    aktif = {}       # nama -> berapa jam tercatat
    for bucket in data["bucket"].values():
        for nama, b in bucket.items():
            t = jumlah.setdefault(nama, [0.0, 0.0, 0])
            t[0] += b[0]; t[1] = max(t[1], b[1]); t[2] += b[4]
            m = memori.setdefault(nama, [0.0, 0])
            m[0] += b[2]; m[1] = max(m[1], b[3])
            aktif[nama] = aktif.get(nama, 0) + 1

    def rata_cpu(nama):
        t = jumlah[nama]
        return t[0] / t[2] if t[2] else 0.0

    def rata_mem(nama):
        n = jumlah[nama][2]
        return memori[nama][0] / n if n else 0.0

    cpu_top = sorted(jumlah, key=rata_cpu, reverse=True)[:10]
    mem_top = sorted(memori, key=rata_mem, reverse=True)[:10]
    return {
        "jam": len(data["bucket"]),
        "cpu": [{"name": n, "avg": round(rata_cpu(n), 1),
                 "puncak": round(jumlah[n][1], 1), "aktif": aktif[n]}
                for n in cpu_top],
        "ram": [{"name": n, "avg": round(rata_mem(n)),
                 "puncak": memori[n][1], "aktif": aktif[n]}
                for n in mem_top],
    }


def analisa_teks(ringkas, hostname):
    """Susun teks laporan 24 jam (untuk Telegram dan laporan_24jam.txt)."""
    baris = ["[CekPC] Laporan 24 jam - %s" % (hostname or "PC"),
             "data %d jam terakhir" % ringkas.get("jam", 0), "",
             "Paling memberatkan CPU:"]
    if ringkas["cpu"]:
        for i, r in enumerate(ringkas["cpu"][:5], 1):
            baris.append("  %d. %s - rata %s%%, puncak %s%% (%d jam aktif)"
                         % (i, r["name"], r["avg"], r["puncak"], r["aktif"]))
    else:
        baris.append("  (data belum cukup)")
    baris += ["", "Paling banyak memakai RAM:"]
    if ringkas["ram"]:
        for i, r in enumerate(ringkas["ram"][:5], 1):
            baris.append("  %d. %s - rata %s, puncak %s"
                         % (i, r["name"], fmt_size(r["avg"]),
                            fmt_size(r["puncak"])))
    else:
        baris.append("  (data belum cukup)")
    return "\n".join(baris)


# ==================================================================
#  MONITOR - thread pengumpul data PC
# ==================================================================

class Monitor(threading.Thread):

    def __init__(self):
        super().__init__(daemon=True)
        self.lock = threading.Lock()
        self.state = {}
        self.hostname = platform.node() or "PC"
        self.os_name = "%s %s (%s)" % (platform.system(), platform.release(), platform.machine())
        self.cpu_name = ""
        self.ip = local_ip()
        self._addr_key = None
        # v1.5: ukuran penampung riwayat. Dulu hist_cpu/hist_ram memakai
        # len(self.hist_t) yang saat itu masih 0, sehingga maxlen-nya 0 dan
        # SEMUA data CPU/RAM terbuang - itulah sebabnya grafik tidak pernah
        # menggambar. Sekarang ketiganya memakai ukuran yang sama dan benar.
        _maks_titik = int(HISTORY_SECONDS / HISTORY_INTERVAL) + 2
        self.hist_t = deque(maxlen=_maks_titik)
        self.hist_cpu = deque(maxlen=_maks_titik)
        self.hist_ram = deque(maxlen=_maks_titik)
        # v1.7: grafik 24 jam - titik per menit (rata-rata sampel 5 detik)
        _maks_menit = HISTORY24_MINUTES + 2
        self.hist_t24 = deque(maxlen=_maks_menit)
        self.hist_cpu24 = deque(maxlen=_maks_menit)
        self.hist_ram24 = deque(maxlen=_maks_menit)
        self._m_id = None          # menit (epoch // 60) yang sedang diakumulasi
        self._m_sum_cpu = 0.0
        self._m_sum_ram = 0.0
        self._m_cnt = 0
        self._last_disk = 0.0
        self._last_hist = 0.0
        self._net_prev = psutil.net_io_counters()
        self._net_t = time.time()
        self._disks = []
        self._temps = []
        self._temps_note = ""
        # v1.3: data analisa 24 jam (dimuat dari file agar tak hilang saat restart)
        self.analisa = analisa_buka()
        analisa_bersihkan(self.analisa, time.time())
        self._analisa_simpan_t = time.time()
        self._agregat_proses = {}
        self.detect_hardware()
        # priming cpu_percent agar nilai pertama tidak 0
        try:
            psutil.cpu_percent(interval=None)
        except Exception:
            pass
        try:
            psutil.cpu_percent(interval=None, percpu=True)
        except Exception:
            pass

    # ---------------------------------------------------------- info awal
    def detect_hardware(self):
        name = None
        if IS_WINDOWS:
            out = ps_run("(Get-CimInstance Win32_Processor | Select-Object -First 1).Name", 4.0)
            if out and ("GHz" in out or "CPU" in out):
                name = " ".join(out.split())
        if not name:
            try:
                with open("/proc/cpuinfo", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if line.startswith("model name"):
                            name = line.split(":", 1)[1].strip()
                            break
            except Exception:
                pass
        if not name:
            p = platform.processor()
            if p:
                name = p
        self.cpu_name = (name or "").strip()[:52]

    # ---------------------------------------------------------- suhu
    def read_temperatures(self):
        hasil = []
        fn = getattr(psutil, "sensors_temperatures", None)
        if fn:
            try:
                groups = fn() or {}
                for grp, entries in groups.items():
                    for e in entries:
                        if e.current is not None:
                            hasil.append({"label": e.label or grp, "value": round(e.current, 1)})
            except Exception:
                pass
        if hasil:
            self._temps_note = ""
            return hasil
        if not IS_WINDOWS:
            self._temps_note = "Sensor suhu tidak terdeteksi pada sistem ini."
            return []
        # 0) LibreHardwareMonitor versi baru: hanya lewat web server lokalnya
        lhm, alasan = baca_suhu_lhm()
        if lhm:
            self._temps_note = ""
            return lhm
        # 1) LibreHardwareMonitor lama / OpenHardwareMonitor jika sedang berjalan
        for ns in ("root/LibreHardwareMonitor", "root/OpenHardwareMonitor"):
            data = ps_json(
                "Get-CimInstance -Namespace %s -ClassName Sensor -Filter \"SensorType='Temperature'\"" % ns, 3.0)
            if data:
                for d in data:
                    try:
                        v = float(d.get("Value"))
                    except Exception:
                        continue
                    if -20 < v < 150:
                        nm = str(d.get("Name") or "Suhu").split("/")[-1]
                        hasil.append({"label": nm[:24], "value": round(v, 1)})
            if hasil:
                self._temps_note = ""
                return hasil
        # 2) Thermal zone ACPI (butuh hak admin, tidak selalu tersedia)
        data = ps_json("Get-CimInstance -Namespace root/WMI -ClassName MSAcpi_ThermalZoneTemperature", 3.0)
        if data:
            for d in data:
                try:
                    v = float(d.get("CurrentTemperature"))
                except Exception:
                    continue
                c = v / 10.0 - 273.15
                if 0 < c < 120:
                    nm = str(d.get("InstanceName") or "ThermalZone").split("\\")[-1]
                    hasil.append({"label": nm[:24], "value": round(c, 1)})
        if hasil:
            self._temps_note = ""
            return hasil
        # v1.7: pesan sesuai penyebab yang sebenarnya, bukan tebak-tebakan
        sebab = SUHU_SEBAB or alasan
        if sebab == "dotnet":
            self._temps_note = ("Sensor suhu butuh .NET Framework 4.7.2 - unduh & "
                                "pasang gratis dari dotnet.microsoft.com (cari "
                                ".NET Framework 4.7.2, pilih Runtime), lalu "
                                "jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "unduh":
            self._temps_note = ("File sensor suhu belum bisa diunduh - internet "
                                "di PC ini belum siap. Akan dicoba lagi otomatis "
                                "tiap beberapa menit; suhu menyusul begitu "
                                "internet siap.")
        elif sebab == "kosong":
            self._temps_note = ("LibreHardwareMonitor aktif tapi belum ada sensor "
                                "yang terbaca. Bila diminta memasang PawnIO klik "
                                "OK lalu tunggu 1-2 menit; bila tetap kosong, "
                                "periksa antivirus dan Isolasi Inti / Core "
                                "Isolation di Windows Security (kadang memblokir "
                                "driver pembaca suhu) lalu jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "sandi":
            self._temps_note = ("LibreHardwareMonitor aktif tapi pengaturannya tidak "
                                "cocok - sedang diperbaiki otomatis. Bila lebih "
                                "dari 10 menit masih begini: klik panah di pojok "
                                "kanan bawah, klik kanan ikon LibreHardwareMonitor, "
                                "pilih Exit, lalu jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "restart":
            self._temps_note = ("Sensor suhu macet: LibreHardwareMonitor tidak "
                                "bisa dinyalakan ulang otomatis. Klik panah di "
                                "pojok kanan bawah layar, klik kanan ikon "
                                "LibreHardwareMonitor, pilih Exit, lalu jalankan "
                                "MULAI_CEK_PC.bat lagi.")
        elif alasan == "mati":
            self._temps_note = ("Sensor suhu sedang dinyalakan - klik YES pada "
                                "jendela izin Windows bila muncul; suhu menyusul "
                                "1-2 menit setelah itu. Bila pesan ini terus "
                                "muncul: tutup ikon LibreHardwareMonitor di "
                                "system tray (klik kanan, Exit) lalu jalankan "
                                "MULAI_CEK_PC.bat lagi.")
        else:
            self._temps_note = ("Sensor suhu belum terbaca. Jalankan MULAI_CEK_PC.bat "
                                "di PC, klik Yes pada izin Windows, dan OK jika "
                                "diminta memasang PawnIO.")
        return hasil

    def saat_coba_suhu(self, kosong):
        """v1.8: jadwal percobaan menyalakan sensor - tidak berhenti di 3x.

        Percobaan pada pembacaan ke-2 (+-1 menit), ke-22 dan ke-42, lalu
        setiap 120 pembacaan (+-1 jam) - bila jendela izin Windows tadi
        terlewat, sensor tetap dicoba lagi tanpa harus me-restart program.
        """
        return kosong in (2, 22, 42) or (kosong > 42 and (kosong - 42) % 120 == 0)

    def temp_loop(self):
        kosong = 0        # jumlah pembacaan suhu kosong berturut-turut (v1.7)
        while True:
            try:
                self._temps = self.read_temperatures()
            except Exception:
                self._temps = []
            # v1.7: suhu kosong di Windows dipulihkan sendiri: +-1 menit
            # setelah menyala, lalu tiap +-10 menit, maksimal 3 kali per
            # sesi (setiap percobaan bisa memunculkan jendela izin Windows
            # - memang harus diklik YES supaya sensor boleh dibaca).
            # v1.7.1: bila file sensor belum terunduh (penyebab paling
            # sering: internet PC belum siap saat program menyala),
            # unduhannya dicoba lagi tiap +-2,5 menit TANPA batas dan
            # tanpa jendela izin; begitu file jadi, jadwal menyalakan
            # sensor dimulai dari baru.
            if IS_WINDOWS and not self._temps:
                kosong += 1
                try:
                    if not os.path.isfile(LHM_EXE):
                        if kosong % 5 == 2 and setup_suhu(otomatis=True,
                                                         hanya_siapkan=True):
                            log("[ok] File sensor suhu selesai disiapkan - "
                                "menyalakannya otomatis...")
                            kosong = 0   # file siap: jadwal nyalakan mulai baru
                    elif self.saat_coba_suhu(kosong):
                        setup_suhu(otomatis=True)
                except Exception:
                    pass
            else:
                kosong = 0
            time.sleep(TEMP_INTERVAL)

    # ---------------------------------------------------------- disk
    def read_disks(self):
        out = []
        seen = set()
        try:
            parts = psutil.disk_partitions(all=False)
            if not parts:
                parts = psutil.disk_partitions(all=True)
        except Exception:
            return out
        for part in parts:
            if "cdrom" in part.opts or not (part.device or part.mountpoint):
                continue
            if part.mountpoint in seen:
                continue
            try:
                u = psutil.disk_usage(part.mountpoint)
            except Exception:
                continue
            if u.total <= 0:
                continue
            seen.add(part.mountpoint)
            label = part.device.rstrip("\\/") if IS_WINDOWS else (part.mountpoint or part.device)
            out.append({"device": label, "total": u.total, "used": u.used,
                        "percent": u.percent})
        return out

    # ---------------------------------------------------------- proses
    def read_processes(self):
        """Proses terberat saat ini + agregat per nama untuk analisa 24 jam."""
        rows = []
        agregat = {}
        try:
            it = psutil.process_iter(["pid", "name"])
        except Exception:
            return rows
        for p in it:
            try:
                if p.pid == 0:
                    continue
                nama = p.info.get("name") or "?"
                cpu = p.cpu_percent(interval=None)   # 0.0 pada pemanggilan pertama
                mem = p.memory_info().rss
                rows.append((nama, cpu, mem))
                kunci = nama.lower()
                if "system idle process" not in kunci:    # bukan beban nyata
                    a = agregat.setdefault(kunci, {"cpu": 0.0, "mem": 0})
                    a["cpu"] += cpu
                    a["mem"] += mem
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            except Exception:
                continue
        rows.sort(key=lambda r: (r[1], r[2]), reverse=True)
        self._agregat_proses = agregat
        return [{"name": n[:32], "cpu": round(c, 1), "mem": m} for n, c, m in rows[:10]]

    # ---------------------------------------------------------- alamat
    def update_address(self):
        """Tulis ulang alamat_ip.txt + QR bila IP atau alamat internet berubah."""
        ip = local_ip()
        key = (ip, TUNNEL_URL)
        # v1.8: alamat yang harus sampai ke Telegram dicatat di sini;
        # pengirimannya dikerjakan telegram_loop di thread terpisah,
        # jadi jaringan yang lambat tidak pernah menahan statistik.
        telegram_alamat(ip)
        terkirim = (not TG["on"]) or (TG["last_key"] == key)
        if key == self._addr_key and os.path.isfile(ADDR_FILE) and terkirim:
            return
        if ip != self.ip:
            log("[i] Alamat IP berubah: %s -> %s" % (self.ip, ip))
            self.ip = ip
        write_address_file(ip)
        save_qr(TUNNEL_URL or "http://%s:%d" % (ip, PORT))
        self._addr_key = key

    # ---------------------------------------------------------- tick
    def _tick(self):
        now = time.time()
        cpu = psutil.cpu_percent(interval=None)
        per = psutil.cpu_percent(interval=None, percpu=True)
        try:
            fr = psutil.cpu_freq()
            f_cur = fr.current if fr else None
        except Exception:
            f_cur = None
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()

        nio = psutil.net_io_counters()
        dt = max(0.1, now - self._net_t)
        down = max(0.0, (nio.bytes_recv - self._net_prev.bytes_recv) / dt)
        up = max(0.0, (nio.bytes_sent - self._net_prev.bytes_sent) / dt)
        self._net_prev, self._net_t = nio, now

        if now - self._last_disk >= DISK_INTERVAL:
            self._disks = self.read_disks()
            self._last_disk = now

        try:
            uptime = now - psutil.boot_time()
        except Exception:
            uptime = 0

        self.state = {
            "ts": now,
            "hostname": self.hostname,
            "os": self.os_name,
            "cpu_name": self.cpu_name,
            "cpu": {"percent": cpu, "per_core": per, "freq_mhz": f_cur},
            "ram": {"total": vm.total, "used": vm.total - vm.available,
                    "percent": vm.percent, "swap_percent": sw.percent},
            "disks": self._disks,
            "temps": self._temps,
            "temps_note": self._temps_note,
            "net": {"ip": self.ip, "down": down, "up": up},
            "uptime": uptime,
            "processes": self.read_processes(),
            "telegram": telegram_status(),   # v1.8: terlihat di dashboard
        }
        # v1.3: catat sampel ini untuk analisa 24 jam
        analisa_catat(self.analisa, self._agregat_proses, now)
        if now - self._analisa_simpan_t >= ANALISA_SIMPAN:
            self._analisa_simpan_t = now
            self.simpan_analisa()
        if now - self._last_hist >= HISTORY_INTERVAL:
            self.hist_t.append(int(now))
            self.hist_cpu.append(cpu)
            self.hist_ram.append(vm.percent)
            self._last_hist = now
            self.catat_menit(now, cpu, vm.percent)   # v1.7: grafik 24 jam

    def run(self):
        threading.Thread(target=self.temp_loop, daemon=True).start()
        while True:
            t0 = time.time()
            try:
                self.update_address()
            except OSError as e:
                log("[!] gagal menulis alamat_ip.txt: %s" % e)
            try:
                with self.lock:
                    self._tick()
                # v1.8: laporan harian Telegram dikirim telegram_loop
                # (thread khusus), bukan lagi dari sini
            except Exception as e:
                try:
                    log("[!] sampling error: %r" % (e,))
                except Exception:
                    pass
            time.sleep(max(0.2, SAMPLE_INTERVAL - (time.time() - t0)))

    def snapshot(self):
        with self.lock:
            return dict(self.state)

    def catat_menit(self, now, cpu, ram):
        """v1.7: akumulasi titik 5-detik ke ember menit untuk grafik 24 jam."""
        mid = int(now // HISTORY24_INTERVAL)
        if mid != self._m_id:
            self._tutup_menit()
            self._m_id = mid
            self._m_sum_cpu, self._m_sum_ram, self._m_cnt = cpu, ram, 1
        else:
            self._m_sum_cpu += cpu
            self._m_sum_ram += ram
            self._m_cnt += 1

    def _tutup_menit(self):
        """Simpan rata-rata menit yang sudah selesai ke penampung 24 jam."""
        if self._m_id is not None and self._m_cnt:
            self.hist_t24.append(int(self._m_id * HISTORY24_INTERVAL))
            self.hist_cpu24.append(self._m_sum_cpu / self._m_cnt)
            self.hist_ram24.append(self._m_sum_ram / self._m_cnt)

    def history(self):
        with self.lock:
            # v1.5: "now" = waktu PC saat ini, dipakai halaman web sebagai
            # patokan sumbu waktu agar grafik tetap benar walau jam HP
            # dan jam PC berbeda.
            # v1.7: dua rentang - "t/cpu/ram" (60 mnt, titik 5 detik) dan
            # "t24/cpu24/ram24" (24 jam, titik rata-rata per menit).
            hasil = {"now": int(time.time()),
                     "t": list(self.hist_t),
                     "cpu": [round(x, 1) for x in self.hist_cpu],
                     "ram": [round(x, 1) for x in self.hist_ram],
                     "t24": list(self.hist_t24),
                     "cpu24": [round(x, 1) for x in self.hist_cpu24],
                     "ram24": [round(x, 1) for x in self.hist_ram24]}
            # menit yang sedang berjalan ikut ditampilkan (sementara)
            # supaya ujung kanan grafik 24 jam tetap hidup
            if self._m_id is not None and self._m_cnt:
                hasil["t24"].append(int(self._m_id * HISTORY24_INTERVAL))
                hasil["cpu24"].append(round(self._m_sum_cpu / self._m_cnt, 1))
                hasil["ram24"].append(round(self._m_sum_ram / self._m_cnt, 1))
            return hasil

    def simpan_analisa(self):
        """Simpan data analisa ke file dan perbarui laporan_24jam.txt."""
        analisa_bersihkan(self.analisa, time.time())
        try:
            with open(ANALISA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.analisa, f)
        except OSError:
            pass
        try:
            teks = analisa_teks(analisa_ringkas(self.analisa, time.time()),
                                self.hostname)
            with open(LAPORAN_FILE, "w", encoding="utf-8") as f:
                f.write("Diperbarui : %s\n\n%s\n"
                        % (time.strftime("%Y-%m-%d %H:%M"), teks))
        except OSError:
            pass

    def laporan_harian(self):
        """Kirim laporan 24 jam ke Telegram sekali sehari (setelah jam 20)."""
        if not (TG["on"] and TG["siap"]):
            return
        kini = time.localtime()
        hari = time.strftime("%Y-%m-%d", kini)
        if kini.tm_hour < LAPOR_JAM or self.analisa.get("lapor_hari") == hari:
            return
        teks = analisa_teks(analisa_ringkas(self.analisa, time.time()),
                            self.hostname)
        if kirim_telegram(teks):
            self.analisa["lapor_hari"] = hari
            self.simpan_analisa()


# ==================================================================
#  TUNNEL CLOUDFLARE (akses dari internet)
# ==================================================================

def find_cloudflared():
    name = "cloudflared.exe" if IS_WINDOWS else "cloudflared"
    for base in (BASE_DIR, os.path.join(BASE_DIR, "bin")):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            return p
    return shutil.which("cloudflared")


def download_cloudflared():
    plat = platform.system()
    mach = platform.machine().lower()
    if plat == "Windows" and mach in ("amd64", "x86_64"):
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
        name = "cloudflared.exe"
    elif plat == "Linux" and mach in ("amd64", "x86_64", "aarch64", "arm64"):
        arm = "arm64" if "arm" in mach else "amd64"
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-" + arm
        name = "cloudflared"
    else:
        log("[X] Unduh cloudflared manual dari:")
        log("    https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/")
        return None
    dst = os.path.join(BASE_DIR, name)
    if os.path.isfile(dst):
        return dst
    log("[i] Mengunduh cloudflared dari situs resmi Cloudflare...")

    def hook(n, bs, total):
        if total > 0:
            pct = min(100, int(n * bs * 100.0 / total))
            print("    progres %3d%%" % pct, end="\r", flush=True)

    try:
        unduh_url(url, dst, reporthook=hook)   # v1.9: tahan sertifikat tak dikenal
        print()
        if plat == "Linux":
            os.chmod(dst, 0o755)
        return dst
    except Exception as e:
        log("")
        log("[X] Unduhan gagal: %s" % e)
        try:
            os.remove(dst)
        except Exception:
            pass
        return None


def segarkan_cloudflared():
    """Ganti binary cloudflared (unduhan kita) bila sudah tua (v1.4).

    cloudflared versi lama bisa lambat / gagal membuat tunnel di
    jaringan baru. Salinan milik kita di folder program diganti versi
    terbaru dari halaman resmi Cloudflare bila sudah lebih tua dari
    +-120 hari; cloudflared milik winget tidak disentuh (diperbarui
    winget sendiri). Gagal unduh bukan masalah: versi lama dipakai.
    """
    nama = "cloudflared.exe" if IS_WINDOWS else "cloudflared"
    berkas = os.path.join(BASE_DIR, nama)
    if not os.path.isfile(berkas):
        return
    try:
        umur = time.time() - os.path.getmtime(berkas)
    except OSError:
        return
    if umur < CLOUDFLARED_MAKS_UMUR:
        return
    plat = platform.system()
    mach = platform.machine().lower()
    if plat == "Windows" and mach in ("amd64", "x86_64"):
        url = ("https://github.com/cloudflare/cloudflared/releases/latest/"
               "download/cloudflared-windows-amd64.exe")
    elif plat == "Linux" and mach in ("amd64", "x86_64", "aarch64", "arm64"):
        url = ("https://github.com/cloudflare/cloudflared/releases/latest/"
               "download/cloudflared-linux-"
               + ("arm64" if "arm" in mach else "amd64"))
    else:
        return
    log("[i] cloudflared sudah %d hari - mengunduh versi terbaru..."
        % int(umur // 86400))
    sementara = berkas + ".baru"
    try:
        unduh_url(url, sementara)          # v1.9: tahan sertifikat tak dikenal
        if os.path.getsize(sementara) < 5 * 1024 * 1024:
            raise ValueError("ukuran unduhan tidak wajar")
        if plat == "Linux":
            os.chmod(sementara, 0o755)
        os.replace(sementara, berkas)       # gagal bila exe sedang jalan
        log("[ok] cloudflared diperbarui ke versi terbaru.")
    except Exception as e:
        log("[!] Gagal menyegarkan cloudflared (%s); lanjut versi lama." % e)
        try:
            os.remove(sementara)
        except OSError:
            pass


def start_tunnel(port):
    global TUNNEL_PROC
    exe = find_cloudflared()
    if not exe:
        log("")
        log("[!] cloudflared belum terpasang (diperlukan untuk mode internet).")
        try:
            ans = input("    Unduh otomatis sekarang? (Y/n): ").strip().lower()
        except EOFError:
            ans = "y"
        if ans in ("", "y", "ya"):
            exe = download_cloudflared()
        if not exe:
            log("[i] Mode internet dibatalkan. Tetap bisa dipakai lewat Wi-Fi yang sama:")
            return None
    log("[i] Membuat tunnel internet via cloudflared...")
    try:
        proc = subprocess.Popen(
            [exe, "tunnel", "--url", "http://127.0.0.1:%d" % port,
             "--no-autoupdate", "--protocol", "http2"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace")
    except Exception as e:
        log("[X] Gagal menjalankan cloudflared: %s" % e)
        return None
    TUNNEL_PROC = proc
    found = {}
    siap = threading.Event()

    def _reader():
        try:
            for line in proc.stdout:
                if "url" not in found:
                    m = TUNNEL_URL_RE.search(line)
                    if m:
                        found["url"] = m.group(0)
                        continue
                low = line.lower()
                if "url" in found and "registered tunnel connection" in low:
                    siap.set()
                if "err" in low or "failed" in low or "unable" in low:
                    found.setdefault("err", line.strip()[:180])
        except Exception:
            pass
        siap.set()

    threading.Thread(target=_reader, daemon=True).start()
    siap.wait(25)
    url = found.get("url")
    if not url:
        log("[X] Tunnel gagal dibuat dalam 25 detik.")
        if found.get("err"):
            log("    " + found["err"])
        log("    Cek koneksi internet PC, lalu jalankan ulang program ini.")
        log("    Atau pakai mode lokal (Wi-Fi sama): python cek_pc.py")
        try:
            proc.kill()
        except Exception:
            pass
        return None
    return (proc, url)


def jaga_tunnel(port, proc):
    """Buat ulang tunnel bila cloudflared mati / gagal; alamat baru ikut dicatat."""
    global TUNNEL_URL
    jeda = 10
    while True:
        # shortcut: hanya mendeteksi proses cloudflared yang berhenti; kalau alamat
        # mati tapi prosesnya tetap hidup, pakai STOP lalu MULAI lagi.
        if proc:
            proc.wait()
            TUNNEL_URL = None
            log("[!] Tunnel terputus, membuat ulang...")
            jeda = 10
        time.sleep(jeda)
        tun = start_tunnel(port)
        if tun:
            proc, TUNNEL_URL = tun
            show_url(TUNNEL_URL, "ALAMAT INTERNET BARU")
        else:
            proc = None
            jeda = min(jeda * 2, 600)


def show_url(url, judul):
    log("")
    log("=" * 60)
    log("  " + judul)
    log("  " + url)
    log("=" * 60)
    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(url)
        qr.make(fit=True)
        qr.print_ascii(invert=True)
        log("  Kode QR juga tersimpan: " + QR_FILE)
        log("  Scan kode QR di atas dengan kamera iPhone untuk membuka.")
    except ImportError:
        log("  (opsional: python -m pip install qrcode  -> tampil kode QR)")
    except Exception:
        pass
    log("=" * 60)


# ==================================================================
#  HALAMAN WEB
# ==================================================================

PAGE_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0a0e14">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>Cek Kondisi PC</title>
<style>
:root{
  --bg:#0a0e14; --card:#121923; --card2:#0e141d; --line:#1e2a38;
  --txt:#e9eef5; --dim:#8b98a9;
  --green:#26e07f; --green2:rgba(38,224,127,.15);
  --blue:#43b5ff; --amber:#ffb454; --red:#ff5d5d;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--bg);color:var(--txt);
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,system-ui,sans-serif;
  -webkit-font-smoothing:antialiased}
body{padding:max(14px,env(safe-area-inset-top)) 14px max(24px,env(safe-area-inset-bottom));
  max-width:520px;margin:0 auto}
header{display:flex;justify-content:space-between;align-items:center;margin:4px 2px 14px}
h1{font-size:20px;font-weight:800;letter-spacing:.2px}
.dim{color:var(--dim);font-size:11.5px;margin-top:3px;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis;max-width:66vw}
.live{display:flex;align-items:center;gap:6px;font-size:11px;color:var(--green);
  background:var(--green2);padding:5px 10px;border-radius:999px;font-weight:800}
.dot{width:7px;height:7px;border-radius:50%;background:var(--green);animation:pulse 1.6s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.2}}
.offline{position:sticky;top:0;z-index:9;background:rgba(255,93,93,.14);color:#ffb3b3;
  border:1px solid rgba(255,93,93,.4);padding:9px 12px;border-radius:12px;
  font-size:12.5px;margin-bottom:12px}
.hidden{display:none}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;
  padding:14px 14px 12px;margin-bottom:12px}
.sec{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}
.sec h2{font-size:11.5px;text-transform:uppercase;letter-spacing:1.3px;color:var(--dim);font-weight:800}
.sec .note{font-size:10.5px;color:var(--dim);max-width:56vw;overflow:hidden;
  white-space:nowrap;text-overflow:ellipsis}
.row{display:flex;align-items:center;gap:12px}
.big{font-size:44px;font-weight:800;line-height:1;font-variant-numeric:tabular-nums;min-width:86px}
.big small{font-size:18px;font-weight:700;color:var(--dim)}
.bar{flex:1;height:9px;border-radius:99px;background:#0b1119;border:1px solid var(--line);overflow:hidden}
.bar i{display:block;height:100%;border-radius:99px;
  background:linear-gradient(90deg,#19c46a,var(--green));transition:width .6s}
.bar.b i{background:linear-gradient(90deg,#2a94d8,var(--blue))}
.card.warn .big{color:var(--amber)}
.card.crit .big{color:var(--red)}
.card.warn .bar i{background:linear-gradient(90deg,#d09142,var(--amber))}
.card.crit .bar i{background:linear-gradient(90deg,#d64d4d,var(--red))}
.bar i.warn{background:var(--amber)!important}
.bar i.crit{background:var(--red)!important}
.sub{font-size:12px;color:var(--dim);margin-top:8px}
.cores{display:grid;grid-template-columns:repeat(auto-fit,minmax(34px,1fr));gap:6px;margin-top:12px}
.core{background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:5px 4px 6px;text-align:center}
.core b{display:block;font-size:9.5px;color:var(--dim);font-weight:700;margin-bottom:4px}
.core .cb{height:4px;border-radius:99px;background:#0b1119;overflow:hidden}
.core .cb i{display:block;height:100%;background:var(--green)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:var(--card2);border:1px solid var(--line);border-radius:12px;padding:9px 13px;min-width:88px}
.chip b{display:block;font-size:20px;font-weight:800;font-variant-numeric:tabular-nums}
.chip span{font-size:10px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px}
.hint{font-size:11.5px;color:var(--dim);line-height:1.55}
.kv{display:flex;justify-content:space-between;gap:10px;font-size:13px;padding:7px 0;
  border-bottom:1px dashed rgba(30,42,56,.75)}
.kv:last-child{border-bottom:none}
.kv span{color:var(--dim)}
.kv b{font-weight:700;font-variant-numeric:tabular-nums;word-break:break-all;text-align:right}
.spd{display:flex;gap:8px;margin-top:10px}
.spd div{flex:1;background:var(--card2);border:1px solid var(--line);border-radius:12px;padding:9px 13px}
.spd b{display:block;font-size:16px;font-weight:800;font-variant-numeric:tabular-nums}
.spd span{font-size:10px;color:var(--dim);letter-spacing:.5px;text-transform:uppercase}
#chart{width:100%;height:190px;display:block}
.rng{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden}
.rng button{background:none;border:none;color:var(--dim);font-size:10.5px;
  font-weight:700;padding:4px 11px;cursor:pointer;font-family:inherit}
.rng button.on{background:var(--green2);color:var(--green)}
.legend{display:flex;gap:16px;font-size:11.5px;color:var(--dim);margin-top:8px}
.legend b{color:var(--txt);font-variant-numeric:tabular-nums}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px}
.drow{margin-bottom:10px}
.drow:last-child{margin-bottom:0}
.dtop{display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:5px}
.dtop b{font-weight:700}
.dtop span{color:var(--dim);font-variant-numeric:tabular-nums}
.dtop span.warn{color:var(--amber)}
.dtop span.crit{color:var(--red)}
.plist{display:flex;flex-direction:column;gap:6px}
.prow{display:flex;align-items:center;gap:10px;background:var(--card2);
  border:1px solid var(--line);border-radius:10px;padding:8px 11px}
.prow .nm{flex:1;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.prow b{font-size:12.5px;font-variant-numeric:tabular-nums;color:var(--green);
  min-width:54px;text-align:right;font-weight:700}
.prow span{font-size:11px;color:var(--dim);min-width:66px;text-align:right;font-variant-numeric:tabular-nums}
.foot{text-align:center;color:var(--dim);font-size:10.5px;margin:6px 0 4px}
</style>
</head>
<body>
<header>
  <div>
    <h1>Cek Kondisi PC</h1>
    <div id="sub" class="dim">memuat data...</div>
  </div>
  <div class="live"><span class="dot"></span>LIVE</div>
</header>

<div id="offline" class="offline hidden">Koneksi ke PC terputus. Mencoba lagi...</div>

<section class="card" id="card-cpu">
  <div class="sec"><h2>CPU</h2><span class="note" id="cpu-sub"></span></div>
  <div class="row">
    <div class="big"><span id="cpu-num">-</span><small>%</small></div>
    <div class="bar"><i id="cpu-bar" style="width:0%"></i></div>
  </div>
  <div class="cores" id="cores"></div>
</section>

<section class="card" id="card-ram">
  <div class="sec"><h2>RAM</h2><span class="note">memori</span></div>
  <div class="row">
    <div class="big"><span id="ram-num">-</span><small>%</small></div>
    <div class="bar b"><i id="ram-bar" style="width:0%"></i></div>
  </div>
  <div class="sub" id="ram-sub">-</div>
</section>

<section class="card">
  <div class="sec"><h2>Grafik CPU &amp; RAM</h2>
    <span class="rng">
      <button id="rg24" type="button" onclick="setRange('24')">24 jam</button><button id="rg60" type="button" onclick="setRange('60')">60 mnt</button>
    </span>
  </div>
  <canvas id="chart"></canvas>
  <div class="legend">
    <span><i style="background:var(--green)"></i>CPU <b id="lc">-</b></span>
    <span><i style="background:var(--blue)"></i>RAM <b id="lr">-</b></span>
  </div>
</section>

<section class="card">
  <div class="sec"><h2>Suhu</h2></div>
  <div class="chips" id="temps"></div>
</section>

<section class="card">
  <div class="sec"><h2>Penyimpanan</h2></div>
  <div id="disks"></div>
</section>

<section class="card">
  <div class="sec"><h2>Jaringan</h2></div>
  <div class="kv"><span>Nama PC</span><b id="host">-</b></div>
  <div class="kv"><span>IP Lokal</span><b id="ip">-</b></div>
  <div class="kv"><span>Lama Menyala</span><b id="uptime">-</b></div>
  <div class="kv"><span>Telegram</span><b id="tg">-</b></div>
  <div class="spd">
    <div><b id="down">-</b><span>Unduh</span></div>
    <div><b id="up">-</b><span>Unggah</span></div>
  </div>
</section>

<section class="card">
  <div class="sec"><h2>Proses Terberat</h2><span class="note">CPU / RAM</span></div>
  <div class="plist" id="plist"></div>
</section>

<section class="card">
  <div class="sec"><h2>Analisa 24 Jam</h2><span class="note" id="an-sub">mengumpulkan data...</span></div>
  <div class="sub" style="margin-bottom:6px">Terberat CPU (rata-rata saat aktif)</div>
  <div class="plist" id="ancpu"></div>
  <div class="sub" style="margin:10px 0 6px">Terbanyak RAM (rata-rata)</div>
  <div class="plist" id="anram"></div>
</section>

<p class="foot">Diperbarui otomatis tiap 2 detik</p>

<script>
var $=function(id){return document.getElementById(id)};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){
  return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function fmtSize(b){b=b||0;
  return b>=1073741824?(b/1073741824).toFixed(1)+' GB':(b/1048576).toFixed(0)+' MB';}
function fmtSpeed(v){v=v||0;
  return v>=1048576?(v/1048576).toFixed(1)+' MB/s':(v/1024).toFixed(0)+' KB/s';}
function fmtUp(s){s=Math.max(0,Math.floor(s||0));
  var d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);
  return d>0?d+' hari '+h+' jam':(h>0?h+' jam '+m+' mnt':m+' mnt');}
function cls(p){return p>=85?'crit':(p>=60?'warn':'');}

function render(s){
  $('sub').textContent=s.hostname+' - '+s.os;
  var c=s.cpu.percent;
  $('cpu-num').textContent=Math.round(c);
  $('cpu-bar').style.width=Math.min(100,c)+'%';
  $('card-cpu').className='card '+cls(c);
  var f=s.cpu.freq_mhz?(' - '+(s.cpu.freq_mhz/1000).toFixed(2)+' GHz'):'';
  $('cpu-sub').textContent=((s.cpu_name||'CPU')+f).slice(0,48);
  var hs='',i,v;
  for(i=0;i<s.cpu.per_core.length;i++){v=s.cpu.per_core[i];
    hs+='<div class="core"><b>'+(i+1)+'</b><div class="cb"><i style="width:'
      +Math.min(100,v)+'%;'+(v>=85?'background:var(--red)':(v>=60?'background:var(--amber)':''))
      +'"></i></div></div>';}
  $('cores').innerHTML=hs;
  var r=s.ram;
  $('ram-num').textContent=Math.round(r.percent);
  $('ram-bar').style.width=r.percent+'%';
  $('card-ram').className='card '+cls(r.percent);
  $('ram-sub').textContent=fmtSize(r.used)+' / '+fmtSize(r.total)+' dipakai - swap '
    +Math.round(r.swap_percent||0)+'%';
  if(s.temps&&s.temps.length){
    hs='';for(i=0;i<s.temps.length;i++){var t=s.temps[i];
      hs+='<div class="chip"><b>'+t.value.toFixed(0)+'&deg;C</b><span>'+esc(t.label)+'</span></div>';}
    $('temps').innerHTML=hs;
  }else{
    $('temps').innerHTML='<p class="hint">'+esc(s.temps_note||'Suhu tidak tersedia.')+'</p>';
  }
  hs='';for(i=0;i<s.disks.length;i++){var d=s.disks[i],cl2=cls(d.percent);
    hs+='<div class="drow"><div class="dtop"><b>'+esc(d.device)+'</b><span class="'+cl2+'">'
      +fmtSize(d.used)+' / '+fmtSize(d.total)+' ('+Math.round(d.percent)+'%)</span></div>'
      +'<div class="bar"><i class="'+cl2+'" style="width:'+d.percent+'%"></i></div></div>';}
  $('disks').innerHTML=hs||'<p class="hint">Tidak ada disk terbaca.</p>';
  $('host').textContent=s.hostname;
  $('ip').textContent=s.net.ip;
  $('uptime').textContent=fmtUp(s.uptime);
  $('tg').textContent=s.telegram||'-';
  $('down').textContent=fmtSpeed(s.net.down);
  $('up').textContent=fmtSpeed(s.net.up);
  hs='';for(i=0;i<s.processes.length;i++){var p=s.processes[i];
    hs+='<div class="prow"><div class="nm">'+esc(p.name)+'</div><b>'+(p.cpu||0)
      +'%</b><span>'+fmtSize(p.mem)+'</span></div>';}
  $('plist').innerHTML=hs||'<p class="hint">Memuat daftar proses...</p>';
  document.title='CPU '+Math.round(c)+'% - RAM '+Math.round(r.percent)+'%';
  $('lc').textContent=Math.round(c)+'%';
  $('lr').textContent=Math.round(r.percent)+'%';
}

var H={t:[],cpu:[],ram:[],t24:[],cpu24:[],ram24:[]};
// v1.7: pilihan rentang grafik - '24' (24 jam, titik per menit) atau
// '60' (60 menit, titik 5 detik). Pilihan terakhir diingat di HP.
var MODE='24';
try{if(localStorage.getItem('cekpc_rg')==='60')MODE='60'}catch(e){}
function setRange(m){MODE=m;try{localStorage.setItem('cekpc_rg',m)}catch(e){}
  var a=$('rg24'),b=$('rg60');
  if(a)a.className=MODE==='24'?'on':'';
  if(b)b.className=MODE==='60'?'on':'';
  draw();}
(function(){var a=$('rg24'),b=$('rg60');
  if(a)a.className=MODE==='24'?'on':'';
  if(b)b.className=MODE==='60'?'on':'';})();
function j(u){return fetch(u,{cache:'no-store'}).then(function(r){
  if(!r.ok)throw 0;return r.json();});}
function tick(){j('/api/stats').then(function(d){
  render(d);$('offline').classList.add('hidden');
}).catch(function(){$('offline').classList.remove('hidden');});}
function tickH(){j('/api/history').then(function(d){H=d;draw();}).catch(function(){});}

function draw(){
  var c=$('chart');
  try{
    var dpr=window.devicePixelRatio||1;
    var W=c.clientWidth,Hh=c.clientHeight||190;
    if(!W)return;
    c.width=Math.round(W*dpr);c.height=Math.round(Hh*dpr);
    var x=c.getContext('2d');
    x.setTransform(dpr,0,0,dpr,0,0);
    x.clearRect(0,0,W,Hh);
    var pl=34,pr=6,pt=8,pb=18,iw=W-pl-pr,ih=Hh-pt-pb;
    // v1.5: patokan waktu memakai jam PC (dikirim server lewat /api/history),
    // bukan jam HP, supaya grafik tetap benar walau jam kedua alat berbeda.
    // v1.7: dua rentang - 24 jam (MODE '24') atau 60 menit (MODE '60').
    var m24=MODE==='24';
    var now=H.now||Math.floor(Date.now()/1000);
    var t0=now-(m24?86400:3600)+60,t1=now+60;
    function X(t){return pl+(t-t0)/(t1-t0)*iw}
    function Y(v){return pt+ih-v/100*ih}
    x.font='10px -apple-system,system-ui,sans-serif';
    var v,i;
    for(i=0;i<5;i++){v=[0,25,50,75,100][i];
      x.strokeStyle='rgba(139,152,169,.16)';
      x.beginPath();x.moveTo(pl,Y(v)+.5);x.lineTo(W-pr,Y(v)+.5);x.stroke();
      x.fillStyle='#8b98a9';x.textAlign='right';x.fillText(''+v,pl-7,Y(v)+3);}
    x.textAlign='center';
    if(m24){
      for(i=0;i<7;i++){var jm=[24,20,16,12,8,4,0][i],tj=now-jm*3600,xj=X(tj);
        x.strokeStyle='rgba(139,152,169,.07)';
        x.beginPath();x.moveTo(xj+.5,pt);x.lineTo(xj+.5,pt+ih);x.stroke();
        x.fillStyle='#8b98a9';x.fillText(jm===0?'0j':'-'+jm+'j',xj,Hh-5);}
    }else{
      for(i=0;i<5;i++){var m=[60,45,30,15,0][i],t=now-m*60,xx=X(t);
        x.strokeStyle='rgba(139,152,169,.07)';
        x.beginPath();x.moveTo(xx+.5,pt);x.lineTo(xx+.5,pt+ih);x.stroke();
        x.fillStyle='#8b98a9';x.fillText(m===0?'0m':'-'+m+'m',xx,Hh-5);}
    }
    var t=m24?(H.t24||[]):(H.t||[]),cpu=m24?(H.cpu24||[]):(H.cpu||[]),
        ram=m24?(H.ram24||[]):(H.ram||[]);
    var n=Math.min(t.length,cpu.length,ram.length);
    if(n<t.length){t=t.slice(0,n);cpu=cpu.slice(0,n);ram=ram.slice(0,n);}
    if(!n){
      x.fillStyle='#8b98a9';x.textAlign='center';
      x.fillText('Mengumpulkan data, mohon tunggu...',W/2,pt+ih/2);return;}
    function path(arr){x.beginPath();
      for(var k=0;k<arr.length;k++){var px=X(t[k]),py=Y(Math.max(0,Math.min(100,arr[k])));
        if(k)x.lineTo(px,py);else x.moveTo(px,py);}}
    function fill(arr,col){if(arr.length<2)return;path(arr);
      x.lineTo(X(t[t.length-1]),pt+ih);x.lineTo(X(t[0]),pt+ih);x.closePath();
      var g=x.createLinearGradient(0,pt,0,pt+ih);
      g.addColorStop(0,col+'44');g.addColorStop(1,col+'00');
      x.fillStyle=g;x.fill();}
    function line(arr,col){if(!arr.length)return;path(arr);
      x.strokeStyle=col;x.lineWidth=2;x.lineJoin='round';x.lineCap='round';
      x.stroke();x.lineWidth=1;}
    fill(ram,'#43b5ff');fill(cpu,'#26e07f');
    line(ram,'#43b5ff');line(cpu,'#26e07f');
    if(t.length===1){x.fillStyle='#26e07f';
      x.beginPath();x.arc(X(t[0]),Y(cpu[0]),2.5,0,7);x.fill();}
    if(m24&&t.length>1&&t[t.length-1]-t[0]<7200){
      x.fillStyle='#8b98a9';x.textAlign='left';
      x.fillText('mengumpulkan data 24 jam...',pl+4,pt+12);}
  }catch(e){
    // v1.5: jangan gagal diam-diam - tampilkan masalahnya di kotak grafik
    try{
      var x2=c.getContext('2d');
      x2.setTransform(1,0,0,1,0,0);
      x2.clearRect(0,0,c.width,c.height);
      x2.fillStyle='#ff8f8f';x2.font='12px system-ui,sans-serif';
      x2.textAlign='left';
      x2.fillText('Grafik error: '+(e&&e.message?e.message:e),8,20);
    }catch(_){}
  }
}
function fmtGB(b){b=b||0;
  return b>=1073741824?(b/1073741824).toFixed(1)+' GB':(b/1048576).toFixed(0)+' MB';}
function tickA(){j('/api/analisa').then(function(d){
  if(!d||!d.jam){$('an-sub').textContent='mengumpulkan data...';return;}
  $('an-sub').textContent='data '+d.jam+' jam terakhir';
  var h='',i,r;
  for(i=0;i<d.cpu.length;i++){r=d.cpu[i];
    h+='<div class="prow"><div class="nm">'+esc(r.name)+'</div><b>'+r.avg+
      '%</b><span>puncak '+r.puncak+'%</span></div>';}
  $('ancpu').innerHTML=h||'<p class="hint">Belum ada data.</p>';
  h='';
  for(i=0;i<d.ram.length;i++){r=d.ram[i];
    h+='<div class="prow"><div class="nm">'+esc(r.name)+'</div><b>'+fmtGB(r.avg)+
      '</b><span>puncak '+fmtGB(r.puncak)+'</span></div>';}
  $('anram').innerHTML=h||'<p class="hint">Belum ada data.</p>';
}).catch(function(){});}

window.addEventListener('resize',draw);

setInterval(tick,2000);
setInterval(tickH,7000);
setInterval(tickA,60000);
tick();tickH();tickA();
</script>
</body>
</html>
"""

LOGIN_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0a0e14">
<title>Cek Kondisi PC - Masukkan PIN</title>
<style>
body{background:#0a0e14;color:#e9eef5;font-family:-apple-system,system-ui,sans-serif;
  display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}
.box{background:#121923;border:1px solid #1e2a38;border-radius:18px;padding:30px 26px;
  width:290px;text-align:center}
h1{font-size:18px;margin:0 0 6px}
p{color:#8b98a9;font-size:12.5px;margin:0 0 18px}
input{width:100%;box-sizing:border-box;padding:13px;border-radius:12px;
  border:1px solid #1e2a38;background:#0b1119;color:#e9eef5;font-size:20px;
  text-align:center;letter-spacing:8px;outline:none}
input:focus{border-color:#26e07f}
button{margin-top:12px;width:100%;padding:13px;border:none;border-radius:12px;
  background:linear-gradient(90deg,#19c46a,#26e07f);color:#052a17;font-weight:800;font-size:15px}
</style>
</head>
<body>
<div class="box">
<h1>Cek Kondisi PC</h1>
<p>Masukkan PIN untuk membuka dashboard</p>
<input id="p" type="password" inputmode="numeric" autocomplete="off" autofocus>
<button onclick="go()">Buka Dashboard</button>
</div>
<script>
function go(){var v=document.getElementById('p').value;
  if(v)window.location.href='/login?pin='+encodeURIComponent(v);}
document.getElementById('p').addEventListener('keydown',function(e){
  if(e.key==='Enter')go();});
</script>
</body>
</html>
"""


# ==================================================================
#  SERVER HTTP
# ==================================================================

def _pin_cookie_value():
    return hashlib.sha256(("cekpc-" + PIN).encode("utf-8")).hexdigest()[:32]


class Handler(BaseHTTPRequestHandler):
    server_version = "CekPC/" + __version__

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _ok(self):
        if not PIN:
            return True
        c = self.headers.get("Cookie", "") or ""
        return ("%s=%s" % (COOKIE_OK, _pin_cookie_value())) in c

    def do_GET(self):
        path, _, qs = self.path.partition("?")
        if path == "/login":
            pin = (parse_qs(qs).get("pin") or [""])[0]
            if PIN and pin == PIN:
                body = ('<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">'
                        '<meta http-equiv="refresh" content="0; url=/"><title>Berhasil</title>'
                        '</head><body style="background:#0a0e14;color:#e9eef5;'
                        'font-family:system-ui">PIN benar, membuka dashboard...</body></html>')
                self._send(200, body, extra=[
                    ("Set-Cookie", "%s=%s; Path=/; Max-Age=31536000; SameSite=Lax"
                     % (COOKIE_OK, _pin_cookie_value()))])
            else:
                body = ('<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">'
                        '<meta http-equiv="refresh" content="3; url=/"><title>PIN salah</title>'
                        '</head><body style="background:#0a0e14;color:#ff8f8f;'
                        'font-family:system-ui">PIN salah, kembali ke halaman PIN...</body></html>')
                self._send(403, body)
            return
        if path in ("/", "/index.html"):
            if not self._ok():
                self._send(200, LOGIN_HTML)
            else:
                self._send(200, PAGE_HTML)
            return
        if path == "/api/stats":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                self._send(200, json.dumps(MONITOR.snapshot()),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/analisa":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                self._send(200, json.dumps(analisa_ringkas(MONITOR.analisa, time.time())),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/history":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                self._send(200, json.dumps(MONITOR.history()),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/health":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        self._send(404, "404 tidak ditemukan", "text/plain; charset=utf-8")

    def log_message(self, *args):
        pass


# ==================================================================
#  LATAR BELAKANG (tanpa jendela CMD)
# ==================================================================

def adalah_cekpc(p):
    """True bila proses p menjalankan cek_pc.py (folder mana pun).

    v1.6: dipakai mengenali sisa proses Cek PC lama yang memegang port.
    """
    try:
        cmd = [os.path.normcase(a) for a in p.cmdline()]
    except (psutil.Error, OSError):
        return False
    return any(a == "cek_pc.py" or a.endswith(os.sep + "cek_pc.py") for a in cmd)


def cari_instance(semua_folder=False):
    """Proses cek_pc.py yang berjalan di latar belakang.

    semua_folder=False : hanya yang menjalankan file cek_pc.py di folder
                         ini (untuk MULAI/pembaruan - salinan Cek PC di
                         folder lain tidak diganggu).
    semua_folder=True  : cek_pc.py dari folder mana pun (untuk STOP dan
                         membersihkan sisa proses lama - v1.6).
    """
    aku = {os.getpid()} | {p.pid for p in psutil.Process().parents()}
    skrip = os.path.normcase(os.path.abspath(__file__))
    hasil = []
    for p in psutil.process_iter():
        try:
            if p.pid in aku:
                continue
            if semua_folder:
                if adalah_cekpc(p):
                    hasil.append(p)
            elif any(os.path.normcase(a) == skrip for a in p.cmdline()):
                hasil.append(p)
        except (psutil.Error, OSError):
            continue
    return hasil


def pemegang_port(port):
    """Proses yang sedang MENDENGAR di port itu; None bila tak diketahui."""
    try:
        for k in psutil.net_connections(kind="inet"):
            if (k.status == psutil.CONN_LISTEN and k.laddr
                    and k.laddr.port == port and k.pid):
                try:
                    return psutil.Process(k.pid)
                except psutil.Error:
                    return None
    except Exception:
        pass
    return None


def hentikan_proses(p):
    """Matikan proses beserta anak-anaknya (cloudflared ikut mati)."""
    daftar = [p]
    try:
        daftar += p.children(recursive=True)
    except psutil.Error:
        pass
    for q in daftar:
        try:
            q.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(daftar, timeout=5)


def stop_background():
    daftar = cari_instance(semua_folder=True)   # v1.6: folder mana pun
    if not daftar:
        log("[i] Cek PC tidak sedang berjalan di latar belakang.")
        return
    anak = []
    for p in daftar:
        try:
            anak += p.children(recursive=True)      # termasuk cloudflared
        except psutil.Error:
            pass
    for p in anak + daftar:
        try:
            p.kill()
        except psutil.Error:
            pass
    log("[i] Cek PC sudah dihentikan.")


def _baca(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def start_background(args):
    """Jalankan server tanpa jendela, tunggu alamatnya siap, lalu tampilkan."""
    if cari_instance():
        log("[i] Cek PC sudah berjalan di latar belakang.")
    else:
        if args.internet and not find_cloudflared():
            download_cloudflared()      # di sini supaya progresnya terlihat
        try:
            os.remove(ADDR_FILE)
        except OSError:
            pass
        cmd = [sys.executable, os.path.abspath(__file__), "--port", str(args.port),
               "--no-browser", "--latar"]
        if args.internet:
            cmd.append("--internet")
        if args.pin:
            cmd += ["--pin", args.pin]
        if args.telegram_token:
            cmd += ["--telegram-token", args.telegram_token]
        if args.telegram_chat_id:
            cmd += ["--telegram-chat-id", args.telegram_chat_id]
        # CREATE_NO_WINDOW: powershell & cloudflared ikut tidak memunculkan jendela
        opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
                else {"start_new_session": True})
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            proc = subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                                    stdout=f, stderr=subprocess.STDOUT, **opsi)
        log("[i] Menyalakan di latar belakang, tunggu sebentar...")
        for _ in range(60):
            time.sleep(1)
            if proc.poll() is not None:
                log("[X] Program gagal berjalan. Catatan terakhir (cek_pc.log):")
                log(_baca(LOG_FILE)[-1500:])
                sys.exit(1)
            isi = _baca(ADDR_FILE)
            if isi and (not args.internet or TUNNEL_URL_RE.search(isi)):
                break

    isi = _baca(ADDR_FILE)
    m = TUNNEL_URL_RE.search(isi)
    if m:
        show_url(m.group(0), "BUKA DARI IPHONE  (bisa dari mana saja)")
    elif not args.internet:
        # v1.6: port bisa berbeda dari yang diminta (pindah otomatis);
        # ambil port sebenarnya dari alamat_ip.txt tulisan instance baru
        m2 = re.search(r"Satu Wi-Fi\s*:\s*http://[\d.]+:(\d+)", isi)
        show_url("http://%s:%s" % (local_ip(), m2.group(1) if m2 else args.port),
                 "BUKA DARI IPHONE  (Wi-Fi yang sama dengan PC)")
    else:
        log("[!] Alamat internet belum tersedia. Program terus mencoba di latar")
        log("    belakang; alamatnya akan muncul di alamat_ip.txt (rincian: cek_pc.log).")
    log(isi)
    token, chat = gabung_telegram(args)
    if token and chat:
        log("[i] Notifikasi Telegram aktif (chat %s)." % chat)
    else:
        log("[i] Notifikasi Telegram belum aktif. Isi config_telegram.txt -")
        log("    v1.8: tanpa restart, begitu disimpan langsung aktif sendiri")
        log("    (caranya di PANDUAN.txt).")
    # v1.4: browser di PC tidak lagi dibuka otomatis - dashboard
    # ditujukan dibuka dari HP/iPhone, bukan di PC sendiri.


# ==================================================================
#  MAIN
# ==================================================================

class Server(ThreadingHTTPServer):
    # Di Windows SO_REUSEADDR membiarkan dua program memakai port yang sama.
    allow_reuse_address = not IS_WINDOWS


class ServerPaksa(Server):
    """Server dengan SO_REUSEADDR - hanya untuk pemulihan port (v1.6).

    Dipakai ikat_port SATU-SAATUNYA setelah dipastikan tidak ada yang
    mendengarkan di port itu, supaya port yang cuma tertahan bekas
    koneksi lama (TIME_WAIT) tetap bisa dipakai kembali.
    """
    allow_reuse_address = True


def ikat_port(args):
    """v1.6: pasang server di port; bila sibuk, pulihkan otomatis.

    Dulu program langsung gagal menyala begitu portnya sibuk. Kini:
      1. bila pemegang portnya sisa Cek PC lama, ia dihentikan dulu;
      2. bila tidak ada yang mendengarkan di port itu (hanya bekas
         TIME_WAIT), port tetap dipakai lewat SO_REUSEADDR;
      3. bila benar-benar dipakai program lain, otomatis pindah ke
         port berikutnya yang bebas (maksimal +20).
    args.port diperbarui bila pindah, sehingga alamat yang ditulis ke
    alamat_ip.txt dan dikirim ke Telegram tetap benar.
    Kembalikan objek Server, atau None bila dua puluh port berturut-
    turut semuanya sibuk.
    """
    def coba(reuse=False):
        kelas = ServerPaksa if reuse else Server
        return kelas(("0.0.0.0", args.port), Handler)

    try:
        return coba()                               # kondisi normal
    except OSError:
        pass
    pemegang = pemegang_port(args.port)
    if pemegang and adalah_cekpc(pemegang):
        log("[i] Sisa Cek PC lama masih memegang port %d (PID %d)."
            % (args.port, pemegang.pid))
        log("    Dihentikan dulu supaya yang baru bisa menyala...")
        hentikan_proses(pemegang)
        for _ in range(10):                         # tunggu maks. 10 detik
            time.sleep(1)
            try:
                return coba()
            except OSError:
                if pemegang_port(args.port) is None:
                    try:
                        return coba(reuse=True)     # tinggal bekas TIME_WAIT
                    except OSError:
                        pass
        pemegang = pemegang_port(args.port)
    if pemegang is None:
        # tak ada yang mendengar: hampir pasti bekas TIME_WAIT - aman dipaksa
        try:
            return coba(reuse=True)
        except OSError:
            pass
    else:
        try:
            log("[!] Port %d dipakai program lain: %s (PID %d)."
                % (args.port, pemegang.name(), pemegang.pid))
        except psutil.Error:
            log("[!] Port %d dipakai program lain." % args.port)
    port_minta = args.port
    for args.port in range(port_minta + 1, port_minta + 21):
        try:
            httpd = coba()
        except OSError:
            continue
        log("[i] Otomatis pindah ke port %d - tidak perlu diutak-atik lagi." % args.port)
        return httpd
    args.port = port_minta
    log("[X] Port %d sampai %d semuanya sibuk." % (port_minta, port_minta + 20))
    log("    Hentikan program lain yang memakai port itu, atau nyalakan")
    log("    dengan port pilihan sendiri, contoh:  python cek_pc.py --port 9000")
    return None


def main():
    global MONITOR, PIN, PORT, TUNNEL_URL, LATAR
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(
        prog="cek_pc.py",
        description="Pantau kondisi PC (CPU, RAM, disk, suhu, jaringan, proses) dari browser iPhone/HP.",
        epilog="contoh: python cek_pc.py --internet --port 8000 --pin 123456")
    ap.add_argument("--port", type=int, default=8000, help="port server (default: 8000)")
    ap.add_argument("--internet", action="store_true",
                    help="akses dari mana saja lewat tunnel Cloudflare (butuh cloudflared)")
    ap.add_argument("--pin", metavar="KODE", help="lindungi dashboard dengan PIN (opsional)")
    ap.add_argument("--no-browser", action="store_true",
                    help="tidak berpengaruh lagi: sejak v1.4 browser tidak "
                         "dibuka otomatis (dipertahankan agar perintah lama tetap sah)")
    ap.add_argument("--background", action="store_true",
                    help="jalankan tanpa jendela; jendela ini boleh ditutup")
    ap.add_argument("--stop", action="store_true",
                    help="hentikan yang berjalan di latar belakang")
    ap.add_argument("--setup-suhu", action="store_true",
                    help="pasang & jalankan LibreHardwareMonitor untuk sensor suhu")
    ap.add_argument("--update", action="store_true",
                    help="periksa & pasang versi terbaru dari GitHub sekarang")
    ap.add_argument("--cek-github", action="store_true",
                    help="periksa hubungan ke repo pembaruan & token, lalu keluar")
    ap.add_argument("--telegram-token", metavar="TOKEN",
                    help="token bot Telegram (menimpa config_telegram.txt)")
    ap.add_argument("--telegram-chat-id", metavar="ID",
                    help="ID chat Telegram tujuan (menimpa config_telegram.txt)")
    ap.add_argument("--telegram-test", action="store_true",
                    help="kirim pesan percobaan ke Telegram lalu keluar")
    ap.add_argument("--telegram-dengar", metavar="TOKEN",
                    help="tunggu pesan masuk ke bot untuk mengetahui chat_id Anda")
    ap.add_argument("--latar", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--menunggu-restart", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    GH["token"] = baca_config_github().get("token", "")     # v1.5
    if args.stop:
        return stop_background()
    if args.setup_suhu:
        return 0 if setup_suhu() else 1
    if args.telegram_dengar:
        return telegram_dengar(args.telegram_dengar.strip())
    token, chat = gabung_telegram(args)
    TG["token"], TG["chat"] = token, chat
    TG["on"] = bool(token and chat)
    TG["dari_cli"] = bool(getattr(args, "telegram_token", None)
                          or getattr(args, "telegram_chat_id", None))
    # v1.8: ingat isi config_telegram.txt yang barusan dibaca; bila nanti
    # file itu diubah (mis. token baru diisi), muat_ulang_telegram()
    # langsung menerapkannya tanpa perlu restart.
    global TG_MTIME
    try:
        TG_MTIME = os.stat(TELEGRAM_FILE).st_mtime
    except OSError:
        TG_MTIME = None
    if args.telegram_test:
        return telegram_test()
    if args.cek_github:
        return cek_github()
    if args.update:
        return jalankan_update_manual()
    if args.background:
        return start_background(args)
    if args.pin:
        PIN = args.pin.strip()
    LATAR = bool(args.latar)

    # v1.6: port sibuk tidak lagi membuat program gagal menyala -
    # sisa Cek PC lama dihentikan, dan bila perlu pindah port otomatis.
    port_minta = args.port
    if args.menunggu_restart:
        httpd = None
        for _ in range(45):        # instance lama sedang mati; tunggu portnya lepas
            try:
                httpd = Server(("0.0.0.0", args.port), Handler)
                break
            except OSError:
                time.sleep(1)
        if httpd is None:
            log("[!] Port %d belum lepas juga - memulihkan..." % args.port)
            httpd = ikat_port(args)
    else:
        httpd = ikat_port(args)
    if httpd is None:
        sys.exit(1)                # penjelasannya sudah ditulis ikat_port
    PORT = args.port               # bisa berbeda dari port_minta (pindah otomatis)
    if args.port != port_minta:
        log("[i] Dashboard memakai port %d. Alamat terbaru selalu ada di" % args.port)
        log("    alamat_ip.txt dan dikirim ke Telegram.")

    simpan_args(args.port)
    MONITOR = Monitor()
    MONITOR.start()
    for _ in range(80):
        if MONITOR.state:
            break
        time.sleep(0.1)
    st = MONITOR.state or {}

    ip = local_ip()
    log("")
    log("=" * 60)
    log("  CEK KONDISI PC  - dashboard sudah berjalan   (v%s)" % __version__)
    log("=" * 60)
    log("  Nama PC    : %s" % st.get("hostname", "-"))
    log("  Sistem     : %s" % st.get("os", "-"))
    log("  CPU        : %s" % (st.get("cpu_name") or "-"))
    log("  IP Lokal   : %s" % ip)
    log("  Di PC ini  : http://localhost:%d" % args.port)
    log("  Satu Wi-Fi : http://%s:%d" % (ip, args.port))
    if PIN:
        log("  PIN aktif  : %s" % PIN)
    if TG["on"]:
        log("  Telegram   : aktif (chat %s)" % TG["chat"])
    log("  Pembaruan  : github.com/%s/%s (utama) + %s (cadangan)"
        % (REPO_OWNER, REPO_NAME, REPO_CADANGAN))
    if not GH["token"]:
        log("               repo utama privat: token belum diisi di")
        log("               config_github.txt (caranya: PANDUAN.txt)")
    log("  Analisa    : beban per aplikasi, 24 jam terakhir")
    log("=" * 60)

    # v1.8: pesan "program aktif" + alamat kini dikirim oleh telegram_loop
    # (thread khusus): PC yang internetnya lambat tidak pernah membuat
    # dashboard menunggu, dan pesan yang gagal terus dicoba ulang tiap
    # 30 detik sampai benar-benar terkirim. Bila token/chat_id diisi
    # SETELAH program menyala pun langsung aktif tanpa restart.
    if TG["on"]:
        TG["siap"] = True

    if args.internet:
        segarkan_cloudflared()               # v1.4: ganti binary tua dulu
        tun = start_tunnel(args.port)
        if tun:
            TUNNEL_URL = tun[1]
            show_url(TUNNEL_URL, "BUKA DARI IPHONE  (bisa dari mana saja)")
        if find_cloudflared():
            threading.Thread(target=jaga_tunnel, daemon=True,
                             args=(args.port, tun[0] if tun else None)).start()
    else:
        show_url("http://%s:%d" % (ip, args.port),
                 "BUKA DARI IPHONE  (Wi-Fi yang sama dengan PC)")

    # v1.2: periksa pembaruan dari GitHub secara berkala
    threading.Thread(target=update_loop, daemon=True).start()

    # v1.8: pengirim Telegram + pembaca ulang config + laporan harian
    threading.Thread(target=telegram_loop, daemon=True).start()

    # v1.4: browser di PC tidak lagi dibuka otomatis saat dinyalakan /
    # dijalankan ulang setelah pembaruan - dashboard ini dipakai dari HP.

    log("")
    log("  Tekan Ctrl+C untuk berhenti.")
    log("")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("")
        log("[i] Program dihentikan. Sampai jumpa!")
    finally:
        try:
            httpd.server_close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
