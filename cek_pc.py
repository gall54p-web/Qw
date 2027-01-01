#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEK KONDISI PC - v1.13.0 (pemasang sementara)
================================================
Dipasang oleh pembaruan otomatis dari v1.12.2 (atau v1.12.1). Tugasnya
satu kali saja: mengunduh berkas patch v1.13.0 dari GitHub, merangkai
program lengkap v1.13.0 (cek_pc.py + cek_pc_b.py + dokumen), lalu
mengganti dirinya sendiri dengan hasilnya dan menjalankan ulang
program. Bila internet mati, program versi lama dipulihkan supaya PC
tetap terpantau.
"""
import ast
import os
import subprocess
import sys
import time
import urllib.request

__version__ = "1.13.0"
_BOOTSTRAP_V1130 = True

IS_WINDOWS = os.name == "nt"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_OWNER = "gall54p-web"

# berkas data patch v1.13.0 (dipakai berurutan; dibaca sebagai DATA
# lewat ast.literal_eval - tidak ada kode unduhan yang dijalankan)
_BERKAS_PATCH = ["terapkan_v1130.py", "terapkan_v1130_b.py",
                 "terapkan_v1130_c.py", "terapkan_v1130_d.py",
                 "terapkan_v1130_e.py", "terapkan_v1130_f.py",
                 "terapkan_v1130_g.py"]

_CD = int(time.time())

def _url(nama, ref):
    """Kandidat alamat: repo utama, repo cadangan, lalu CDN (segar)."""
    return [
        "https://raw.githubusercontent.com/%s/Qw/%s/%s" % (REPO_OWNER, ref, nama),
        "https://raw.githubusercontent.com/%s/CPU/%s/%s" % (REPO_OWNER, ref, nama),
        "https://cdn.jsdelivr.net/gh/%s/CPU@%s/%s?segarkan=%d"
        % (REPO_OWNER, ref, nama, _CD),
    ]

_URL_PATCH = {n: _url(n, "main") for n in _BERKAS_PATCH}
_URL_V1122 = _url("terapkan_v1122.py", "main")
_URL_V1121 = _url("cek_pc.py", "9c5e1d0") + [
    "https://raw.githubusercontent.com/%s/CPU/150d027/cek_pc.py" % REPO_OWNER]
_URL_B_V1122 = [
    "https://raw.githubusercontent.com/%s/Qw/2aec77a/cek_pc_b.py" % REPO_OWNER,
    "https://raw.githubusercontent.com/%s/CPU/18017338/cek_pc_b.py" % REPO_OWNER,
]


def _unduh(daftar, timeout=45.0):
    for url in daftar:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CekPC/1.13.0"})
            buka = urllib.request.build_opener(
                urllib.request.ProxyHandler({})).open
            with buka(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception:
            continue
    return None


def _baca_ganti(kode_sumber, kunci_diinginkan=None):
    """Ambil kamus GANTI dari satu berkas patch (data saja, tanpa exec)."""
    try:
        pohon = ast.parse(kode_sumber)
        for simpul in pohon.body:
            if (isinstance(simpul, ast.Assign)
                    and getattr(simpul.targets[0], "id", "") == "GANTI"):
                data = ast.literal_eval(simpul.value)
                if isinstance(data, dict):
                    return data
    except (SyntaxError, ValueError, TypeError):
        pass
    return None


def _terapkan(kode, pasangan, nama):
    """Terapkan pasangan (lama->baru) berurutan; penanda harus tepat satu."""
    for lama, baru in pasangan:
        if kode.count(lama) != 1:
            print("[X] %s tidak cocok dengan patch v1.13.0 (penanda "
                  "tidak unik). Dibatalkan." % nama)
            return None
        kode = kode.replace(lama, baru)
    return kode


def _muat_patch():
    """Unduh semua berkas patch lalu gabungkan pasangannya berurutan."""
    gabungan = {}
    for nama in _BERKAS_PATCH:
        sumber = _unduh(_URL_PATCH[nama])
        if not sumber or "GANTI" not in sumber:
            print("[X] %s belum terunduh (internet mati?)." % nama)
            return None
        data = _baca_ganti(sumber)
        if not data:
            print("[X] %s rusak saat diunduh." % nama)
            return None
        for k, v in data.items():
            gabungan.setdefault(k, []).extend(v)
    return gabungan


def _dasar_cek_pc(ganti):
    """Berkas dasar cek_pc.py versi 1.12.2 utuh (.lama atau dirangkai)."""
    skrip = os.path.join(BASE_DIR, "cek_pc.py")
    # 1) cadangan .lama v1.12.2 utuh
    for kandidat in (skrip + ".lama", skrip):
        try:
            with open(kandidat, encoding="utf-8") as f:
                kode = f.read()
        except (OSError, UnicodeDecodeError):
            continue
        if ('__version__ = "1.12.2"' in kode
                and "_BOOTSTRAP" not in kode):
            return kode
    # 2) cadangan .lama v1.12.1 -> dipatch v1.12.2 dulu
    for kandidat in (skrip + ".lama", skrip):
        try:
            with open(kandidat, encoding="utf-8") as f:
                kode = f.read()
        except (OSError, UnicodeDecodeError):
            continue
        if ('__version__ = "1.12.1"' in kode
                and "_BOOTSTRAP" not in kode):
            v1122 = _unduh(_URL_V1122)
            data = _baca_ganti(v1122) if v1122 else None
            if not data or not data.get("cek_pc.py"):
                print("[X] terapkan_v1122.py tidak terbaca.")
                return None
            return _terapkan(kode, data["cek_pc.py"], "v1.12.1")
    # 3) unduh v1.12.1 dari riwayat commit lalu patch v1.12.2
    print("[i] Cadangan lokal tidak ada - mengunduh v1.12.1...")
    kode = _unduh(_URL_V1121, timeout=60.0)
    if not kode or '__version__ = "1.12.1"' not in kode:
        return None
    v1122 = _unduh(_URL_V1122)
    data = _baca_ganti(v1122) if v1122 else None
    if not data or not data.get("cek_pc.py"):
        return None
    return _terapkan(kode, data["cek_pc.py"], "v1.12.1")


def _dasar_cek_pc_b():
    """Berkas dasar cek_pc_b.py versi 1.12.2 + nama varianya."""
    berkas = os.path.join(BASE_DIR, "cek_pc_b.py")
    for kandidat in (berkas + ".lama", berkas):
        try:
            with open(kandidat, encoding="utf-8") as f:
                kode = f.read()
        except (OSError, UnicodeDecodeError):
            continue
        if ('CEK_PC_B_VERSI = "1.13.0"' in kode
                and "_STUB_V1130" not in kode and "_BOOTSTRAP" not in kode):
            return "sudah", None        # cek_pc_b.py v1.13.0 utuh: pakai apa adanya
        if 'CEK_PC_B_VERSI = "1.12.2"' in kode and "_BOOTSTRAP" not in kode:
            varian = "cek_pc_b.py" if "belum seumur" in kode else "cek_pc_b.py.cpu"
            return varian, kode
    kode = _unduh(_URL_B_V1122, timeout=60.0)
    if kode and 'CEK_PC_B_VERSI = "1.12.2"' in kode:
        varian = "cek_pc_b.py" if "belum seumur" in kode else "cek_pc_b.py.cpu"
        return varian, kode
    return None, None


def _pasang():
    """Rangkai program lengkap v1.13.0 lalu ganti berkas ini."""
    print("[i] Menyelesaikan pembaruan v1.13.0 ...")

    ganti = _muat_patch()
    if not ganti or not ganti.get("cek_pc.py"):
        return False

    # ---- cek_pc.py ----
    dasar = _dasar_cek_pc(ganti)
    if not dasar or '__version__ = "1.12.2"' not in dasar:
        print("[X] cek_pc.py v1.12.2 tidak tersedia sebagai dasar.")
        return False
    kode = _terapkan(dasar, ganti["cek_pc.py"], "cek_pc.py")
    if kode is None:
        return False
    try:
        compile(kode, "cek_pc.py", "exec")
    except SyntaxError as e:
        print("[X] Hasil patch cek_pc.py tidak valid (%s)." % e)
        return False
    if ('__version__ = "1.13.0"' not in kode
            or "_BOOTSTRAP_V1130" in kode):
        print("[X] Hasil patch cek_pc.py bukan v1.13.0 utuh - dibatalkan.")
        return False

    # ---- cek_pc_b.py ----
    varian, dasar_b = _dasar_cek_pc_b()
    if varian == "sudah":
        kode_b = None                    # sudah v1.13.0 utuh: jangan disentuh
    elif varian and dasar_b:
        if varian not in ganti:
            print("[X] Patch varian %s tidak ada." % varian)
            return False
        kode_b = _terapkan(dasar_b, ganti[varian], varian)
        if kode_b is None:
            return False
        try:
            compile(kode_b, "cek_pc_b.py", "exec")
        except SyntaxError as e:
            print("[X] Hasil patch cek_pc_b.py tidak valid (%s)." % e)
            return False
        if 'CEK_PC_B_VERSI = "1.13.0"' not in kode_b:
            print("[X] Hasil patch cek_pc_b.py bukan v1.13.0 - dibatalkan.")
            return False
    else:
        print("[X] cek_pc_b.py v1.12.2 tidak tersedia sebagai dasar.")
        return False

    # ---- dokumen (berusaha semampunya; gagal = tak masalah) ----
    for nama in ("PANDUAN.txt", "README.md", "test_cek_pc.py"):
        try:
            jalur = os.path.join(BASE_DIR, nama)
            pasangan = ganti.get(nama)
            if not pasangan or not os.path.isfile(jalur):
                continue
            with open(jalur, encoding="utf-8") as f:
                isi = f.read()
            hasil = _terapkan(isi, pasangan, nama)
            if hasil:
                with open(jalur + ".baru", "w", encoding="utf-8",
                          newline="") as f:
                    f.write(hasil)
                os.replace(jalur + ".baru", jalur)
        except Exception:
            continue

    # ---- tulis berkas program (aman: .baru dulu lalu ganti nama) ----
    skrip = os.path.join(BASE_DIR, "cek_pc.py")
    skrip_b = os.path.join(BASE_DIR, "cek_pc_b.py")
    try:
        with open(skrip + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        if kode_b is not None:
            with open(skrip_b + ".baru", "w", encoding="utf-8",
                      newline="") as f:
                f.write(kode_b)
            os.replace(skrip_b + ".baru", skrip_b)
        os.replace(skrip + ".baru", skrip)
    except OSError as e:
        print("[X] Gagal menulis berkas program: %s" % e)
        return False

    print("[ok] Program lengkap v1.13.0 terpasang. Menjalankan ulang...")
    return True


def _jalankan_ulang():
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
        import shutil
        skrip = os.path.join(BASE_DIR, "cek_pc.py")
        skrip_b = os.path.join(BASE_DIR, "cek_pc_b.py")
        pulih = False
        if os.path.isfile(skrip + ".lama"):
            try:
                shutil.copy2(skrip + ".lama", skrip)
                pulih = True
            except OSError:
                pass
        if os.path.isfile(skrip_b + ".lama"):
            try:
                shutil.copy2(skrip_b + ".lama", skrip_b)
            except OSError:
                pass
        if pulih:
            _jalankan_ulang()
        sys.exit(1)
