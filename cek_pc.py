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
REPO_BRANCH = "main"
# Commit repo tempat cek_pc.py masih v1.12.1 (untuk fallback unduhan)
_V1121_URL = [
    "https://raw.githubusercontent.com/%s/Qw/9c5e1d0/cek_pc.py",
    "https://raw.githubusercontent.com/%s/CPU/150d027/cek_pc.py",
]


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
        print("[i] Cadangan .lama tidak ada - mengunduh v1.12.1 dari GitHub...")
        kode = _unduh_v1121()
    if kode is None or '__version__ = "1.12.1"' not in kode:
        print("[X] cek_pc.py v1.12.1 tidak tersedia (cadangan hilang dan")
        print("    unduhan gagal). Periksa internet lalu jalankan lagi.")
        return False

    # 3) Terapkan patch v1.12.2 (pasangan berkas selalu seumur)
    for lama_str, baru_str in _GANTI_V1122:
        if kode.count(lama_str) != 1:
            print("[X] Berkas v1.12.1 tidak cocok dengan patch")
            print("    (penanda tidak ditemukan). Pembaruan dibatalkan.")
            return False
        kode = kode.replace(lama_str, baru_str)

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


# ---- data patch v1.12.2 (pasangan berkas selalu seumur) ----
# Setiap pasangan: (teks lama di v1.12.1, teks baru di v1.12.2).
# Diterapkan berurutan; setiap penanda harus persis muncul satu kali.
_GANTI_V1122 = [('  Periksa hubungan ke repo       : python cek_pc.py --cek-github\n'
  '  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test\n'
  '\n'
  'BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)',
  '  Periksa hubungan ke repo       : python cek_pc.py --cek-github\n'
  '  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test\n'
  '\n'
  'BARU DI VERSI 1.12.2 (kartu Kesehatan Komponen tidak pernah hilang lagi)\n'
  '----------------------------------------------------------------------\n'
  '  - PENYEBAB "FITUR KESEHATAN TIDAK ADA" DI PC TERTENTU DITEMUKAN.\n'
  '    Pada sebagian PC (biasanya yang mengunduh pembaruan lewat CDN,\n'
  '    bukan repo utama), pasangan berkas program bisa tidak seumur:\n'
  '    cek_pc.py sudah v1.12.1 tapi cek_pc_b.py (yang menggambar\n'
  '    dashboard) masih versi lama - versi tertera v1.12.1 namun\n'
  '    kartu Kesehatan Komponen tidak muncul. Bukan salah edisi\n'
  '    Windows-nya; pasangan berkasnya yang tidak seragam.\n'
  '  - PEMBARUAN KINI MEMERIKSA PASANGAN BERKAS. Sebelum dipasang,\n'
  '    cek_pc.py dan cek_pc_b.py dari repo dicek usianya seumur;\n'
  '    bila tidak (mis. cache CDN masih basi), sumber lain dicoba\n'
  '    otomatis - dan bila tetap tidak seragam pembaruan ditunda,\n'
  '    tidak pernah dipasang setengah.\n'
  '  - PASANGAN SALAH DIPULIHKAN SENDIRI SAAT MENYALA. Setiap kali\n'
  '    program berjalan, usia cek_pc_b.py dibandingkan dengan\n'
  '    cek_pc.py; bila lebih tua, pasangan yang benar diunduh ulang\n'
  '    otomatis - kartu Kesehatan Komponen kembali tanpa pasang\n'
  '    ulang manual.\n'
  '  - HALAMAN DASHBOARD MEMUAT ULANG SENDIRI. Tab HP yang terbuka\n'
  '    sejak lama kini tahu usianya sendiri; begitu program di PC\n'
  '    diperbarui, halaman menyegarkan dirinya sekali - tidak perlu\n'
  '    menutup dan membuka tab lagi.\n'
  '\n'
  'BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)'),
 ('__version__ = "1.12.1"', '__version__ = "1.12.2"'),
 ('def url_file(nama):\n'
  '    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik)."""\n'
  '    alamat = [\n'
  '        "https://raw.githubusercontent.com/%s/%s/%s/%s"\n'
  '        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),\n'
  '    ]\n'
  '    if REPO_CADANGAN:\n'
  '        alamat += [\n'
  '            "https://raw.githubusercontent.com/%s/%s/%s/%s"\n'
  '            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),\n'
  '            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s"\n'
  '            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),\n'
  '        ]\n'
  '    return alamat',
  'def url_file(nama, segarkan=False):\n'
  '    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik).\n'
  '\n'
  '    v1.12.2: segarkan=True menambah penanda unik pada alamat CDN -\n'
  '    cache CDN per berkas bisa basi (satu berkas segar, berkas lain\n'
  '    masih versi lama), itulah asal pasangan berkas tidak seumur.\n'
  '    """\n'
  '    alamat = [\n'
  '        "https://raw.githubusercontent.com/%s/%s/%s/%s"\n'
  '        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),\n'
  '    ]\n'
  '    if REPO_CADANGAN:\n'
  '        alamat += [\n'
  '            "https://raw.githubusercontent.com/%s/%s/%s/%s"\n'
  '            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),\n'
  '            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"\n'
  '            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama,\n'
  '               "?segarkan=%d" % int(time.time()) if segarkan else ""),\n'
  '        ]\n'
  '    return alamat'),
 ('def ambil_dari_repo(nama, timeout=15.0):\n'
  '    """Baca file dari repo utama; bila gagal, dari repo cadangan."""\n'
  '    global _sumber_terakhir\n'
  '    for url in url_file(nama):',
  'def ambil_dari_repo(nama, timeout=15.0, segarkan=False):\n'
  '    """Baca file dari repo utama; bila gagal, dari repo cadangan."""\n'
  '    global _sumber_terakhir\n'
  '    for url in url_file(nama, segarkan):'),
 ('def versi_tuple(v):\n'
  '    """Ubah \'1.10\' menjadi (1,10) supaya pembandingan versi benar."""\n'
  '    try:\n'
  '        angka = re.findall(r"\\d+", str(v))\n'
  '        return tuple(int(x) for x in angka[:3])\n'
  '    except Exception:\n'
  '        return (0,)',
  'def versi_tuple(v):\n'
  '    """Ubah \'1.10\' menjadi (1,10) supaya pembandingan versi benar."""\n'
  '    try:\n'
  '        angka = re.findall(r"\\d+", str(v))\n'
  '        return tuple(int(x) for x in angka[:3])\n'
  '    except Exception:\n'
  '        return (0,)\n'
  '\n'
  '\n'
  'def versi_b_dari_kode(kode):\n'
  '    """v1.12.2: baca penanda usia CEK_PC_B_VERSI dari isi cek_pc_b.py.\n'
  '\n'
  '    Berkas cek_pc_b.py sebelum v1.12.2 tidak punya penanda ini,\n'
  '    sehingga mengembalikan \'\' - dianggap lebih tua dari versi apa\n'
  '    pun, tepat untuk mendeteksi pasangan berkas tidak seumur.\n'
  '    """\n'
  '    m = re.search(r\'^CEK_PC_B_VERSI\\s*=\\s*=["\\\']([^"\\\']+)', kode or "", re.M)\n'
  '    return m.group(1).strip() if m else ""'),
 ('    m = re.search(r\'^__version__\\s*=\\s*=["\\\']([^"\\\']+)', kode, re.M)\n'
  '    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):\n'
  '        log("[X] File di repo bukan versi lebih baru. Pembaruan dibatalkan.")\n'
  '        return False\n'
  '    skrip = os.path.abspath(__file__)',
  '    m = re.search(r\'^__version__\\s*=\\s*=["\\\']([^"\\\']+)', kode, re.M)\n'
  '    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):\n'
  '        log("[X] File di repo bukan versi lebih baru. Pembaruan dibatalkan.")\n'
  '        return False\n'
  '    # v1.12.2: pasangan berkas harus seumur. cek_pc_b.py yang lebih\n'
  '    # tua dari cek_pc.py (unduhan dari cache CDN yang belum basi)\n'
  '    # membuat kartu Kesehatan Komponen dan fitur baru lainnya hilang\n'
  '    # diam-diam - persis kasus "sudah v1.12.1 tapi fitur kesehatan\n'
  '    # tidak ada" di sebagian PC. Coba sumber segar; bila tetap tidak\n'
  '    # seumur, pembaruan ditunda - tidak pernah dipasang setengah.\n'
  '    v_kode = m.group(1)\n'
  '    if versi_tuple(versi_b_dari_kode(kode_b)) < versi_tuple(v_kode):\n'
  '        log("[!] cek_pc_b.py terunduh tidak seumur cek_pc.py - cache")\n'
  '        log("    CDN kemungkinan masih basi. Mencoba sumber yang segar...")\n'
  '        kode_b = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=True)\n'
  '        if not kode_b:\n'
  '            log("[X] Gagal mengunduh ulang cek_pc_b.py. Pembaruan dibatalkan.")\n'
  '            return False\n'
  '        try:\n'
  '            compile(kode_b, "cek_pc_b.py", "exec")\n'
  '        except SyntaxError as e:\n'
  '            log("[X] File di repo tidak valid (%s). Pembaruan dibatalkan." % e)\n'
  '            return False\n'
  '        if versi_tuple(versi_b_dari_kode(kode_b)) < versi_tuple(v_kode):\n'
  '            log("[X] Pasangan berkas masih tidak seumur. Pembaruan ditunda;")\n'
  '            log("    dicoba lagi nanti. Pasangan lama yang seragam tetap")\n'
  '            log("    dipakai - tidak ada yang terpasang setengah.")\n'
  '            return False\n'
  '    skrip = os.path.abspath(__file__)'),
 ('def pastikan_cek_pc_b(berkas_b=None):\n'
  '    """v1.10: unduh cek_pc_b.py bila belum ada - jembatan dari v1.9.\n'
  '\n'
  '    Program v1.9 ke bawah hanya mengunduh cek_pc.py saat memperbarui\n'
  '    dirinya, jadi begitu naik ke v1.10 pasangan berkasnya (cek_pc_b.py)\n'
  '    belum ada di folder. Berkas itu diunduh sekali saja langsung dari\n'
  '    GitHub (memakai token config_github.txt bila terisi), diperiksa\n'
  '    dulu bisa di-compile, baru ditulis dengan aman (tulis .baru lalu\n'
  '    diganti nama) - jadi pembaruan otomatis dari versi lama tetap\n'
  '    mulus tanpa pasang ulang manual.\n'
  '    Kembalikan True bila cek_pc_b.py siap dipakai.\n'
  '    """\n'
  '    berkas_b = berkas_b or os.path.join(BASE_DIR, "cek_pc_b.py")\n'
  '    if os.path.isfile(berkas_b):\n'
  '        return True\n'
  '    if not GH["token"]:\n'
  '        GH["token"] = baca_config_github().get("token", "")\n'
  '    kode = None\n'
  '    try:\n'
  '        kode = ambil_dari_repo("cek_pc_b.py", timeout=60.0)\n'
  '        if kode:\n'
  '            compile(kode, "cek_pc_b.py", "exec")     # pastikan utuh\n'
  '    except Exception as e:\n'
  '        log("[!] Gagal mengunduh cek_pc_b.py: %s" % e)\n'
  '        return False\n'
  '    if not kode:\n'
  '        log("[!] cek_pc_b.py belum terbaca dari GitHub (internet sedang")\n'
  '        log("    mati, atau file itu belum ada di repo / token belum")\n'
  '        log("    terisi di config_github.txt).")\n'
  '        return False\n'
  '    try:\n'
  '        with open(berkas_b + ".baru", "w", encoding="utf-8", newline="") as f:\n'
  '            f.write(kode)\n'
  '        os.replace(berkas_b + ".baru", berkas_b)\n'
  '    except OSError as e:\n'
  '        log("[!] Gagal menulis cek_pc_b.py: %s" % e)\n'
  '        return False\n'
  '    log("[ok] cek_pc_b.py (pasangan program v%s) selesai diunduh." % __version__)\n'
  '    return True',
  'def pastikan_cek_pc_b(berkas_b=None, paksa=False):\n'
  '    """v1.10: unduh cek_pc_b.py bila belum ada - jembatan dari v1.9.\n'
  '\n'
  '    Program v1.9 ke bawah hanya mengunduh cek_pc.py saat memperbarui\n'
  '    dirinya, jadi begitu naik ke v1.10 pasangan berkasnya (cek_pc_b.py)\n'
  '    belum ada di folder. Berkas itu diunduh sekali saja langsung dari\n'
  '    GitHub (memakai token config_github.txt bila terisi), diperiksa\n'
  '    dulu bisa di-compile, baru ditulis dengan aman (tulis .baru lalu\n'
  '    diganti nama) - jadi pembaruan otomatis dari versi lama tetap\n'
  '    mulus tanpa pasang ulang manual.\n'
  '    Kembalikan True bila cek_pc_b.py siap dipakai.\n'
  '\n'
  '    v1.12.2: paksa=True mengunduh ulang WALAU berkasnya sudah ada -\n'
  '    dipakai saat menyala bila pasangan berkas tidak seumur\n'
  '    (cek_pc_b.py lebih tua dari cek_pc.py), supaya kartu Kesehatan\n'
  '    Komponen dan fitur baru lainnya tidak hilang diam-diam. Berkas\n'
  '    lama hanya diganti bila yang terunduh benar-benar seumur /\n'
  '    lebih baru; kalau tidak, berkas lama tetap dipakai dan akan\n'
  '    dicoba lagi saat menyala berikutnya.\n'
  '    """\n'
  '    berkas_b = berkas_b or os.path.join(BASE_DIR, "cek_pc_b.py")\n'
  '    if os.path.isfile(berkas_b) and not paksa:\n'
  '        return True\n'
  '    sudah_ada = os.path.isfile(berkas_b)\n'
  '    if not GH["token"]:\n'
  '        GH["token"] = baca_config_github().get("token", "")\n'
  '    kode = None\n'
  '    try:\n'
  '        # v1.12.2: segarkan=True untuk mode paksa - masalah yang sedang\n'
  '        # diperbaiki justru cache CDN yang basi, jadi minta salinan segar.\n'
  '        kode = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=paksa)\n'
  '        if kode:\n'
  '            compile(kode, "cek_pc_b.py", "exec")     # pastikan utuh\n'
  '    except Exception as e:\n'
  '        log("[!] Gagal mengunduh cek_pc_b.py: %s" % e)\n'
  '        return False\n'
  '    if not kode:\n'
  '        log("[!] cek_pc_b.py belum terbaca dari GitHub (internet sedang")\n'
  '        log("    mati, atau file itu belum ada di repo / token belum")\n'
  '        log("    terisi di config_github.txt).")\n'
  '        return False\n'
  '    if paksa and versi_tuple(versi_b_dari_kode(kode)) < versi_tuple(__version__):\n'
  '        log("[X] cek_pc_b.py dari repo masih lebih tua dari cek_pc.py")\n'
  '        log("    (v%s). Berkas lama tetap dipakai; dicoba lagi otomatis" % __version__)\n'
  '        log("    saat program menyala berikutnya.")\n'
  '        return False\n'
  '    try:\n'
  '        if paksa and sudah_ada:\n'
  '            shutil.copy2(berkas_b, berkas_b + ".lama")   # cadangan dulu\n'
  '        with open(berkas_b + ".baru", "w", encoding="utf-8", newline="") as f:\n'
  '            f.write(kode)\n'
  '        os.replace(berkas_b + ".baru", berkas_b)\n'
  '    except OSError as e:\n'
  '        log("[!] Gagal menulis cek_pc_b.py: %s" % e)\n'
  '        return False\n'
  '    log("[ok] cek_pc_b.py (pasangan program v%s) %s."\n'
  '        % (__version__, "diperbarui" if paksa and sudah_ada else "selesai diunduh"))\n'
  '    return True'),
 ('_berkas_b = os.path.join(BASE_DIR, "cek_pc_b.py")\n'
  'if not os.path.isfile(_berkas_b):\n'
  '    pastikan_cek_pc_b(_berkas_b)      # jembatan v1.9 -> v1.10 (sekali saja)\n'
  'try:\n'
  '    with open(_berkas_b, encoding="utf-8") as _f:\n'
  '        exec(compile(_f.read(), _berkas_b, "exec"))',
  '_berkas_b = os.path.join(BASE_DIR, "cek_pc_b.py")\n'
  '# v1.12.2: pastikan pasangan berkas seumur SEBELUM dipakai. cek_pc_b.py\n'
  '# yang lebih tua (mis. terpasang oleh pembaruan yang kebetulan mengambil\n'
  '# salinan basi dari cache CDN) membuat kartu Kesehatan Komponen dan\n'
  '# fitur baru lainnya hilang diam-diam walau versi program sudah terbaru\n'
  '# - persis kasus "sudah v1.12.1 tapi fitur kesehatan tidak ada" di\n'
  '# sebagian PC. Pasangan yang benar diunduh ulang sendiri; bila gagal\n'
  '# (mis. internet mati) berkas lama tetap dipakai supaya dashboard\n'
  '# tetap hidup, dan dicoba lagi saat menyala berikutnya.\n'
  'try:\n'
  '    with open(_berkas_b, encoding="utf-8") as _f:\n'
  '        _v_b = versi_b_dari_kode(_f.read())\n'
  '    if versi_tuple(_v_b) < versi_tuple(__version__):\n'
  '        log("")\n'
  '        log("[!] Pasangan berkas tidak seumur: cek_pc_b.py di folder ini")\n'
  '        log("    lebih tua (v%s) dari cek_pc.py (v%s) - fitur baru bisa" % (_v_b or "?", __version__))\n'
  '        log("    hilang, mis. kartu Kesehatan Komponen. Memperbaiki sendiri...")\n'
  '        pastikan_cek_pc_b(_berkas_b, paksa=True)\n'
  '        log("")\n'
  'except Exception:\n'
  '    pass            # apa pun hambatannya: jangan sampai program gagal menyala\n'
  'if not os.path.isfile(_berkas_b):\n'
  '    pastikan_cek_pc_b(_berkas_b)      # jembatan v1.9 -> v1.10 (sekali saja)\n'
  'try:\n'
  '    with open(_berkas_b, encoding="utf-8") as _f:\n'
  '        exec(compile(_f.read(), _berkas_b, "exec"))')]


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
