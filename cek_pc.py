#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEK KONDISI PC - v1.12.2 (pemasang sementara)
================================================
Dipasang oleh pembaruan otomatis dari v1.12.1. Tugasnya satu kali
saja: mengambil cek_pc.py v1.12.1 (dari cadangan .lama di folder ini,
atau dari GitHub bila cadangan tidak ada), menerapkan perbaikan
v1.12.2 (pasangan berkas selalu seumur), lalu mengganti dirinya
sendiri dengan hasilnya dan menjalankan ulang program.
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
import zlib

__version__ = "1.12.2"
_BOOTSTRAP_V1122 = True

IS_WINDOWS = os.name == "nt"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_OWNER = "gall54p-web"
_V1121_URL = [
    "https://raw.githubusercontent.com/%s/Qw/9c5e1d0/cek_pc.py",
    "https://raw.githubusercontent.com/%s/CPU/150d027/cek_pc.py",
]

# Data patch v1.12.2 terkompresi (zlib + base64 - aman dari escaping).
# Didekode saat dipakai: JSON berisi pasangan [teks_lama, teks_baru].
_PATCH_B64 = (
    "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"
    "kg=="
)


def _patch_data():
    """Dekode data patch: base64 -> zlib -> JSON -> daftar pasangan."""
    try:
        mentah = zlib.decompress(base64.b64decode(_PATCH_B64))
        return json.loads(mentah.decode("utf-8"))
    except Exception:
        return None


def _unduh_v1121(timeout=60.0):
    """Cadangan: unduh cek_pc.py v1.12.1 dari riwayat commit GitHub."""
    for pola in _V1121_URL:
        try:
            url = pola % REPO_OWNER
            req = urllib.request.Request(
                url, headers={"User-Agent": "CekPC/1.12.2"})
            buka = urllib.request.build_opener(
                urllib.request.ProxyHandler({})).open
            with buka(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception:
            continue
    return None


def _pasang():
    """Ambil v1.12.1, terapkan patch v1.12.2, tulis, jalankan ulang."""
    print("[i] Menyelesaikan pembaruan v1.12.2 ...")

    pasangan = _patch_data()
    if not pasangan:
        print("[X] Data patch rusak - pembaruan dibatalkan.")
        return False

    # 1) Sumber utama: cadangan .lama (v1.12.1) di folder ini
    skrip = os.path.join(BASE_DIR, "cek_pc.py")
    kode = None
    lama = skrip + ".lama"
    if os.path.isfile(lama):
        try:
            with open(lama, encoding="utf-8") as f:
                kandidat = f.read()
            if '__version__ = "1.12.1"' in kandidat:
                kode = kandidat
                print("[i] Memakai cadangan v1.12.1 dari cek_pc.py.lama")
        except (OSError, UnicodeDecodeError):
            pass

    # 2) Cadangan: unduh v1.12.1 dari riwayat commit GitHub
    if kode is None:
        print("[i] Cadangan .lama tidak ada - mengunduh v1.12.1...")
        kode = _unduh_v1121()
    if kode is None or '__version__ = "1.12.1"' not in kode:
        print("[X] cek_pc.py v1.12.1 tidak tersedia (cadangan hilang dan")
        print("    unduhan gagal). Periksa internet lalu jalankan lagi.")
        return False

    # 3) Terapkan patch v1.12.2 (pasangan berkas selalu seumur)
    for teks_lama, teks_baru in pasangan:
        if kode.count(teks_lama) != 1:
            print("[X] Berkas v1.12.1 tidak cocok dengan patch")
            print("    (penanda tidak ditemukan). Pembaruan dibatalkan.")
            return False
        kode = kode.replace(teks_lama, teks_baru)

    # 4) Periksa hasil: harus valid dan ber-versi 1.12.2
    try:
        compile(kode, "cek_pc.py", "exec")
    except SyntaxError as e:
        print("[X] Hasil patch tidak valid (%s)." % e)
        return False
    if '__version__ = "1.12.2"' not in kode:
        print("[X] Hasil patch bukan v1.12.2 - dibatalkan.")
        return False

    # 5) Tulis (aman: .baru dulu lalu ganti nama)
    try:
        with open(skrip + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        os.replace(skrip + ".baru", skrip)
    except OSError as e:
        print("[X] Gagal menulis berkas program: %s" % e)
        return False

    print("[ok] Program lengkap v1.12.2 terpasang. Menjalankan ulang...")
    return True


def _jalankan_ulang():
    """Jalankan program lengkap dengan argumen yang sama seperti awal."""
    cmd = [sys.executable, os.path.join(BASE_DIR, "cek_pc.py")] + sys.argv[1:]
    opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
            else {"start_new_session": True})
    try:
        log = os.path.join(BASE_DIR, "cek_pc.log")
        with open(log, "a", encoding="utf-8") as f:
            subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, **opsi)
    except OSError as e:
        print("[!] Gagal menjalankan ulang: %s" % e)
        print("    Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
        return
    os._exit(0)


if __name__ == "__main__":
    for percobaan in range(1, 6):
        if _pasang():
            _jalankan_ulang()
            break
        if percobaan < 5:
            print("[!] Percobaan %d/5 gagal - tunggu 30 detik lalu ulang..."
                  % percobaan)
            time.sleep(30)
    else:
        print("")
        print("[X] Pembaruan belum selesai. Program memakai versi")
        print("    sebelumnya supaya PC tetap terpantau; coba lagi dengan")
        print("    menjalankan MULAI_CEK_PC.bat.")
        skrip = os.path.join(BASE_DIR, "cek_pc.py")
        if os.path.isfile(skrip + ".lama"):
            try:
                import shutil
                shutil.copy2(skrip + ".lama", skrip)
                _jalankan_ulang()
            except OSError:
                pass
        sys.exit(1)
