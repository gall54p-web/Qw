# ==================================================================
#  cek_pc_b.py v1.13.0 - penanda pasangan (stub perakit)
# ==================================================================
# Berkas ini HANYA penanda usia pasangan bagi pembaruan v1.12.2:
# berisi CEK_PC_B_VERSI = "1.13.0" supaya pasangan berkas dianggap
# seumur dan pembaruan boleh dipasang. Isi PENUH cek_pc_b.py v1.13.0
# dirangkai oleh cek_pc.py (pemasang v1.13.0) dari berkas patch di
# GitHub. Bila berkas ini terlanjur dipakai padahal cek_pc.py sudah
# versi utuh, ia merakit sendiri cek_pc_b.py v1.13.0 lalu memuatnya.
CEK_PC_B_VERSI = "1.13.0"
_STUB_V1130 = True

import ast as _ast
import os as _os
import urllib.request as _ur

_BASE = _os.path.dirname(_os.path.abspath(__file__))
_OWNER = "gall54p-web"
_CD = int(__import__("time").time())
_BERKAS_PATCH = ["terapkan_v1130.py", "terapkan_v1130_b.py",
                 "terapkan_v1130_c.py", "terapkan_v1130_d.py",
                 "terapkan_v1130_e.py", "terapkan_v1130_f.py",
                 "terapkan_v1130_g.py"]


def _unduh(url):
    try:
        req = _ur.Request(url, headers={"User-Agent": "CekPC/1.13.0"})
        buka = _ur.build_opener(_ur.ProxyHandler({})).open
        with buka(req, timeout=45.0) as r:
            return r.read().decode("utf-8")
    except Exception:
        return None


def _dari_repo(nama, ref):
    for url in (
        "https://raw.githubusercontent.com/%s/Qw/%s/%s" % (_OWNER, ref, nama),
        "https://raw.githubusercontent.com/%s/CPU/%s/%s" % (_OWNER, ref, nama),
        "https://cdn.jsdelivr.net/gh/%s/CPU@%s/%s?segarkan=%d"
        % (_OWNER, ref, nama, _CD),
    ):
        isi = _unduh(url)
        if isi:
            return isi
    return None


def _ganti_dari(teks):
    try:
        for s in _ast.parse(teks).body:
            if (isinstance(s, _ast.Assign)
                    and getattr(s.targets[0], "id", "") == "GANTI"):
                return _ast.literal_eval(s.value)
    except Exception:
        pass
    return None


def _pasang_sendiri():
    """Rakit cek_pc_b.py v1.13.0 utuh lalu ganti berkas ini.

    Kembalikan True hanya bila cek_pc_b.py di folder ini SUDAH
    diganti berkas utuh (tidak pernah bila masih stub - supaya
    pemanggil tidak memuat stub ini berulang-ulang).
    """
    gabung = {}
    for nama in _BERKAS_PATCH:
        data = _ganti_dari(_dari_repo(nama, "main") or "")
        if not data:
            return False
        for k, v in data.items():
            gabung.setdefault(k, []).extend(v)
    jalur = _os.path.join(_BASE, "cek_pc_b.py")
    # 1) cek_pc_b.py saat ini sudah utuh? (bukan stub ini)
    try:
        with open(jalur, encoding="utf-8") as f:
            kini = f.read()
        if ('CEK_PC_B_VERSI = "1.13.0"' in kini
                and "_STUB_V1130" not in kini):
            return True                  # sudah utuh: tidak perlu apa-apa
    except (OSError, UnicodeDecodeError):
        kini = None
    # 2) dasar v1.12.2: cadangan .lama di folder ini
    dasar = None
    varian = "cek_pc_b.py"
    try:
        with open(jalur + ".lama", encoding="utf-8") as f:
            k = f.read()
        if 'CEK_PC_B_VERSI = "1.12.2"' in k and "_STUB_V1130" not in k:
            dasar = k
            varian = "cek_pc_b.py" if "belum seumur" in k else "cek_pc_b.py.cpu"
    except (OSError, UnicodeDecodeError):
        pass
    # 3) dasar v1.12.2: unduhan dari riwayat commit GitHub
    if dasar is None:
        dasar = _dari_repo("cek_pc_b.py", "2aec77a")
        if not dasar:
            dasar = _dari_repo("cek_pc_b.py", "18017338")
        if not dasar or 'CEK_PC_B_VERSI = "1.12.2"' not in dasar:
            return False
        varian = "cek_pc_b.py" if "belum seumur" in dasar else "cek_pc_b.py.cpu"
    if varian not in gabung:
        return False
    kode = dasar
    for lama, baru in gabung[varian]:
        if kode.count(lama) != 1:
            return False
        kode = kode.replace(lama, baru)
    try:
        compile(kode, "cek_pc_b.py", "exec")
    except SyntaxError:
        return False
    if 'CEK_PC_B_VERSI = "1.13.0"' not in kode or "_STUB_V1130" in kode:
        return False
    with open(jalur + ".baru", "w", encoding="utf-8", newline="") as f:
        f.write(kode)
    _os.replace(jalur + ".baru", jalur)
    return True


# Dipanggil lewat exec() oleh cek_pc.py utuh maupun langsung:
# pastikan berkas utuh ada sebelum program benar-benar berjalan.
_berkas_ini = _os.path.join(_BASE, "cek_pc_b.py")
_utuh = False
try:
    with open(_berkas_ini, encoding="utf-8") as _f:
        _isi = _f.read()
    _utuh = ('_STUB_V1130' not in _isi
             and 'CEK_PC_B_VERSI = "1.13.0"' in _isi)
except (OSError, UnicodeDecodeError):
    _utuh = False
if not _utuh:
    for _coba in range(3):
        if _pasang_sendiri():
            with open(_berkas_ini, encoding="utf-8") as _f:
                exec(compile(_f.read(), _berkas_ini, "exec"))
            raise SystemExit(0)
        __import__("time").sleep(20)
    print("[X] cek_pc_b.py v1.13.0 belum bisa dirakit - periksa")
    print("    internet lalu jalankan lagi MULAI_CEK_PC.bat.")
    raise SystemExit(1)
