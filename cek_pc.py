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

BARU DI VERSI 1.14.1 (versi baru di repo kini SELALU terdeteksi)
----------------------------------------------------------------------
  - PEMBARUAN BARU TIDAK TERDETEKSI - DIPERBAIKI. Penyebabnya ada
    dua: (1) pemeriksaan version.txt bisa mendapat salinan LAMA dari
    singgahan CDN (raw GitHub menyimpan salinan +-5 menit, CDN jsdelivr
    jauh lebih lama), dan (2) PC yang jaringannya tidak bisa mencapai
    raw GitHub (diblokir kantor/ISP) hanya melihat repo cadangan CPU
    yang versinya tertinggal - versi terbaru tidak pernah terlihat.
    Sekarang: pemeriksaan versi SELALU meminta salinan segar (alamat
    diberi penanda unik sehingga singgahan dilompati), berkas program
    yang diunduh saat memperbarui juga selalu segar, dan ditambah
    sumber cadangan baru: CDN jsdelivr untuk repo UTAMA - jadi PC yang
    hanya bisa mencapai jsdelivr pun tetap melihat versi terbaru.
    (Sumber repo CPU tetap ada, tapi paling akhir karena bisa
    tertinggal versinya.)

BARU DI VERSI 1.14.0 (aplikasi terberat LIVE + kartu agen diperbaiki)
----------------------------------------------------------------------
  - KOTAK "APLIKASI TERBERAT" KINI BENAR-BENAR LANGSUNG (LIVE) DAN PER
    APLIKASI. Dulu daftar ini per PROSES: chrome.exe bisa muncul 5-6
    baris dengan angka kecil-kecil sehingga tampak seperti daftar beku
    / riwayat yang tidak berubah. Sekarang satu baris per APLIKASI -
    semua prosesnya dijumlah (chrome (5) artinya 5 proses), angka CPU
    adalah persen dari TOTAL PC (sama seperti Task Manager), dan di
    pojok kartu tertulis jam pembaruannya ("langsung 14:03:07")
    supaya jelas datanya hidup, diperbarui tiap 2 detik. Kartu
    rata-rata di bawahnya diberi judul "Riwayat 24 Jam" dan angkanya
    kini juga persen dari total PC.
  - KARTU "AGEN ANALISIS" DAN "AGEN PERBAIKAN" AKHIRNYA TAMPIL.
    Kedua agen pintar v1.13.0 ternyata tidak pernah terlihat di
    dashboard: bagian HTML kartunya tidak pernah dibuat dan data
    analisisnya tidak pernah digambar. Sekarang keduanya tampil dan
    diperbarui otomatis (analisa tiap 5 menit, perbaikan tiap 30
    detik).
  - PEMBARUAN v1.13.0 YANG MACET DIBEBASKAN. Sistem pembaruan v1.13.0
    ternyata tidak pernah bisa menyelesaikan pemasangannya sendiri
    (penanda pasangan cek_pc_b.py tidak pernah naik ke 1.13.0),
    sehingga PC yang sudah mengambilnya terjebak mencoba berulang
    tiap 6 jam. Sekarang program utuh diterbitkan langsung sebagai
    pasangan seumur (cek_pc.py + cek_pc_b.py v1.14.0) - pembaruan
    dari versi apa pun (v1.9 s.d. v1.13.0) kembali lancar tanpa
    pasang ulang manual.

BARU DI VERSI 1.13.0 (dua agen pintar: perbaikan otomatis & analisis sebab)
----------------------------------------------------------------------
  - AGEN PERBAIKAN: PC KRITIS DIPERBAIKI SENDIRI. Saat komponen PC
    masuk taraf KRITIS (RAM >= 92%, CPU >= 95%, suhu >= 85 derajat,
    disk nyaris penuh), agen ini turun tangan bertahap dan aman:
    memangkas memori proses terberat TANPA menutupnya (Windows),
    menurunkan prioritas program penyebab beban, membersihkan file
    sementara berumur > 7 hari saat disk nyaris penuh, dan sebagai
    pilihan terakhir menutup program penyebabnya - hanya setelah
    keadaan kritis bertahan beberapa menit, hanya untuk program
    pengguna (proses sistem Windows, program pemantau ini, sensor
    suhu, dan antivirus tidak pernah disentuh). Setiap tindakan
    dicatat di dashboard dan dikabarkan ke Telegram. Pengaturannya
    ada di config_perbaikan.txt (bisa dimatikan: aktif=off; mode
    menutup program juga bisa dimatikan terpisah: tutup_program=off).
  - AGEN ANALISIS: KENAPA PROGRAM TERBERAT JADI SEBERAT ITU. Dari
    data 24 jam, agen ini mengambil SATU program terberat CPU dan
    SATU program terbanyak RAM lalu mendiagnosis sebabnya: bekerja
    tanpa henti sepanjang hari, beban yang datang terjadwal pada
    jam tertentu (pembaruan/pemindaian), ledakan sesaat lalu tenya,
    kebocoran memori (RAM naik terus tanpa kembali), banyak proses
    sekaligus (satu per tab/pekerjaan), dan berapa persen beban
    seluruh PC yang disumbangkannya - lengkap dengan saran
    penanganannya. Hasilnya tampil di kartu "Agen Analisis"
    dashboard, ikut dalam laporan harian Telegram jam 20:00, dan
    tersimpan di laporan_24jam.txt.

BARU DI VERSI 1.12.2 (kartu Kesehatan Komponen tidak pernah hilang lagi)
----------------------------------------------------------------------
  - PENYEBAB "FITUR KESEHATAN TIDAK ADA" DI PC TERTENTU DITEMUKAN.
    Pada sebagian PC (biasanya yang mengunduh pembaruan lewat CDN,
    bukan repo utama), pasangan berkas program bisa tidak seumur:
    cek_pc.py sudah v1.12.1 tapi cek_pc_b.py (yang menggambar
    dashboard) masih versi lama - versi tertera v1.12.1 namun
    kartu Kesehatan Komponen tidak muncul. Bukan salah edisi
    Windows-nya; pasangan berkasnya yang tidak seragam.
  - PEMBARUAN KINI MEMERIKSA PASANGAN BERKAS. Sebelum dipasang,
    cek_pc.py dan cek_pc_b.py dari repo dicek usianya seumur;
    bila tidak (mis. cache CDN masih basi), sumber lain dicoba
    otomatis - dan bila tetap tidak seragam pembaruan ditunda,
    tidak pernah dipasang setengah.
  - PASANGAN SALAH DIPULIHKAN SENDIRI SAAT MENYALA. Setiap kali
    program berjalan, usia cek_pc_b.py dibandingkan dengan
    cek_pc.py; bila lebih tua, pasangan yang benar diunduh ulang
    otomatis - kartu Kesehatan Komponen kembali tanpa pasang
    ulang manual.
  - HALAMAN DASHBOARD MEMUAT ULANG SENDIRI. Tab HP yang terbuka
    sejak lama kini tahu usianya sendiri; begitu program di PC
    diperbarui, halaman menyegarkan dirinya sekali - tidak perlu
    menutup dan membuka tab lagi.

BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)
----------------------------------------------------------------------
  - KOTAK SUHU DI DASHBOARD KINI BERWARNA. Tampilan tetap ringkas
  (nama sensor + angka) tapi angkanya diberi warna: HIJAU = normal
  (di bawah 70 derajat), ORANYE = mulai panas (70-85), MERAH =
  kepanasan (di atas 85) - sekali lirik langsung ketahuan sensor
  mana yang perlu diperhatikan.
  - SUHU DI TELEGRAM JUGA BERWARNA. Laporan harian 24 jam kini membawa
  deretan suhu tiap sensor lengkap dengan penanda warnanya, dan siaga
  kesehatan kritis ikut menandai suhu yang kepanasan.
  - VERSI PROGRAM KELIHATAN DI DASHBOARD. Bagian bawah halaman kini
  menuliskan versi yang sedang berjalan, jadi mudah memastikan HP
  membuka halaman versi terbaru (bila tertulis versi lama, cukup muat
  ulang halamannya).

BARU DI VERSI 1.12 (kesehatan seluruh komponen PC - untuk PC 24 jam)
----------------------------------------------------------------------
  - KARTU "KESEHATAN KOMPONEN" DI DASHBOARD. PC yang menyala 24 jam
  butuh lebih dari sekadar angka beban: kini ada satu kartu yang
  meringkas kesehatan SEMUA komponen - CPU, RAM, kapasitas
  penyimpanan, kesehatan disk fisik (SMART), suhu, GPU, baterai,
  jaringan (termasuk sambungan internet), dan lama menyala - tiap
  komponen berstatus titik hijau/kuning/merah plus satu kesimpulan
  besar SEHAT / WASPADA / KRITIS di atasnya. Diperiksa ulang
  otomatis tiap 1 menit oleh thread sendiri, jadi dashboard tetap
  ringan seperti biasa.
  - SIAGA TELEGRAM BILA ADA KOMPONEN KRITIS. Disk yang mulai rusak,
  suhu yang menahun, RAM yang penuh, atau jaringan yang putus
  langsung dikabarkan ke bot Telegram (diingatkan ulang paling
  cepat 1 jam sekali selama masih kritis, dan sekali lagi ketika
  semua komponen pulih) - PC 24 jam tidak perlu diintip terus
  menerus untuk tahu ada masalah.
  - LAPORAN HARIAN MEMBAWA KESEHATAN. Ringkasan 24 jam yang dikirim
  ke Telegram tiap malam (jam 20:00) kini ditambah satu baris
  kesimpulan kesehatan komponen saat laporan dibuat.

BARU DI VERSI 1.11.1 (pesan jelas saat instalasi Python di PC rusak)
----------------------------------------------------------------------
  - TRACEBACK MENTAH "DLL load failed while importing select" TIDAK LAGI
  MUNCUL SAAT PROGRAM DINYALAKAN. Pesan itu sebenarnya tanda
  instalasi Python di PC itu yang rusak (misalnya berkas dua versi
  Python tercampur di satu folder, atau Python 32-bit dipasang di
  Windows 64-bit), bukan kesalahan program Cek PC - dan program
  tidak bisa memperbaikinya sendiri. Sekarang bila itu terjadi,
  program berhenti dengan pesan yang menjelaskan apa yang terjadi
  dan cara memasang ulang Python dengan benar, bukan traceback
  mentah yang menakutkan.

BARU DI VERSI 1.11 (fitur LAN pusat/anak dihapus kembali)
----------------------------------------------------------------------
  - FITUR LAN PUSAT/ANAK (v1.10) DICABUT SELURUHNYA. Pemantauan PC
  tanpa internet lewat pusat di LAN, pemilih PC di dashboard,
  perintah /pc di bot, server pembaruan LAN, siaran UDP, PERAN.txt,
  dan IZIN_FIREWALL_LAN.bat dihapus dari program. Tiap PC kembali
  berdiri sendiri: laporan langsung ke bot Telegram dan pembaruan
  langsung dari GitHub (PC harus punya internet).
  - Sisa berkas lama boleh dihapus dari folder program: PERAN.txt,
  lan_status_anak.json, dan IZIN_FIREWALL_LAN.bat (tidak dipakai lagi).

BARU DI VERSI 1.10 (LHM dari folder lain tidak lagi membuat crash; fitur LAN-nya dihapus di v1.11)
----------------------------------------------------------------------
  - LHM DARI FOLDER LAIN TIDAK LAGI MEMBUAT CRASH. Bila
  LibreHardwareMonitor sedang berjalan dari folder lain sementara
  foldernya belum ada di folder program, MULAI_CEK_PC.bat dulu
  berhenti total dengan error FileNotFoundError - kini file sensor
  disiapkan dulu, LHM lama dihentikan bila bisa (bila tidak, port
  sensor otomatis pindah), lalu instance baru dinyalakan.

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
  halaman unduhnya dibuka otomatis saat MULAI dijalankan.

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
  tetap benar walau jam HP dan jam PC berbeda; dan bila terjadi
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

# v1.11.1: bila instalasi Python di PC rusak (misalnya berkas dua versi
# Python tercampur, atau Python 32-bit di Windows 64-bit), impor ini
# gagal dengan "DLL load failed while importing select" - dulu program
# mati dengan traceback mentah. Sekarang dijelaskan dengan kata-kata
# yang jelas apa yang terjadi dan cara memperbaikinya; program memang
# tidak bisa berjalan sampai Python-nya diperbaiki.
try:
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
except ImportError as _e:
    print("[X] Bagian inti Python gagal dimuat: %s" % _e)
    print("    Ini bukan kesalahan program Cek PC. Tanda seperti ini")
    print("    berarti instalasi Python di PC ini rusak - biasanya")
    print("    berkas dua versi Python tercampur di satu folder, atau")
    print("    Python 32-bit dipasang di Windows 64-bit. Program tidak")
    print("    bisa berjalan sampai instalasi Python diperbaiki.")
    print("")
    print("    Cara memperbaiki:")
    print("      1. Unduh instalasi Python terbaru dari www.python.org")
    print("         (pilih installer Windows 64-bit bila Windows Anda")
    print("         64-bit).")
    print("      2. Jalankan installernya; bila ada pilihan Repair pilih")
    print("         itu. Bila tidak ada, lepaskan Python lama lewat")
    print("         Settings > Apps, lalu pasang yang baru.")
    print("      3. Setelah selesai, pasang lagi modulnya:")
    print("             python -m pip install psutil")
    print("      4. Jalankan lagi MULAI_CEK_PC.bat.")
    sys.exit(1)

from urllib.parse import parse_qs, urlencode

try:
    import psutil
except ImportError:
    print("Modul 'psutil' belum terpasang.")
    print("Jalankan perintah berikut, lalu coba lagi:")
    print("    python -m pip install psutil")
    sys.exit(1)

__version__ = "1.14.1"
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

# v1.12: pemeriksaan kesehatan seluruh komponen PC (kartu "Kesehatan
# Komponen" di dashboard) - dikumpulkan tiap 1 menit di thread sendiri.
SEHAT_INTERVAL = 60.0
SEHAT_SEMBUH_JEDA = 3600.0        # jeda ulang siaga Telegram komponen kritis

# v1.13: AGEN PERBAIKAN - memperbaiki PC sendiri saat kritis
PERBAIKAN_FILE = os.path.join(BASE_DIR, "config_perbaikan.txt")
PERBAIKAN_INTERVAL = 60.0          # agen memeriksa keadaan tiap 1 menit
PERBAIKAN_JEDA_AKSI = 300.0        # jeda minimal antar tindakan (5 menit)
PERBAIKAN_BUKTI = 3                # x kritis berturut-turut sebelum menutup program
PERBAIKAN_TUTUP_JEDA = 3600.0      # jeda menutup ulang program bernama sama (1 jam)
PERBAIKAN_TUTUP_MAKS = 8           # batas menutup program per hari
PERBAIKAN_TEMP_UMUR = 7 * 86400    # file sementara lebih tua dari ini boleh dihapus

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
      "sehat_t": 0.0, "sehat_pulih": True,     # v1.12: siaga kesehatan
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
#   4. Salin token (berawalan ghp_) ke barisan di bawah, lalu simpan.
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
    ok = False
    if TG["on"]:
        if not TG["kunci"].acquire(blocking=False):
            return False            # masih ada yang sedang dikirim
        try:
            ok = _kirim_telegram(teks)
        finally:
            TG["kunci"].release()
    return ok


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


def telegram_siaga_kesehatan():
    """v1.12: kabari bot bila ada komponen PC yang KRITIS.

    Untuk PC yang menyala 24 jam: disk yang mulai rusak, suhu yang
    menahun, atau jaringan yang putus langsung dikirim ke Telegram.
    Selama masih kritis, pengingat diulang paling cepat 1 jam sekali
    (tidak membanjiri chat); saat semua komponen pulih, kabar
    "kembali sehat" dikirim sekali.
    """
    if MONITOR is None:
        return
    kh = MONITOR.kesehatan or {}
    if not kh.get("komponen"):
        return
    kritis = [k for k in kh["komponen"] if k["status"] == "crit"]
    if kritis:
        if time.time() - TG["sehat_t"] < SEHAT_SEMBUH_JEDA:
            return
        baris = ["[CekPC] KESEHATAN PC: KRITIS"]
        for k in kritis[:6]:
            teks_k = k["teks"]
            if k["nama"] == "Suhu":   # v1.12.1: suhu diberi tanda merah
                teks_k = SUHU_EMOJI["crit"] + " " + teks_k
            baris.append("  - %s: %s (%s)" % (k["nama"], teks_k,
                                              k["catatan"] or "-"))
        baris.append("Segera periksa PC ini.")
        if kirim_telegram("\n".join(baris)):
            TG["sehat_t"] = time.time()
            TG["sehat_pulih"] = False
    elif (kh.get("status") == "ok" and TG["sehat_t"]
          and not TG["sehat_pulih"]):
        if kirim_telegram("[CekPC] Kesehatan PC kembali SEHAT."):
            TG["sehat_pulih"] = True


def telegram_loop():
    """Thread pengirim Telegram: muat ulang config + kirim sampai terkirim."""
    while True:
        try:
            muat_ulang_telegram()
            telegram_kirim_pesanan()
            telegram_siaga_kesehatan()          # v1.12: siaga komponen kritis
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
            elif getattr(e, "code", None) == 409:
                # bot yang sama sedang didengarkan proses lain (mis. perintah
                # --telegram-dengar yang masih berjalan di PC lain/layar lain)
                log("")
                log("[X] Bot ini sedang didengarkan proses lain (mis. perintah")
                log("    --telegram-dengar yang masih berjalan). Hentikan proses")
                log("    itu dulu, lalu jalankan perintah ini lagi.")
                return 1
            else:
                log("[!] %s (mencoba lagi)" % e)
                time.sleep(5)


# ==================================================================
#  PEMBARUAN OTOMATIS DARI GITHUB
# ==================================================================

def url_file(nama, segarkan=False):
    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik).

    v1.12.2: segarkan=True menambah penanda unik pada alamat CDN -
    cache CDN per berkas bisa basi (satu berkas segar, berkas lain
    masih versi lama), itulah asal pasangan berkas tidak seumur.
    v1.14.1: ditambah sumber CDN jsdelivr untuk repo UTAMA - PC yang
    jaringannya hanya bisa mencapai jsdelivr (raw GitHub diblokir
    kantor/ISP) tetap melihat versi terbaru. Sumber repo cadangan
    diletakkan paling akhir karena isi repo itu bisa tertinggal
    versinya, jadi hanya dipakai bila semua di atasnya gagal.
    """
    alamat = [
        "https://raw.githubusercontent.com/%s/%s/%s/%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://raw.githubusercontent.com/%s/%s/%s/%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),
        ]
    alamat += [
        "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama,
           "?segarkan=%d" % int(time.time()) if segarkan else ""),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama,
               "?segarkan=%d" % int(time.time()) if segarkan else ""),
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


def ambil_dari_repo(nama, timeout=15.0, segarkan=False):
    """Baca file dari repo utama; bila gagal, dari repo cadangan.

    v1.14.1: segarkan=True kini juga membebaskan alamat raw GitHub dari
    singgahan CDN-nya (raw juga menyimpan salinan +-5 menit, dan di
    sebagian jaringan bisa jauh lebih lama) - dipakai khusus untuk
    PEMERIKSAAN VERSI supaya version.txt yang baru terbit langsung
    terlihat, bukan menunggu singgahan basi.
    """
    global _sumber_terakhir
    for url in url_file(nama, segarkan):
        if segarkan and "?" not in url:
            url += "?segarkan=%d" % int(time.time())
        try:
            isi = ambil_teks(url, timeout)
        except urllib.error.HTTPError as e:
            if (e.code in (401, 403, 404) and not GH["token"]
                    and ("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in url):
                _hint_repo_privat()     # kemungkinan besar privat tanpa token
            continue
        except Exception:
            continue
        _sumber_terakhir = url.split("?")[0]
        return isi
    return None


def versi_tuple(v):
    """Ubah '1.10' menjadi (1,10) supaya pembandingan versi benar."""
    try:
        angka = re.findall(r"\d+", str(v))
        return tuple(int(x) for x in angka[:3])
    except Exception:
        return (0,)


def versi_b_dari_kode(kode):
    """v1.12.2: baca penanda usia CEK_PC_B_VERSI dari isi cek_pc_b.py.

    Berkas cek_pc_b.py sebelum v1.12.2 tidak punya penanda ini,
    sehingga mengembalikan '' - dianggap lebih tua dari versi apa
    pun, tepat untuk mendeteksi pasangan berkas tidak seumur.
    """
    m = re.search(r'^CEK_PC_B_VERSI\s*=\s*["\']([^"\']+)', kode or "", re.M)
    return m.group(1).strip() if m else ""


def cek_versi_baru():
    """Baca version.txt di repo; kembalikan nomor versi baru (teks) atau None.

    v1.14.1: selalu minta salinan SEGAR (penanda unik pada alamat).
    Singgahan CDN pernah membuat versi baru yang sudah terbit di repo
    tidak terlihat oleh PC berjam-jam - inilah penyebab "pembaruan
    tidak terdeteksi padahal sudah ada versi baru".
    """
    isi = ambil_dari_repo("version.txt", segarkan=True)
    if not isi:
        return None
    v = isi.strip()
    return v if versi_tuple(v) > versi_tuple(__version__) else None


def terapkan_pembaruan(v_baru):
    """Unduh cek_pc.py & cek_pc_b.py terbaru dari repo lalu ganti berkas ini.

    v1.10: isi program dibagi dua berkas agar unduhan pembaruan tetap
    kecil dan andal. Keduanya diunduh dan diperiksa lebih dulu; tidak
    ada yang dipasang bila salah satu gagal, supaya pasangan berkas
    tidak pernah tidak cocok.
    """
    # v1.14.1: salinan segar juga untuk berkas programnya - version.txt
    # yang segar bisa lebih baru daripada cek_pc.py yang masih tersimpan
    # di singgahan CDN (5 menit), dan itu membuat pembaruan dibatalkan
    # dengan pesan "bukan versi lebih baru" padahal versinya sudah ada.
    kode = ambil_dari_repo("cek_pc.py", timeout=60.0, segarkan=True)
    if not kode:
        log("[X] Gagal mengunduh cek_pc.py dari GitHub.")
        return False
    kode_b = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=True)
    if not kode_b:
        log("[X] Gagal mengunduh cek_pc_b.py dari GitHub.")
        return False
    if _sumber_terakhir:
        log("[i] Sumber unduhan: " + _sumber_terakhir)
    try:
        compile(kode, "cek_pc.py", "exec")        # pastikan tidak rusak
        compile(kode_b, "cek_pc_b.py", "exec")
    except SyntaxError as e:
        log("[X] File di repo tidak valid (%s). Pembaruan dibatalkan." % e)
        return False
    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):
        log("[X] File di repo bukan versi lebih baru. Pembaruan dibatalkan.")
        return False
    # v1.12.2: pasangan berkas harus seumur. cek_pc_b.py yang lebih
    # tua dari cek_pc.py (unduhan dari cache CDN yang belum basi)
    # membuat kartu Kesehatan Komponen dan fitur baru lainnya hilang
    # diam-diam - persis kasus "sudah v1.12.1 tapi fitur kesehatan
    # tidak ada" di sebagian PC. Coba sumber segar; bila tetap tidak
    # seumur, pembaruan ditunda - tidak pernah dipasang setengah.
    v_kode = m.group(1)
    if versi_tuple(versi_b_dari_kode(kode_b)) < versi_tuple(v_kode):
        log("[!] cek_pc_b.py terunduh tidak seumur cek_pc.py - cache")
        log("    CDN kemungkinan masih basi. Mencoba sumber yang segar...")
        kode_b = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=True)
        if not kode_b:
            log("[X] Gagal mengunduh ulang cek_pc_b.py. Pembaruan dibatalkan.")
            return False
        try:
            compile(kode_b, "cek_pc_b.py", "exec")
        except SyntaxError as e:
            log("[X] File di repo tidak valid (%s). Pembaruan dibatalkan." % e)
            return False
        if versi_tuple(versi_b_dari_kode(kode_b)) < versi_tuple(v_kode):
            log("[X] Pasangan berkas masih tidak seumur. Pembaruan ditunda;")
            log("    dicoba lagi nanti. Pasangan lama yang seragam tetap")
            log("    dipakai - tidak ada yang terpasang setengah.")
            return False
    skrip = os.path.abspath(__file__)
    skrip_b = os.path.join(BASE_DIR, "cek_pc_b.py")
    try:
        shutil.copy2(skrip, skrip + ".lama")          # cadangan versi lama
        if os.path.isfile(skrip_b):
            shutil.copy2(skrip_b, skrip_b + ".lama")
    except OSError:
        pass
    try:
        with open(skrip + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        with open(skrip_b + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode_b)
        os.replace(skrip + ".baru", skrip)
        os.replace(skrip_b + ".baru", skrip_b)
    except OSError as e:
        log("[X] Gagal menulis file baru: %s" % e)
        return False
    log("[ok] cek_pc.py & cek_pc_b.py diperbarui: v%s -> v%s (cadangan: *.lama)"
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
    isi = ambil_dari_repo("version.txt", segarkan=True)   # v1.14.1: segar
    if not isi:
        log("[X] Belum ada repo yang terbaca. Periksa koneksi internet PC.")
        log("    Bila repo utama privat, isi token di config_github.txt")
        log("    (langkahnya ada di PANDUAN.txt bagian REPO PRIVAT).")
        return 1
    v = isi.strip() or "?"
    # v1.14.1: kenali juga sumber CDN jsdelivr repo utama ("Qw@") sebagai
    # "utama" - dulu hanya alamat raw ("Qw/") yang dihitung.
    utama = bool(_sumber_terakhir
                 and (("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in _sumber_terakhir
                      or ("/%s@%s/" % (REPO_OWNER, REPO_NAME)) in _sumber_terakhir))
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
    if v:
        log("[i] Versi baru ditemukan: v%s" % v)
        if not terapkan_pembaruan(v):
            return 1
    else:
        log("[ok] Program sudah versi terbaru (v%s)." % __version__)
        return 0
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
            milik = False
            try:
                if (pemegang.name() or "").lower() == "librehardwaremonitor.exe":
                    # v1.10: "LHM sendiri" hanya yang berjalan dari folder
                    # program ini. LHM dari folder lain (salinan lama / punya
                    # sendiri) tetap menahan portnya - instance baru kita
                    # harus memakai port lain, bukan menabraknya.
                    try:
                        milik = os.path.normcase(os.path.abspath(pemegang.exe())) == \
                            os.path.normcase(os.path.abspath(LHM_EXE))
                    except (psutil.Error, OSError, ValueError):
                        milik = False   # jalurnya tak bisa diperiksa: anggap punya orang
            except psutil.Error:
                pass
            if milik:
                return port            # dipakai LHM kita sendiri: bukan masalah
            continue                   # dipakai program/LHM lain: cari port lain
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
    # v1.10: folder config bisa belum ada (LHM yang berjalan berasal dari
    # folder lain; file sensor di folder ini belum diunduh) - dulu di sini
    # langsung crash FileNotFoundError.
    os.makedirs(os.path.dirname(LHM_CONFIG) or ".", exist_ok=True)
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


def _siapkan_berkas_lhm(otomatis):
    """v1.10: pastikan .NET cukup & file sensor sudah ada di folder program.

    Dipakai dua jalur setup_suhu: sebelum menyalakan sensor yang baru,
    maupun sebelum menjalankan ulang LHM yang sedang berjalan. (Dulu
    jalur kedua tidak memeriksa file sama sekali - bila LHM yang berjalan
    berasal dari folder lain, atur_lhm lalu menulis config ke folder yang
    belum ada dan program mati dengan FileNotFoundError.)
    """
    global SUHU_SEBAB, _DOTNET_SUDAH
    rel = dotnet_release()
    if rel is not None and rel < DOTNET_MIN:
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
    return True


def setup_suhu(otomatis=False, hanya_siapkan=False):
    """Pasang (sekali) dan jalankan LibreHardwareMonitor.

    v1.7: kini memeriksa dulu .NET Framework, dan bila LibreHardwareMonitor
    memang sudah berjalan ia tidak langsung menyerah - web servernya
    diperiksa dan bila perlu LHM dinyalakan ulang dengan pengaturan benar.
    v1.7.1: hanya_siapkan=True hanya memastikan file sensor siap
    (terunduh + teratur) TANPA menjalankannya - dipakai untuk mencoba
    unduhan berkali-kali saat internet PC baru menyala lama, tanpa
    memunculkan jendela izin Windows.
    v1.10: LHM yang berjalan bisa berasal dari folder lain (program
    dipindah / salinan sendiri) - filenya di folder ini disiapkan dulu
    sebelum restart, dan mode hanya_siapkan tidak lagi menganggap file
    "sudah ada" hanya karena ada LHM yang sedang berjalan.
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
            # v1.10: LHM yang berjalan bisa berasal dari folder lain -
            # jangan anggap file di folder ini sudah ada (dulu mode ini
            # menganggap "sudah terpasang" sehingga unduhan ulang di
            # temp_loop tidak pernah berjalan).
            if os.path.isfile(LHM_EXE):
                return True
            if not _siapkan_berkas_lhm(otomatis):
                return False
            atur_lhm()
            SUHU_SEBAB = ""    # file siap; menyalakannya menyusul
            return True
        log("[i] LibreHardwareMonitor berjalan tapi suhu tidak terbaca (%s)." % alasan)
        if not _siapkan_berkas_lhm(otomatis):   # v1.10: siapkan file dulu
            return False
        if _restart_lhm(proses):
            SUHU_SEBAB = ""
            return True
        SUHU_SEBAB = "restart"  # v1.8: gagal total dijalankan ulang
        return False
    if not _siapkan_berkas_lhm(otomatis):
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
#  AGEN ANALISIS - kenapa program terberat jadi seberat itu (v1.13)
# ==================================================================
# Dari data 24 jam yang sudah terkumpul, agen ini mengambil SATU
# program terberat CPU dan SATU program terbanyak RAM, lalu membaca
# pola pemakaiannya jam demi jam untuk menjawab: apa yang membuat
# program itu begitu berat? Bekerja tanpa henti? Datang terjadwal?
# Ledakan sesaat? Kebocoran memori? Banyak proses sekaligus?
# Hasilnya: kartu "Agen Analisis" di dashboard + bagian laporan
# harian Telegram + laporan_24jam.txt, lengkap dengan saran
# penanganannya - supaya yang berat tahu harus berbuat apa.

def analisa_rinci(data):
    """Agregat 24 jam per nama program, lengkap dengan deret per jam.

    Mengembalikan kamus: nama -> {"cpu_jum","cpu_puncak","n",
    "mem_jum","mem_puncak","jam":{jam_epoch:[cpu_jum,mem_jum,n]},
    "aktif_jam"} - bahan mentah bagi diagnosis sebab keberatan.
    """
    hasil = {}
    for jam_str, bucket in data["bucket"].items():
        try:
            jam = int(jam_str)
        except ValueError:
            continue
        for nama, b in bucket.items():
            d = hasil.setdefault(nama, {"cpu_jum": 0.0, "cpu_puncak": 0.0,
                                        "n": 0, "mem_jum": 0, "mem_puncak": 0,
                                        "jam": {}, "aktif_jam": 0})
            d["cpu_jum"] += b[0]
            d["cpu_puncak"] = max(d["cpu_puncak"], b[1])
            d["n"] += b[4]
            d["mem_jum"] += b[2]
            d["mem_puncak"] = max(d["mem_puncak"], b[3])
            jj = d["jam"].setdefault(jam, [0.0, 0, 0])
            jj[0] += b[0]
            jj[1] += b[2]
            jj[2] += b[4]
    for d in hasil.values():
        d["aktif_jam"] = len(d["jam"])
    return hasil


def _deret_jam(d, kunci):
    """Deret per jam dari satu program: [(jam_epoch, rata_nilai), ...]."""
    return sorted((j, v[kunci] / max(1, v[2])) for j, v in d["jam"].items())


def _jam_lokal(ep):
    """'14:00' dari epoch jam (dipakai untuk menyebut jam sibuk)."""
    try:
        return time.strftime("%H:00", time.localtime(ep * 3600))
    except Exception:
        return "?"


def hitung_proses_hidup(nama):
    """Berapa proses bernama sama yang sedang berjalan sekarang."""
    target = (nama or "").lower()
    if not target:
        return 0
    n = 0
    try:
        for p in psutil.process_iter(["name"]):
            try:
                if (p.info.get("name") or "").lower() == target:
                    n += 1
            except Exception:
                continue
    except Exception:
        pass
    return n


def _kenapa_cpu(nama, d, total_cpu, n_proses):
    """Diagnosis sebab program ini menjadi beban CPU terberat."""
    alasan = []
    rata = d["cpu_jum"] / d["n"] if d["n"] else 0.0
    puncak = d["cpu_puncak"]
    deret = _deret_jam(d, 0)
    nilai = [v for _, v in deret]
    jam_data = len(nilai)

    if jam_data:
        nilai_urut = sorted(nilai)
        median = nilai_urut[len(nilai_urut) // 2]
        # 1) nyaris tanpa henti: aktif di hampir semua jam + nilainya stabil
        if jam_data >= 20 and median > 0 and max(nilai) <= 2.5 * max(median, 0.1):
            alasan.append("bekerja nyaris tanpa henti - tercatat aktif di "
                          "%d dari %d jam tanpa jeda berarti, beban datang "
                          "dari programnya sendiri (bukan sekadar sesaat)"
                          % (jam_data, jam_data))
        # 2) meledak sesaat: puncak jauh di atas kebiasaannya
        if puncak >= 3.0 * max(rata, 0.1) and puncak >= 30:
            alasan.append("ada ledakan sesaat (puncak %.0f%%, jauh di atas "