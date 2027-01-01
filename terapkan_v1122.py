#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Terapkan perubahan v1.12.2 pada berkas repo CekPC.

Dipakai sekali oleh GitHub Action terapkan-v1122 (lalu menghapus
dirinya sendiri); bisa juga dijalankan manual dari folder repo.
Setiap penggantian harus pas satu-satu - bila penanda tidak ditemukan
atau tidak unik, proses berhenti tanpa menulis apa pun yang rusak.
"""
import re
import sys

GANTI = {
    "cek_pc.py": [

(r'''  Periksa hubungan ke repo       : python cek_pc.py --cek-github
  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test

BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)''',

r'''  Periksa hubungan ke repo       : python cek_pc.py --cek-github
  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test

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

BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)'''),

(r'''__version__ = "1.12.1"''',
 r'''__version__ = "1.12.2"'''),

(r'''def url_file(nama):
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
    return alamat''',

r'''def url_file(nama, segarkan=False):
    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik).

    v1.12.2: segarkan=True menambah penanda unik pada alamat CDN -
    cache CDN per berkas bisa basi (satu berkas segar, berkas lain
    masih versi lama), itulah asal pasangan berkas tidak seumur.
    """
    alamat = [
        "https://raw.githubusercontent.com/%s/%s/%s/%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://raw.githubusercontent.com/%s/%s/%s/%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),
            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama,
               "?segarkan=%d" % int(time.time()) if segarkan else ""),
        ]
    return alamat'''),

(r'''def ambil_dari_repo(nama, timeout=15.0):
    """Baca file dari repo utama; bila gagal, dari repo cadangan."""
    global _sumber_terakhir
    for url in url_file(nama):''',

r'''def ambil_dari_repo(nama, timeout=15.0, segarkan=False):
    """Baca file dari repo utama; bila gagal, dari repo cadangan."""
    global _sumber_terakhir
    for url in url_file(nama, segarkan):'''),

(r'''def versi_tuple(v):
    """Ubah '1.10' menjadi (1,10) supaya pembandingan versi benar."""
    try:
        angka = re.findall(r"\d+", str(v))
        return tuple(int(x) for x in angka[:3])
    except Exception:
        return (0,)''',

r'''def versi_tuple(v):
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
    return m.group(1).strip() if m else ""'''),

(r'''    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):
        log("[X] File di repo bukan versi lebih baru. Pembaruan dibatalkan.")
        return False
    skrip = os.path.abspath(__file__)''',

r'''    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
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
    skrip = os.path.abspath(__file__)'''),

(r'''def pastikan_cek_pc_b(berkas_b=None):
    """v1.10: unduh cek_pc_b.py bila belum ada - jembatan dari v1.9.

    Program v1.9 ke bawah hanya mengunduh cek_pc.py saat memperbarui
    dirinya, jadi begitu naik ke v1.10 pasangan berkasnya (cek_pc_b.py)
    belum ada di folder. Berkas itu diunduh sekali saja langsung dari
    GitHub (memakai token config_github.txt bila terisi), diperiksa
    dulu bisa di-compile, baru ditulis dengan aman (tulis .baru lalu
    diganti nama) - jadi pembaruan otomatis dari versi lama tetap
    mulus tanpa pasang ulang manual.
    Kembalikan True bila cek_pc_b.py siap dipakai.
    """
    berkas_b = berkas_b or os.path.join(BASE_DIR, "cek_pc_b.py")
    if os.path.isfile(berkas_b):
        return True
    if not GH["token"]:
        GH["token"] = baca_config_github().get("token", "")
    kode = None
    try:
        kode = ambil_dari_repo("cek_pc_b.py", timeout=60.0)
        if kode:
            compile(kode, "cek_pc_b.py", "exec")     # pastikan utuh
    except Exception as e:
        log("[!] Gagal mengunduh cek_pc_b.py: %s" % e)
        return False
    if not kode:
        log("[!] cek_pc_b.py belum terbaca dari GitHub (internet sedang")
        log("    mati, atau file itu belum ada di repo / token belum")
        log("    terisi di config_github.txt).")
        return False
    try:
        with open(berkas_b + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        os.replace(berkas_b + ".baru", berkas_b)
    except OSError as e:
        log("[!] Gagal menulis cek_pc_b.py: %s" % e)
        return False
    log("[ok] cek_pc_b.py (pasangan program v%s) selesai diunduh." % __version__)
    return True''',

r'''def pastikan_cek_pc_b(berkas_b=None, paksa=False):
    """v1.10: unduh cek_pc_b.py bila belum ada - jembatan dari v1.9.

    Program v1.9 ke bawah hanya mengunduh cek_pc.py saat memperbarui
    dirinya, jadi begitu naik ke v1.10 pasangan berkasnya (cek_pc_b.py)
    belum ada di folder. Berkas itu diunduh sekali saja langsung dari
    GitHub (memakai token config_github.txt bila terisi), diperiksa
    dulu bisa di-compile, baru ditulis dengan aman (tulis .baru lalu
    diganti nama) - jadi pembaruan otomatis dari versi lama tetap
    mulus tanpa pasang ulang manual.
    Kembalikan True bila cek_pc_b.py siap dipakai.

    v1.12.2: paksa=True mengunduh ulang WALAU berkasnya sudah ada -
    dipakai saat menyala bila pasangan berkas tidak seumur
    (cek_pc_b.py lebih tua dari cek_pc.py), supaya kartu Kesehatan
    Komponen dan fitur baru lainnya tidak hilang diam-diam. Berkas
    lama hanya diganti bila yang terunduh benar-benar seumur /
    lebih baru; kalau tidak, berkas lama tetap dipakai dan akan
    dicoba lagi saat menyala berikutnya.
    """
    berkas_b = berkas_b or os.path.join(BASE_DIR, "cek_pc_b.py")
    if os.path.isfile(berkas_b) and not paksa:
        return True
    sudah_ada = os.path.isfile(berkas_b)
    if not GH["token"]:
        GH["token"] = baca_config_github().get("token", "")
    kode = None
    try:
        # v1.12.2: segarkan=True untuk mode paksa - masalah yang sedang
        # diperbaiki justru cache CDN yang basi, jadi minta salinan segar.
        kode = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=paksa)
        if kode:
            compile(kode, "cek_pc_b.py", "exec")     # pastikan utuh
    except Exception as e:
        log("[!] Gagal mengunduh cek_pc_b.py: %s" % e)
        return False
    if not kode:
        log("[!] cek_pc_b.py belum terbaca dari GitHub (internet sedang")
        log("    mati, atau file itu belum ada di repo / token belum")
        log("    terisi di config_github.txt).")
        return False
    if paksa and versi_tuple(versi_b_dari_kode(kode)) < versi_tuple(__version__):
        log("[X] cek_pc_b.py dari repo masih lebih tua dari cek_pc.py")
        log("    (v%s). Berkas lama tetap dipakai; dicoba lagi otomatis" % __version__)
        log("    saat program menyala berikutnya.")
        return False
    try:
        if paksa and sudah_ada:
            shutil.copy2(berkas_b, berkas_b + ".lama")   # cadangan dulu
        with open(berkas_b + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        os.replace(berkas_b + ".baru", berkas_b)
    except OSError as e:
        log("[!] Gagal menulis cek_pc_b.py: %s" % e)
        return False
    log("[ok] cek_pc_b.py (pasangan program v%s) %s."
        % (__version__, "diperbarui" if paksa and sudah_ada else "selesai diunduh"))
    return True'''),

(r'''_berkas_b = os.path.join(BASE_DIR, "cek_pc_b.py")
if not os.path.isfile(_berkas_b):
    pastikan_cek_pc_b(_berkas_b)      # jembatan v1.9 -> v1.10 (sekali saja)
try:
    with open(_berkas_b, encoding="utf-8") as _f:
        exec(compile(_f.read(), _berkas_b, "exec"))''',

r'''_berkas_b = os.path.join(BASE_DIR, "cek_pc_b.py")
# v1.12.2: pastikan pasangan berkas seumur SEBELUM dipakai. cek_pc_b.py
# yang lebih tua (mis. terpasang oleh pembaruan yang kebetulan mengambil
# salinan basi dari cache CDN) membuat kartu Kesehatan Komponen dan
# fitur baru lainnya hilang diam-diam walau versi program sudah terbaru
# - persis kasus "sudah v1.12.1 tapi fitur kesehatan tidak ada" di
# sebagian PC. Pasangan yang benar diunduh ulang sendiri; bila gagal
# (mis. internet mati) berkas lama tetap dipakai supaya dashboard
# tetap hidup, dan dicoba lagi saat menyala berikutnya.
try:
    with open(_berkas_b, encoding="utf-8") as _f:
        _v_b = versi_b_dari_kode(_f.read())
    if versi_tuple(_v_b) < versi_tuple(__version__):
        log("")
        log("[!] Pasangan berkas tidak seumur: cek_pc_b.py di folder ini")
        log("    lebih tua (v%s) dari cek_pc.py (v%s) - fitur baru bisa" % (_v_b or "?", __version__))
        log("    hilang, mis. kartu Kesehatan Komponen. Memperbaiki sendiri...")
        pastikan_cek_pc_b(_berkas_b, paksa=True)
        log("")
except Exception:
    pass            # apa pun hambatannya: jangan sampai program gagal menyala
if not os.path.isfile(_berkas_b):
    pastikan_cek_pc_b(_berkas_b)      # jembatan v1.9 -> v1.10 (sekali saja)
try:
    with open(_berkas_b, encoding="utf-8") as _f:
        exec(compile(_f.read(), _berkas_b, "exec"))'''),

    ],

    "test_cek_pc.py": [

(r'''    assert cek_pc.__version__ == "1.11", cek_pc.__version__''',
 r'''    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 11), cek_pc.__version__'''),

(r'''    print("Cek fitur v1.11 (fitur LAN pusat/anak sudah dicabut) lulus.")''',

r'''    print("Cek fitur v1.11 (fitur LAN pusat/anak sudah dicabut) lulus.")


def tes_v1_12_2():
    """v1.12.2: pasangan berkas (cek_pc.py + cek_pc_b.py) selalu seumur.

    Penyebab kartu Kesehatan Komponen hilang diam-diam di sebagian PC
    walau versi program sudah terbaru: cek_pc_b.py yang terpasang
    lebih tua (unduhan dari cache CDN yang basi). Kini pembaruan
    memeriksa pasangan sebelum memasang, dan saat menyala pasangan
    yang tua diperbaiki sendiri.
    """
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 12, 2), cek_pc.__version__

    # ---- 1) penanda usia CEK_PC_B_VERSI terbaca dari isi berkas ----
    assert cek_pc.versi_b_dari_kode(None) == ""
    assert cek_pc.versi_b_dari_kode("") == ""
    assert cek_pc.versi_b_dari_kode('X = 1\n') == ""          # pra-v1.12.2
    assert cek_pc.versi_b_dari_kode('CEK_PC_B_VERSI = "1.9"\n') == "1.9"
    assert cek_pc.versi_b_dari_kode("# komentar\nCEK_PC_B_VERSI = '2.0'\n") == "2.0"

    # berkas pasangan di folder ini sendiri harus seumur / lebih baru
    folder = os.path.dirname(os.path.abspath(cek_pc.__file__))
    with open(os.path.join(folder, "cek_pc_b.py"), encoding="utf-8") as f:
        v_b = cek_pc.versi_b_dari_kode(f.read())
    assert cek_pc.versi_tuple(v_b) >= cek_pc.versi_tuple(cek_pc.__version__), v_b

    # ---- 2) alamat CDN diberi penanda segar hanya saat diminta ----
    urls = cek_pc.url_file("tes.txt")
    assert all("segarkan=" not in u for u in urls), urls
    urls = cek_pc.url_file("tes.txt", segarkan=True)
    assert all("segarkan=" not in u for u in urls[:2]), urls   # raw tetap polos
    assert "segarkan=" in urls[2] and "cdn.jsdelivr.net" in urls[2], urls

    kode_a = '__version__ = "9.9"\n'                    # versi baru di repo
    kode_b_lama = 'X = 1\n'                             # tanpa penanda = tua
    kode_b_baru = 'CEK_PC_B_VERSI = "9.9"\n'

    # ---- 3) pembaruan MENOLAK pasangan yang tidak seumur ----
    # (tidak ada yang ditulis - cek_pc.py di folder ini tak tersentuh)
    panggilan = []
    asli_ambil = cek_pc.ambil_dari_repo
    asli_file = cek_pc.__file__
    asli_base = cek_pc.BASE_DIR
    try:
        with tempfile.TemporaryDirectory() as tmp:
            cek_pc.__file__ = os.path.join(tmp, "cek_pc.py")
            cek_pc.BASE_DIR = tmp

            def ambil_basi(nama, timeout=15.0, segarkan=False):
                panggilan.append((nama, segarkan))
                return {"cek_pc.py": kode_a,
                        "cek_pc_b.py": kode_b_lama}.get(nama)
            cek_pc.ambil_dari_repo = ambil_basi
            assert cek_pc.terapkan_pembaruan("9.9") is False   # ditolak
            # dicoba ulang dengan sumber segar sebelum menyerah
            assert panggilan == [("cek_pc.py", False),
                                 ("cek_pc_b.py", False),
                                 ("cek_pc_b.py", True)], panggilan
            assert not os.path.exists(os.path.join(tmp, "cek_pc.py")), \
                "tidak boleh ada yang terpasang saat pasangan ditolak"

            # ---- 4) percobaan kedua memberi pasangan segar: dipasang ----
            panggilan[:] = []

            def ambil_pulih(nama, timeout=15.0, segarkan=False):
                panggilan.append((nama, segarkan))
                if nama == "cek_pc.py":
                    return kode_a
                return kode_b_baru if segarkan else kode_b_lama
            cek_pc.ambil_dari_repo = ambil_pulih
            assert cek_pc.terapkan_pembaruan("9.9") is True    # diterima
            assert panggilan == [("cek_pc.py", False),
                                 ("cek_pc_b.py", False),
                                 ("cek_pc_b.py", True)], panggilan
            with open(os.path.join(tmp, "cek_pc.py"), encoding="utf-8") as f:
                assert f.read() == kode_a
            with open(os.path.join(tmp, "cek_pc_b.py"), encoding="utf-8") as f:
                assert f.read() == kode_b_baru

            # ---- 5) pemulihan sendiri saat menyala (paksa=True) ----
            berkas_b = os.path.join(tmp, "sub", "cek_pc_b.py")
            os.mkdir(os.path.dirname(berkas_b))
            with open(berkas_b, "w", encoding="utf-8") as f:
                f.write(kode_b_lama)                     # pasangan tua
            panggilan[:] = []

            def ambil_sehat(nama, timeout=15.0, segarkan=False):
                panggilan.append((nama, segarkan))
                assert segarkan, "pemulihan harus minta salinan segar"
                return 'CEK_PC_B_VERSI = "%s"\n' % cek_pc.__version__
            cek_pc.ambil_dari_repo = ambil_sehat
            assert cek_pc.pastikan_cek_pc_b(berkas_b, paksa=True) is True
            with open(berkas_b, encoding="utf-8") as f:
                assert "CEK_PC_B_VERSI" in f.read()
            with open(berkas_b + ".lama", encoding="utf-8") as f:   # cadangan
                assert f.read() == kode_b_lama

            # pasangan tanpa paksa: berkas yang ada tak diganggu
            panggilan[:] = []
            assert cek_pc.pastikan_cek_pc_b(berkas_b) is True
            assert panggilan == [], panggilan

            # pemulihan gagal (repo masih basi): berkas lama bertahan
            cek_pc.ambil_dari_repo = ambil_basi
            assert cek_pc.pastikan_cek_pc_b(berkas_b, paksa=True) is False
            with open(berkas_b, encoding="utf-8") as f:
                assert "CEK_PC_B_VERSI" in f.read()
    finally:
        cek_pc.ambil_dari_repo = asli_ambil
        cek_pc.__file__ = asli_file
        cek_pc.BASE_DIR = asli_base

    print("Cek fitur v1.12.2 (pasangan berkas selalu seumur) lulus.")'''),

(r'''    tes_v1_11()
    print("Semua cek lulus.")''',
 r'''    tes_v1_11()
    tes_v1_12_2()
    print("Semua cek lulus.")'''),

    ],

    "README.md": [

(r'''v1.12 - kartu "Kesehatan Komponen" di dashboard: satu kesimpulan''',

r'''v1.12.2 - kartu "Kesehatan Komponen" tidak pernah hilang lagi: penyebab
fitur kesehatan tidak muncul di sebagian PC (padahal versi sudah
terbaru) ditemukan - pasangan berkas program tidak seumur (cek_pc.py
baru tapi cek_pc_b.py yang menggambar dashboard masih lama, akibat
unduhan dari cache CDN yang basi). Pembaruan kini memeriksa pasangan
berkas seumur sebelum memasang (tidak pernah terpasang setengah),
pasangan yang salah diperbaiki sendiri saat program menyala, dan
halaman dashboard memuat ulang dirinya begitu program diperbarui.

v1.12 - kartu "Kesehatan Komponen" di dashboard: satu kesimpulan'''),

    ],
}

for nama, pasangan in GANTI.items():
    with open(nama, encoding="utf-8") as f:
        src = f.read()
    for lama, baru in pasangan:
        if src.count(lama) != 1:
            sys.exit("[X] %s: penanda tidak unik / tidak ada: %r..." % (nama, lama[:70]))
        src = src.replace(lama, baru)
    with open(nama, "w", encoding="utf-8", newline="") as f:
        f.write(src)
    if nama.endswith(".py"):
        compile(src, nama, "exec")

cek = open("cek_pc.py", encoding="utf-8").read()
assert re.search(r'^__version__ = "1.12.2"$', cek, re.M), "versi belum 1.12.2"
assert 'CEK_PC_B_VERSI = "1.12.2"' in open("cek_pc_b.py", encoding="utf-8").read(), \
    "cek_pc_b.py tanpa penanda usia"
print("[ok] v1.12.2 diterapkan: cek_pc.py, test_cek_pc.py, README.md")
