#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEK KONDISI PC - v1.12.2 (pemasang sementara)
================================================
Dipasang oleh pembaruan otomatis dari v1.12.1. Tugasnya satu kali
saja: mengunduh berkas patch + cek_pc.py v1.12.1 dari GitHub,
merangkai program lengkap v1.12.2, lalu mengganti dirinya sendiri
dengan hasilnya dan menjalankan ulang program.
"""
import ast
import os
import subprocess
import sys
import time
import urllib.request

__version__ = "1.12.2"
_BOOTSTRAP_V1122 = True

IS_WINDOWS = os.name == "nt"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_OWNER = "gall54p-web"

# Sumber berkas patch (format Python, tahan terhadap korupsi transfer
# dibanding base64 murni). berkas berisi kamus GANTI dengan pasangan
# (teks_lama, teks_baru) untuk tiap berkas program.
_URL_PATCH = [
    "https://raw.githubusercontent.com/%s/Qw/main/terapkan_v1122.py",
    "https://raw.githubusercontent.com/%s/CPU/main/terapkan_v1122.py",
]
_URL_V1121 = [
    "https://raw.githubusercontent.com/%s/Qw/9c5e1d0/cek_pc.py",
    "https://raw.githubusercontent.com/%s/CPU/150d027/cek_pc.py",
]


def _unduh(daftar_pola, timeout=45.0):
    """Unduh teks; coba semua sumber bergantian."""
    for pola in daftar_pola:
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


def _ekstrak_patch(kode_sumber):
    """Ambil daftar pasangan patch cek_pc.py dari berkas terapkan_v1122.

    Dipakai ast.literal_eval (bukan exec) supaya hanya data yang
    dibaca - tidak ada kode yang dijalankan dari berkas unduhan.
    """
    try:
        pohon = ast.parse(kode_sumber)
        for simpul in ast.walk(pohon):
            if (isinstance(simpul, ast.Assign)
                    and getattr(simpul.targets[0], "id", "") == "GANTI"):
                data = ast.literal_eval(simpul.value)
                hasil = data.get("cek_pc.py")
                if hasil and len(hasil) >= 2:
                    return hasil
    except (SyntaxError, ValueError, KeyError, TypeError):
        pass
    return None


def _pasang():
    """Unduh patch + v1.12.1, rangkai v1.12.2 lengkap, tulis, ulang."""
    print("[i] Menyelesaikan pembaruan v1.12.2 ...")

    # 1) Unduh berkas patch
    print("[i] Mengunduh data pembaruan...")
    sumber = _unduh(_URL_PATCH)
    if not sumber or "GANTI" not in sumber:
        print("[X] Berkas pembaruan belum terunduh (internet mati?).")
        return False
    pasangan = _ekstrak_patch(sumber)
    if not pasangan:
        print("[X] Data pembaruan rusak saat diunduh - mencoba lagi nanti.")
        return False
    print("[i] Terbaca %d perbaikan untuk dipasang." % len(pasangan))

    # 2) Sumber cek_pc.py v1.12.1: cadangan .lama di folder ini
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

    # 3) Cadangan: unduh v1.12.1 dari riwayat commit GitHub
    if kode is None:
        print("[i] Cadangan .lama tidak ada - mengunduh v1.12.1...")
        kode = _unduh(_URL_V1121, timeout=60.0)
    if kode is None or '__version__ = "1.12.1"' not in kode:
        print("[X] cek_pc.py v1.12.1 tidak tersedia (cadangan hilang dan")
        print("    unduhan gagal). Periksa internet lalu jalankan lagi.")
        return False

    # 4) Terapkan patch v1.12.2 (pasangan berkas selalu seumur)
    for teks_lama, teks_baru in pasangan:
        if kode.count(teks_lama) != 1:
            print("[X] Berkas v1.12.1 tidak cocok dengan patch")
            print("    (penanda tidak ditemukan). Pembaruan dibatalkan.")
            return False
        kode = kode.replace(teks_lama, teks_baru)

    # 5) Periksa hasil: harus valid dan ber-versi 1.12.2
    try:
        compile(kode, "cek_pc.py", "exec")
    except SyntaxError as e:
        print("[X] Hasil patch tidak valid (%s)." % e)
        return False
    if '__version__ = "1.12.2"' not in kode:
        print("[X] Hasil patch bukan v1.12.2 - dibatalkan.")
        return False

    # 6) Tulis (aman: .baru dulu lalu ganti nama)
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
