"""Cek cepat bagian penting cek_pc.py:  python test_cek_pc.py"""
import base64
import hashlib
import json
import os
import socket
import sys
import tempfile
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cek_pc


def sensor(nama, nilai, jenis="Temperature"):
    return {"Text": nama, "Type": jenis, "Value": nilai, "RawValue": nilai, "Children": []}


def alat(nama, hid, *isi):
    return {"Text": nama, "HardwareId": hid,
            "Children": [{"Text": "Temperatures", "Children": list(isi)}]}


# bentuk data.json LibreHardwareMonitor; desimal koma = Windows bahasa Indonesia
DATA = {"Text": "Sensor", "Children": [{"Text": "PC", "Children": [
    alat("Samsung SSD 970", "/nvme/0", sensor("Temperature", "38,0 \u00b0C"),
         sensor("Warning Temperature", "85,0 \u00b0C"), sensor("Critical Temperature", "90,0 \u00b0C")),
    alat("GeForce GTX", "/gpu-nvidia/0", sensor("GPU Core", "51.5 \u00b0C")),
    alat("Intel Core i5", "/intelcpu/0", sensor("CPU Package", "62,4 \u00b0C"),
         sensor("CPU Core #1 Distance to TjMax", "40,0 \u00b0C"),
         sensor("CPU Total", "12,0 %", "Load")),
    alat("Nuvoton", "/lpc/nct", sensor("Temperature #3", "127,0 \u00b0C"),
         sensor("Temperature #4", " \u00b0C")),
]}]}
HARAPAN = [{"label": "CPU Package", "value": 62.4},
           {"label": "GPU Core", "value": 51.5},
           {"label": "Samsung SSD 970", "value": 38.0}]


def sha(teks):
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


class LHMPalsu(BaseHTTPRequestHandler):
    """Meniru cek kata sandi LHM 0.9.6: dibandingkan SHA256(isi config)."""
    hash_sandi = ""
    data = DATA

    def do_GET(self):
        auth = self.headers.get("Authorization", "")
        _, _, sandi = base64.b64decode(auth[6:]).decode("utf-8").partition(":")
        ok = sha(sandi) == self.hash_sandi
        self.send_response(200 if ok else 401)
        self.end_headers()
        self.wfile.write(json.dumps(self.data).encode("utf-8") if ok else b"401")

    def log_message(self, *args):
        pass


def isi_config():
    return {e.get("key"): e.get("value") for e in ET.parse(cek_pc.LHM_CONFIG).getroot().iter("add")}


def tes_v1_2():
    # ---- pembandingan versi ----
    assert cek_pc.versi_tuple("1.10") > cek_pc.versi_tuple("1.9"), "1.10 harus > 1.9"
    assert cek_pc.versi_tuple("1.2") == cek_pc.versi_tuple("1.2")
    assert cek_pc.versi_tuple("0.9") < cek_pc.versi_tuple("1.0")

    # ---- pembacaan config_telegram.txt ----
    with tempfile.TemporaryDirectory() as tmp:
        berkas = os.path.join(tmp, "config_telegram.txt")
        with open(berkas, "w", encoding="utf-8") as f:
            f.write("# komentar\n\nTOKEN = abc123 \nchat_id=194\nlain=x\n")
        cek_pc.TELEGRAM_FILE = berkas
        cfg = cek_pc.baca_config_telegram()
        assert cfg.get("token") == "abc123", cfg
        assert cfg.get("chat_id") == "194", cfg
        # config hilang -> dibuatkan contoh kosong
        cek_pc.TELEGRAM_FILE = os.path.join(tmp, "baru.txt")
        assert cek_pc.baca_config_telegram() == {}
        assert os.path.isfile(cek_pc.TELEGRAM_FILE)
        with open(cek_pc.TELEGRAM_FILE, encoding="utf-8") as f:
            assert "token=" in f.read()
        cek_pc.TELEGRAM_FILE = os.path.join(
            os.path.dirname(os.path.abspath(cek_pc.__file__)), "config_telegram.txt")

    # ---- susunan pesan alamat ----
    port_lama, tun_lama = cek_pc.PORT, cek_pc.TUNNEL_URL
    cek_pc.PORT = 8000
    cek_pc.TUNNEL_URL = "https://coba-cek.trycloudflare.com"
    teks = cek_pc.pesan_alamat("192.168.1.5")
    assert "192.168.1.5" in teks, teks
    assert "http://192.168.1.5:8000" in teks, teks
    assert "coba-cek.trycloudflare.com" in teks, teks
    teks2 = cek_pc.pesan_alamat("127.0.0.1")
    assert "Satu Wi-Fi" not in teks2, teks2
    # pesan saat mulai memuat versi (v1.4: alamat internet "menyusul")
    st = {"hostname": "PC-KU", "os": "Windows 11"}
    cek_pc.TUNNEL_URL = None
    pm = cek_pc.pesan_mulai(st, "192.168.1.5")
    assert cek_pc.__version__ in pm and "PC-KU" in pm and "menyusul" in pm, pm
    cek_pc.PORT, cek_pc.TUNNEL_URL = port_lama, tun_lama

    # ---- alamat repo pembaruan ----
    for u in cek_pc.url_file("version.txt"):
        assert u.endswith("/version.txt") and ("raw.githubusercontent.com" in u
                                               or "jsdelivr" in u), u

    print("Cek fitur v1.2 (Telegram + pembaruan) lulus.")


def tes_v1_4():
    # ---- pesan mulai: internet "menyusul", bukan "belum tersedia" ----
    port_lama, tun_lama = cek_pc.PORT, cek_pc.TUNNEL_URL
    cek_pc.PORT = 8000
    cek_pc.TUNNEL_URL = None
    pm = cek_pc.pesan_mulai({"hostname": "PC-KU", "os": "Windows 11"}, "192.168.1.5")
    assert "menyusul" in pm and "belum tersedia" not in pm, pm
    cek_pc.TUNNEL_URL = "https://baru-cek.trycloudflare.com"
    pm = cek_pc.pesan_mulai({}, "192.168.1.5")
    assert "baru-cek" in pm, pm
    cek_pc.PORT, cek_pc.TUNNEL_URL = port_lama, tun_lama

    # ---- telegram: kirim hanya saat alamat berubah (lewat telegram_loop,
    #      sejak v1.8 pengiriman tidak lagi dari thread monitor) ----
    terkirim = []
    asli_kirim = cek_pc.kirim_telegram

    def kirim_palsu(teks):
        terkirim.append(teks)
        return True

    cek_pc.kirim_telegram = kirim_palsu
    tg_lama = dict(cek_pc.TG)
    try:
        cek_pc.TG.update({"token": "t", "chat": "1", "on": True, "siap": True,
                          "last_key": ("192.168.1.5", None), "last_time": 0.0,
                          "err_time": 0.0, "mulai_terkirim": True,
                          "kirim_ip": "192.168.1.5", "kirim_key": None})
        cek_pc.TUNNEL_URL = "https://baru-cek.trycloudflare.com"
        cek_pc.telegram_alamat("192.168.1.5")       # catat alamat baru
        assert cek_pc.TG["kirim_key"] == ("192.168.1.5", cek_pc.TUNNEL_URL)
        cek_pc.telegram_kirim_pesanan()             # kunci berubah -> kirim
        assert len(terkirim) == 1 and "baru-cek" in terkirim[0], terkirim
        cek_pc.telegram_kirim_pesanan()             # kunci sama -> jangan dobel
        assert len(terkirim) == 1, terkirim
    finally:
        cek_pc.kirim_telegram = asli_kirim
        cek_pc.TG.clear()
        cek_pc.TG.update(tg_lama)
        cek_pc.TUNNEL_URL = tun_lama

    # ---- umur maksimal cloudflared: 120 hari ----
    assert cek_pc.CLOUDFLARED_MAKS_UMUR == 120 * 86400.0

    # ---- browser tidak dibuka otomatis lagi ----
    sumber = open(cek_pc.__file__, encoding="utf-8").read()
    assert "webbrowser" not in sumber, "pembuka browser harus dihapus"
    print("Cek fitur v1.4 (telegram cepat, tanpa browser otomatis) lulus.")


def tes_v1_3():
    # ---- analisa 24 jam: pencatatan & ringkasan ----
    data = cek_pc.analisa_baru()
    assert data["bucket"] == {} and data["lapor_hari"] == ""
    now = 999997200                      # jam genap (habis dibagi 3600)
    assert now % 3600 == 0
    cek_pc.analisa_catat(data, {"game.exe": {"cpu": 50.0, "mem": 4 * 1024 ** 3},
                                "chrome.exe": {"cpu": 10.0, "mem": 2 * 1024 ** 3}}, now + 60)
    cek_pc.analisa_catat(data, {"chrome.exe": {"cpu": 30.0, "mem": 2 * 1024 ** 3}}, now + 120)
    cek_pc.analisa_catat(data, {"chrome.exe": {"cpu": 20.0, "mem": 3 * 1024 ** 3}}, now + 3700)
    r = cek_pc.analisa_ringkas(data, now + 7200)
    assert r["jam"] == 2, r
    assert r["cpu"][0]["name"] == "game.exe" and r["cpu"][0]["avg"] == 50.0, r["cpu"]
    krom = [x for x in r["cpu"] if x["name"] == "chrome.exe"][0]
    assert abs(krom["avg"] - 20.0) < 0.1 and krom["puncak"] == 30.0, krom
    assert krom["aktif"] == 2 and r["cpu"][0]["aktif"] == 1
    mem = [x for x in r["ram"] if x["name"] == "chrome.exe"][0]
    assert abs(mem["avg"] - (7 / 3.0) * 1024 ** 3) < 1024 ** 2, mem
    # bucket lebih tua dari 24 jam dibuang
    cek_pc.analisa_bersihkan(data, now + 30 * 3600)
    assert data["bucket"] == {}
    # teks laporan memuat nama aplikasi & ukuran terformat
    teks = cek_pc.analisa_teks(r, "PC-KU")
    assert "game.exe" in teks and "chrome.exe" in teks and "PC-KU" in teks, teks
    assert "GB" in teks, teks
    # fmt_size
    assert cek_pc.fmt_size(500) == "500 B" and cek_pc.fmt_size(1536) == "1.5 KB"
    assert cek_pc.fmt_size(2 * 1024 ** 3) == "2.0 GB"
    print("Cek fitur v1.3 (analisa 24 jam) lulus.")


def tes_v1_5():
    # ---- perbaikan grafik: penampung riwayat CPU/RAM tidak lagi bermasalah ----
    with tempfile.TemporaryDirectory() as tmp:
        alamat_lama = {}
        for nama in ("ANALISA_FILE", "LAPORAN_FILE", "ADDR_FILE", "QR_FILE"):
            alamat_lama[nama] = getattr(cek_pc, nama)
            setattr(cek_pc, nama, os.path.join(tmp, nama + ".txt"))
        try:
            m = cek_pc.Monitor()
            # dulu hist_cpu/hist_ram maxlen-nya 0 (bug: grafik tak pernah jalan)
            assert m.hist_t.maxlen == m.hist_cpu.maxlen == m.hist_ram.maxlen > 0, \
                (m.hist_t.maxlen, m.hist_cpu.maxlen, m.hist_ram.maxlen)
            m._tick()
            assert len(m.hist_t) == len(m.hist_cpu) == len(m.hist_ram) == 1
            h = m.history()
            assert h["now"] > 0, h
            assert len(h["t"]) == len(h["cpu"]) == len(h["ram"]) == 1, h
        finally:
            for nama, nilai in alamat_lama.items():
                setattr(cek_pc, nama, nilai)

    # ---- config_github.txt: dibaca dan dibuatkan contoh bila belum ada ----
    with tempfile.TemporaryDirectory() as tmp:
        berkas = os.path.join(tmp, "config_github.txt")
        with open(berkas, "w", encoding="utf-8") as f:
            f.write("# contoh\n\nTOKEN = ghp_abc123 \nlain=x\n")
        cek_pc.GITHUB_FILE = berkas
        assert cek_pc.baca_config_github() == {"token": "ghp_abc123"}
        cek_pc.GITHUB_FILE = os.path.join(tmp, "baru.txt")
        assert cek_pc.baca_config_github() == {}
        assert os.path.isfile(cek_pc.GITHUB_FILE)
        with open(cek_pc.GITHUB_FILE, encoding="utf-8") as f:
            assert "token=" in f.read()
        cek_pc.GITHUB_FILE = os.path.join(
            os.path.dirname(os.path.abspath(cek_pc.__file__)), "config_github.txt")

    # ---- urutan sumber pembaruan: repo utama (Qw) dulu, lalu cadangan (CPU) ----
    urls = cek_pc.url_file("version.txt")
    assert urls[0].endswith("/gall54p-web/Qw/main/version.txt"), urls
    assert any("/gall54p-web/CPU/" in u for u in urls[1:]), urls
    assert all(u.endswith("/version.txt") for u in urls), urls

    # ---- token hanya terkirim ke github, tidak ke layanan lain ----
    class Tangkap:
        def __init__(self):
            self.headers = None

        def open(self, req, timeout=None):
            self.headers = dict(req.headers)

            class R:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self):
                    return b"1.5"

            return R()

    tangkap = Tangkap()
    asli_opener = urllib.request.build_opener
    token_lama = cek_pc.GH["token"]
    try:
        cek_pc.GH["token"] = "ghp_rahasia"
        urllib.request.build_opener = lambda *a, **k: tangkap
        cek_pc.ambil_teks("https://raw.githubusercontent.com/gall54p-web/Qw/main/version.txt")
        assert tangkap.headers.get("Authorization") == "Bearer ghp_rahasia", tangkap.headers
        cek_pc.ambil_teks("https://cdn.jsdelivr.net/gh/gall54p-web/CPU@main/version.txt")
        assert "Authorization" not in tangkap.headers, tangkap.headers
    finally:
        cek_pc.GH["token"] = token_lama
        urllib.request.build_opener = asli_opener
    print("Cek fitur v1.5 (grafik + repo privat) lulus.")


def tes_v1_6():
    # ---- adalah_cekpc: mengenali cek_pc.py, folder mana pun ----
    class Palsu:
        def __init__(self, cmd):
            self.cmd = cmd

        def cmdline(self):
            return self.cmd

    assert cek_pc.adalah_cekpc(Palsu(["python", "cek_pc.py"]))
    assert cek_pc.adalah_cekpc(
        Palsu(["python", os.path.join("folder", "cek_pc.py"), "--latar"]))
    assert not cek_pc.adalah_cekpc(Palsu(["python", "test_cek_pc.py"]))
    assert not cek_pc.adalah_cekpc(Palsu(["python", "cek_pc.py.lama"]))
    assert not cek_pc.adalah_cekpc(Palsu(["python", "program_lain.py"]))

    # ---- port sibuk: pulih otomatis (pindah port), bukan gagal ----
    penahan = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    penahan.bind(("0.0.0.0", 0))
    penahan.listen(1)
    port_sibuk = penahan.getsockname()[1]

    class Args:
        pass

    a = Args()
    a.port = port_sibuk
    httpd = cek_pc.ikat_port(a)
    try:
        assert httpd is not None, "ikat_port gagal padahal harus pindah port"
        assert a.port == port_sibuk + 1, (a.port, port_sibuk)
        assert httpd.server_address[1] == port_sibuk + 1
        # pemegang port teridentifikasi (Windows) atau tak diketahui (Linux)
        p = cek_pc.pemegang_port(port_sibuk)
        assert p is None or p.pid == os.getpid(), p
    finally:
        httpd.server_close()
        penahan.close()

    # ---- port bebas: dipakai apa adanya ----
    s = socket.socket()
    s.bind(("0.0.0.0", 0))
    port_bebas = s.getsockname()[1]
    s.close()
    a2 = Args()
    a2.port = port_bebas
    httpd2 = cek_pc.ikat_port(a2)
    try:
        assert httpd2 is not None and a2.port == port_bebas, (a2.port, port_bebas)
    finally:
        httpd2.server_close()

    # ---- simpan_args menyimpan port yang benar-benar dipakai ----
    with tempfile.TemporaryDirectory() as tmp:
        berkas = os.path.join(tmp, "args.json")
        asli_argv, asli_file = sys.argv, cek_pc.ARGS_FILE
        cek_pc.ARGS_FILE = berkas
        try:
            sys.argv = ["cek_pc.py", "--background", "--internet"]
            cek_pc.simpan_args(8017)          # tidak ada --port -> ditambahkan
            assert json.load(open(berkas))[-2:] == ["--port", "8017"]
            sys.argv = ["cek_pc.py", "--port", "8000", "--latar"]
            cek_pc.simpan_args(8017)          # --port lama -> diganti
            assert json.load(open(berkas)) == ["--port", "8017", "--latar"]
        finally:
            sys.argv = asli_argv
            cek_pc.ARGS_FILE = asli_file
    print("Cek fitur v1.6 (pemulihan port otomatis) lulus.")


def tes_v1_7():
    # ---- grafik 24 jam: satu titik = rata-rata sampel 5 detik per menit ----
    with tempfile.TemporaryDirectory() as tmp:
        alamat_lama = {}
        for nama in ("ANALISA_FILE", "LAPORAN_FILE", "ADDR_FILE", "QR_FILE"):
            alamat_lama[nama] = getattr(cek_pc, nama)
            setattr(cek_pc, nama, os.path.join(tmp, nama + ".txt"))
        try:
            m = cek_pc.Monitor()
            m.catat_menit(600, 10.0, 20.0)      # menit ke-10, sampel 1
            m.catat_menit(630, 30.0, 40.0)      # menit ke-10, sampel 2
            m.catat_menit(660, 50.0, 60.0)      # menit ke-11 (menit 10 selesai)
            assert list(m.hist_t24) == [600], list(m.hist_t24)
            assert m.hist_cpu24[0] == 20.0 and m.hist_ram24[0] == 30.0   # rata-rata
            h = m.history()
            # menit yang sedang berjalan ikut tampil (sementara)
            assert h["t24"] == [600, 660] and h["cpu24"] == [20.0, 50.0], h
            assert h["ram24"] == [30.0, 60.0], h
            # tampilan 60 menit tetap tersedia (titik 5 detik)
            assert len(h["t"]) == len(h["cpu"]) == len(h["ram"])
            # penampung 24 jam tidak melebihi 24 jam + cadangan
            for i in range(1450):
                m.catat_menit(720 + i * 60, 1.0, 2.0)
            assert len(m.hist_t24) == m.hist_t24.maxlen == cek_pc.HISTORY24_MINUTES + 2
            assert m.hist_t24[0] > 600            # yang paling tua sudah terbuang
        finally:
            for nama, nilai in alamat_lama.items():
                setattr(cek_pc, nama, nilai)

    # ---- .NET Framework: hasil baca berupa angka atau tak diketahui ----
    rel = cek_pc.dotnet_release()
    assert rel is None or isinstance(rel, int), rel
    assert cek_pc.DOTNET_MIN == 461808

    # ---- setup_suhu kini melaporkan berhasil/tidak (exit code .bat) ----
    # (nomor versi dicek di tes_v1_7_1)
    print("Cek fitur v1.7 (grafik 24 jam + deteksi .NET) lulus.")


def tes_v1_7_1():
    """Perbaikan untuk PC yang internetnya lama siapnya (v1.7.1)."""
    import collections
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 8), cek_pc.__version__

    # ---- 1) alamat IP tetap dicoba dikirim ke Telegram walau IP tidak
    #         berubah sama sekali (dulu: pesan yang gagal saat menyala tidak
    #         pernah dicoba lagi -> bot tidak pernah memberi alamat IP).
    #         Sejak v1.8 pengirimannya dikerjakan telegram_loop; monitor
    #         hanya mencatat alamat yang harus sampai. ----
    panggilan = {"n": 0, "internet": False}
    pesan_terkirim = []
    asli_kirim = cek_pc.kirim_telegram
    asli_TG = dict(cek_pc.TG)
    asli_local_ip = cek_pc.local_ip

    def kirim_palsu(teks):
        panggilan["n"] += 1
        pesan_terkirim.append(teks)
        return panggilan["internet"]

    cek_pc.kirim_telegram = kirim_palsu
    try:
        with tempfile.TemporaryDirectory() as tmp:
            cek_pc.ADDR_FILE = os.path.join(tmp, "alamat_ip.txt")
            cek_pc.QR_FILE = os.path.join(tmp, "qr.png")
            cek_pc.TG.update(on=True, siap=True, token="x", chat="123",
                             last_key=None, last_time=0.0, err_time=0.0,
                             mulai_terkirim=False, kirim_ip=None, kirim_key=None)
            cek_pc.local_ip = lambda: "192.168.1.5"   # IP TIDAK berubah-ubah
            m = cek_pc.Monitor()
            m.update_address()                 # catat alamat; belum ada kirim
            assert cek_pc.TG["kirim_key"] == ("192.168.1.5", None), cek_pc.TG
            assert panggilan["n"] == 0, panggilan
            cek_pc.telegram_kirim_pesanan()    # pesan pertama: internet belum siap
            assert panggilan["n"] == 1, panggilan
            cek_pc.telegram_kirim_pesanan()    # masih dalam jeda 30 detik
            assert panggilan["n"] == 1, panggilan
            cek_pc.TG["last_time"] = 0.0       # 30 detik telah lewat
            cek_pc.telegram_kirim_pesanan()    # v1.7 berhenti di sini; dicoba lagi
            assert panggilan["n"] == 2, panggilan
            panggilan["internet"] = True       # internet akhirnya siap
            cek_pc.TG["last_time"] = 0.0
            cek_pc.telegram_kirim_pesanan()
            assert panggilan["n"] == 3, panggilan
            assert cek_pc.TG["mulai_terkirim"], cek_pc.TG
            assert cek_pc.TG["last_key"] == ("192.168.1.5", None), cek_pc.TG
            cek_pc.TG["last_time"] = 0.0
            cek_pc.telegram_kirim_pesanan()    # sudah terkirim: tidak mengirim lagi
            assert panggilan["n"] == 3, panggilan
            # alamat internet akhirnya siap (tunnel jalan) -> kabari lagi
            cek_pc.TUNNEL_URL = "https://baru-cek.trycloudflare.com"
            m.update_address()
            cek_pc.TG["last_time"] = 0.0
            cek_pc.telegram_kirim_pesanan()
            assert panggilan["n"] == 4 and "baru-cek" in pesan_terkirim[-1], pesan_terkirim
    finally:
        cek_pc.kirim_telegram = asli_kirim
        cek_pc.local_ip = asli_local_ip
        cek_pc.TUNNEL_URL = None
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 2) IP lokal tetap diketahui walau rute internet belum ada
    #         (diambil dari kartu Wi-Fi/LAN) ----
    class SoketGagal:
        def __init__(self, *a, **k):
            pass

        def connect(self, *a, **k):
            raise OSError("belum ada rute internet")

        def close(self):
            pass

    Kartu = collections.namedtuple("Kartu", ["family", "address"])
    asli_socket = cek_pc.socket.socket
    asli_nia = cek_pc.psutil.net_if_addrs
    try:
        cek_pc.socket.socket = SoketGagal
        cek_pc.psutil.net_if_addrs = lambda: {
            "Loopback": [Kartu(cek_pc.socket.AF_INET, "127.0.0.1")],
            "Wi-Fi": [Kartu(cek_pc.socket.AF_INET, "192.168.1.5")],
            "Bluetooth": [Kartu(cek_pc.socket.AF_INET, "169.254.7.7")],
        }
        assert cek_pc.local_ip() == "192.168.1.5", cek_pc.local_ip()
        cek_pc.psutil.net_if_addrs = lambda: {}   # tidak ada kartu aktif
        assert cek_pc.local_ip() == "127.0.0.1"
    finally:
        cek_pc.socket.socket = asli_socket
        cek_pc.psutil.net_if_addrs = asli_nia

    # ---- 3) mode "hanya siapkan": unduh file sensor TANPA jendela izin;
    #         .NET terlalu lama -> tidak mengunduh; file jadi -> bisa dijalankan ----
    asli = {n: getattr(cek_pc, n) for n in ("IS_WINDOWS", "lhm_proses",
                                            "dotnet_release", "unduh_lhm",
                                            "atur_lhm", "SUHU_SEBAB")}
    asli_startfile = getattr(os, "startfile", None)
    unduh_panggil = []
    nyala = {"dipanggil": False}
    try:
        cek_pc.IS_WINDOWS = True
        cek_pc.lhm_proses = lambda: None
        cek_pc.unduh_lhm = lambda hening=False: unduh_panggil.append(hening) or True
        cek_pc.atur_lhm = lambda: None

        def startfile_palsu(jalur):
            nyala["dipanggil"] = True
        os.startfile = startfile_palsu            # hanya di Windows; aman di uji

        # .NET 4.7.2 belum terpasang: berhenti, file tidak diunduh
        cek_pc.dotnet_release = lambda: 460000
        assert cek_pc.setup_suhu(otomatis=True, hanya_siapkan=True) is False
        assert cek_pc.SUHU_SEBAB == "dotnet" and unduh_panggil == []

        # .NET terpasang, internet belum siap lalu berhasil: file disiapkan
        # TANPA menjalankan LHM (tidak memunculkan jendela izin)
        cek_pc.dotnet_release = lambda: 461808
        assert cek_pc.setup_suhu(otomatis=True, hanya_siapkan=True) is True
        assert unduh_panggil == [True] and not nyala["dipanggil"]
        assert cek_pc.SUHU_SEBAB == ""     # sebab lama ('dotnet') sudah bersih

        # mode penuh: kini LHM memang dijalankan
        assert cek_pc.setup_suhu(otomatis=True) is True
        assert nyala["dipanggil"]
    finally:
        for n, v in asli.items():
            setattr(cek_pc, n, v)
        if asli_startfile is None:
            del os.startfile
        else:
            os.startfile = asli_startfile

    # ---- 4) kotak Suhu menjelaskan bila file sensor belum terunduh ----
    asli2 = {n: getattr(cek_pc, n) for n in ("IS_WINDOWS", "SUHU_SEBAB",
                                             "baca_suhu_lhm", "ps_json")}
    try:
        cek_pc.IS_WINDOWS = True
        cek_pc.SUHU_SEBAB = "unduh"
        cek_pc.baca_suhu_lhm = lambda: ([], "mati")
        cek_pc.ps_json = lambda cmd, timeout=4.0: None
        m = cek_pc.Monitor()
        assert m.read_temperatures() == []
        assert "belum bisa diunduh" in m._temps_note, m._temps_note
    finally:
        for n, v in asli2.items():
            setattr(cek_pc, n, v)

    print("Cek fitur v1.7.1 (IP pasti terkirim + sensor suhu tangguh) lulus.")


def tes_v1_8():
    """v1.8: bot Telegram diam di satu PC, suhu mati di PC lain."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 8), cek_pc.__version__

    # ---- 1) config_telegram.txt hasil simpanan Notepad apa pun terbaca:
    #         UTF-8 with BOM dan "Unicode" (UTF-16) dulu membuat token
    #         tidak ketemu - bot diam total tanpa pesan error ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_tg_file = cek_pc.TELEGRAM_FILE
        asli_gh_file = cek_pc.GITHUB_FILE
        try:
            berkas = os.path.join(tmp, "config_telegram.txt")
            with open(berkas, "wb") as f:          # UTF-8 with BOM
                f.write("\ufeff# catatan\nTOKEN=abc123\nchat_id=194\n".encode("utf-8"))
            cek_pc.TELEGRAM_FILE = berkas
            cfg = cek_pc.baca_config_telegram()
            assert cfg.get("token") == "abc123" and cfg.get("chat_id") == "194", cfg

            with open(berkas, "wb") as f:          # "Unicode" = UTF-16 LE
                f.write("# catatan\nTOKEN=abc123\nchat_id=194\n".encode("utf-16"))
            cfg = cek_pc.baca_config_telegram()
            assert cfg.get("token") == "abc123" and cfg.get("chat_id") == "194", cfg

            with open(berkas, "wb") as f:          # ANSI
                f.write(b"token=abc123\r\nchat_id=194\r\n")
            cfg = cek_pc.baca_config_telegram()
            assert cfg.get("token") == "abc123" and cfg.get("chat_id") == "194", cfg

            ghp = os.path.join(tmp, "config_github.txt")
            with open(ghp, "wb") as f:             # BOM juga di config github
                f.write("\ufefftoken=ghp_x1\n".encode("utf-8"))
            cek_pc.GITHUB_FILE = ghp
            assert cek_pc.baca_config_github() == {"token": "ghp_x1"}
        finally:
            cek_pc.TELEGRAM_FILE = asli_tg_file
            cek_pc.GITHUB_FILE = asli_gh_file

    # ---- 2) kirim lewat proxy Windows bila koneksi langsung gagal ----
    urutan_coba = []

    class OpenerPalsu:
        def __init__(self, label, gagal=False):
            self.label, self.gagal = label, gagal

        def open(self, req, timeout=None):
            urutan_coba.append(self.label)
            if self.gagal:
                raise OSError("tidak ada rute ke internet")

            class R:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self):
                    return b'{"ok": true}'

            return R()

    asli_build = urllib.request.build_opener

    def build_palsu(*a, **k):
        # build_opener(ProxyHandler({})) = koneksi langsung; build_opener()
        # tanpa argumen = ikut proxy Windows. Koneksi langsung selalu gagal.
        return OpenerPalsu("langsung" if a else "sistem", gagal=bool(a))

    asli_TG = dict(cek_pc.TG)
    try:
        cek_pc.TG.update(on=True, token="t", chat="1", pakai_proxy=False,
                         err="", ok_time=0.0, err_time=0.0)
        cek_pc.TG["kunci"] = __import__("threading").Lock()
        urllib.request.build_opener = build_palsu
        assert cek_pc.kirim_telegram("tes") is True       # sukses lewat proxy
        assert urutan_coba == ["langsung", "sistem"], urutan_coba
        assert cek_pc.TG["pakai_proxy"] is True           # diingat
        urutan_coba.clear()
        cek_pc.kirim_telegram("tes2")
        assert urutan_coba == ["sistem"], urutan_coba     # proxy dicoba duluan
    finally:
        urllib.request.build_opener = asli_build
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 3) dua-duanya gagal -> sebab kegagalan tersimpan untuk status ----
    def build_gagal(*a, **k):
        return OpenerPalsu("gagal", gagal=True)

    try:
        cek_pc.TG.update(on=True, token="t", chat="1", pakai_proxy=False,
                         err="", ok_time=0.0, err_time=0.0)
        urllib.request.build_opener = build_gagal
        assert cek_pc.kirim_telegram("tes") is False
        assert "rute" in cek_pc.TG["err"], cek_pc.TG["err"]
    finally:
        urllib.request.build_opener = asli_build
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 4) status Telegram yang tampil di dashboard/alamat_ip.txt ----
    try:
        cek_pc.TG.update(on=False)
        assert "config_telegram.txt" in cek_pc.telegram_status()
        cek_pc.TG.update(on=True, err="", ok_time=1.0, chat="194")
        assert "terkirim" in cek_pc.telegram_status()
        cek_pc.TG.update(err="HTTP Error 401: Unauthorized")
        assert "401" in cek_pc.telegram_status()
        cek_pc.TG.update(err="", ok_time=0.0)
        assert "dicoba" in cek_pc.telegram_status()
    finally:
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 5) port 8085 dipakai program lain -> LHM otomatis pindah port ----
    penahan = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    penahan.bind(("127.0.0.1", 0))
    penahan.listen(1)
    port_sibuk = penahan.getsockname()[1]
    asli_lhm_port = cek_pc.LHM_PORT
    try:
        cek_pc.LHM_PORT = port_sibuk
        pilihan = cek_pc.port_lhm()
        assert pilihan != port_sibuk, pilihan     # tidak boleh menabrak
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port_bebas = s.getsockname()[1]
        s.close()
        cek_pc.LHM_PORT = port_bebas
        assert cek_pc.port_lhm() == port_bebas    # port bebas dipakai apa adanya
    finally:
        cek_pc.LHM_PORT = asli_lhm_port
        penahan.close()

    # ---- 6) LHM lama tidak bisa dihentikan (administrator) -> tetap
    #         dijalankan ulang dengan pengaturan benar, tidak menyerah ----
    class ProsesKeras:
        def terminate(self):
            raise OSError("access denied")

        def kill(self):
            raise OSError("access denied")

        def wait(self, timeout=None):
            raise OSError("access denied")

    dipanggil = {"atur": 0, "start": 0}
    asli = {n: getattr(cek_pc, n) for n in ("atur_lhm", "LHM_EXE")}
    asli_startfile = getattr(os, "startfile", None)

    def startfile_palsu(jalur, *a):
        dipanggil["start"] += 1

    try:
        cek_pc.atur_lhm = lambda: dipanggil.__setitem__("atur", dipanggil["atur"] + 1)
        cek_pc.LHM_EXE = "C:\\tidak\\ada\\LibreHardwareMonitor.exe"
        os.startfile = startfile_palsu
        assert cek_pc._restart_lhm(ProsesKeras()) is True
        assert dipanggil["atur"] == 1 and dipanggil["start"] == 1, dipanggil
    finally:
        for n, v in asli.items():
            setattr(cek_pc, n, v)
        if asli_startfile is None:
            del os.startfile
        else:
            os.startfile = asli_startfile

    # ---- 7) jadwal percobaan suhu: tidak berhenti di 3x ----
    m = cek_pc.Monitor()
    assert [m.saat_coba_suhu(k) for k in (1, 2, 3, 22, 42, 43, 100, 161, 162, 282)] \
        == [False, True, False, True, True, False, False, False, True, True]

    # ---- 8) config diisi SETELAH program jalan -> langsung aktif ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_tg_file = cek_pc.TELEGRAM_FILE
        asli_mtime = cek_pc.TG_MTIME
        asli_kirim = cek_pc.kirim_telegram
        terkirim = []
        try:
            berkas = os.path.join(tmp, "config_telegram.txt")
            with open(berkas, "w", encoding="utf-8") as f:
                f.write("token=\nchat_id=\n")            # masih kosong
            cek_pc.TELEGRAM_FILE = berkas
            cek_pc.TG_MTIME = os.stat(berkas).st_mtime
            cek_pc.TG.update(on=False, dari_cli=False)
            cek_pc.muat_ulang_telegram()
            assert cek_pc.TG["on"] is False              # belum diisi: tetap mati

            with open(berkas, "w", encoding="utf-8") as f:
                f.write("token=abc\nchat_id=194\n")      # diisi belakangan
            os.utime(berkas, (0, os.stat(berkas).st_mtime + 10))
            cek_pc.kirim_telegram = lambda t: terkirim.append(t) or True
            cek_pc.muat_ulang_telegram()
            assert cek_pc.TG["on"] is True and cek_pc.TG["chat"] == "194", cek_pc.TG
        finally:
            cek_pc.TELEGRAM_FILE = asli_tg_file
            cek_pc.TG_MTIME = asli_mtime
            cek_pc.kirim_telegram = asli_kirim
            cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 9) alamat_ip.txt memuat keadaan Telegram ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_addr = cek_pc.ADDR_FILE
        try:
            cek_pc.ADDR_FILE = os.path.join(tmp, "alamat_ip.txt")
            cek_pc.write_address_file("192.168.1.5")
            with open(cek_pc.ADDR_FILE, encoding="utf-8") as f:
                isi = f.read()
            assert "Telegram" in isi, isi
        finally:
            cek_pc.ADDR_FILE = asli_addr

    # ---- 10) status ikut dalam snapshot dashboard ----
    with tempfile.TemporaryDirectory() as tmp:
        alamat_lama = {}
        for nama in ("ANALISA_FILE", "LAPORAN_FILE", "ADDR_FILE", "QR_FILE"):
            alamat_lama[nama] = getattr(cek_pc, nama)
            setattr(cek_pc, nama, os.path.join(tmp, nama + ".txt"))
        try:
            m2 = cek_pc.Monitor()
            m2._tick()
            assert "telegram" in m2.state, m2.state.keys()
        finally:
            for nama, nilai in alamat_lama.items():
                setattr(cek_pc, nama, nilai)

    print("Cek fitur v1.8 (Telegram pasti bunyi + suhu tangguh) lulus.")


def tes_v1_9():
    """v1.9: jaringan yang menyisipkan sertifikat SSL sendiri (kantor,
    antivirus, hotspot) tidak lagi membuat pengiriman Telegram kandas."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 9), cek_pc.__version__
    asli_TG = dict(cek_pc.TG)
    asli_build = urllib.request.build_opener
    asli_urlretrieve = urllib.request.urlretrieve
    asli_santai = cek_pc._SSL_SANTAI

    # ---- 1) gagal karena sertifikat -> otomatis diulang tanpa pemeriksaan ----
    urutan_coba = []

    class OpenerSertifikat:
        def open(self, req, timeout=None):
            urutan_coba.append("buka")
            if not cek_pc._SSL_SANTAI:    # masih memakai pemeriksaan sertifikat
                raise OSError("urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] "
                              "certificate verify failed: self-signed "
                              "certificate in certificate chain (_ssl.c:1148)")

            class R:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self):
                    return b'{"ok": true}'

            return R()

    try:
        cek_pc.TG.update(on=True, token="t", chat="1", pakai_proxy=False,
                         err="", ok_time=0.0, err_time=0.0)
        cek_pc.TG["kunci"] = __import__("threading").Lock()
        cek_pc._SSL_SANTAI = False
        urllib.request.build_opener = lambda *a, **k: OpenerSertifikat()
        assert cek_pc.kirim_telegram("tes") is True       # terkirim saat santai
        # langsung & sistem (keduanya gagal sertifikat), lalu ulangan langsung
        assert urutan_coba == ["buka", "buka", "buka"], urutan_coba
        assert cek_pc._SSL_SANTAI is True                 # diingat sesi ini
        assert cek_pc.TG["err"] == ""                     # keberhasilan tercatat
    finally:
        urllib.request.build_opener = asli_build
        cek_pc._SSL_SANTAI = asli_santai
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 2) kegagalan lain (bukan sertifikat) tidak memakai mode santai ----
    class OpenerGagal:
        def open(self, req, timeout=None):
            raise OSError("tidak ada rute ke internet")

    try:
        cek_pc.TG.update(on=True, token="t", chat="1", pakai_proxy=False,
                         err="", ok_time=0.0, err_time=0.0)
        cek_pc._SSL_SANTAI = False
        urllib.request.build_opener = lambda *a, **k: OpenerGagal()
        assert cek_pc.kirim_telegram("tes") is False
        assert cek_pc._SSL_SANTAI is False               # tidak diubah
        assert "rute" in cek_pc.TG["err"], cek_pc.TG["err"]
    finally:
        urllib.request.build_opener = asli_build
        cek_pc._SSL_SANTAI = asli_santai
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 3) unduhan file juga diulang bila sertifikat ditolak ----
    coba = {"n": 0}

    def urlretrieve_palsu(url, dst, reporthook=None):
        coba["n"] += 1
        if not cek_pc._SSL_SANTAI:
            raise OSError("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed")
        with open(dst, "wb") as f:
            f.write(b"isi")

    with tempfile.TemporaryDirectory() as tmp:
        try:
            cek_pc._SSL_SANTAI = False
            berkas = os.path.join(tmp, "unduhan.bin")
            urllib.request.urlretrieve = urlretrieve_palsu
            cek_pc.unduh_url("https://contoh/berkas", berkas)
            assert coba["n"] == 2, coba                  # periksa dulu, ulang lalu
            with open(berkas, "rb") as f:
                assert f.read() == b"isi"
        finally:
            urllib.request.urlretrieve = asli_urlretrieve
            cek_pc._SSL_SANTAI = asli_santai

    # ---- 4) pendengaran chat_id (getUpdates) juga melanjutkan dirinya ----
    panggil = {"n": 0}

    class OpenerDengar:
        def open(self, req, timeout=None):
            panggil["n"] += 1
            if not cek_pc._SSL_SANTAI:
                raise OSError("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed")

            class R:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self):
                    return json.dumps({"result": [
                        {"update_id": 7, "message": {"chat": {"id": 194,
                          "first_name": "Pengguna"}}}]}).encode("utf-8")

            return R()

    try:
        cek_pc._SSL_SANTAI = False
        urllib.request.build_opener = lambda *a, **k: OpenerDengar()
        assert cek_pc.telegram_dengar("t") == 0          # chat_id terbaca
        assert panggil["n"] == 2, panggil                # gagal lalu ulang
    finally:
        urllib.request.build_opener = asli_build
        cek_pc._SSL_SANTAI = asli_santai

    print("Cek fitur v1.9 (kirim tetap jalan walau sertifikat SSL tak dikenal) lulus.")


def tes_v1_9_1():
    """v1.10 (perbaikan v1.9.1): LibreHardwareMonitor yang berjalan dari
    folder lain tidak lagi membuat MULAI_CEK_PC.bat crash, dan pemulihan
    suhu di latar belakang tidak lagi menganggap file "sudah ada"."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 10), cek_pc.__version__

    # ---- 1) atur_lhm tidak crash walau folder LibreHardwareMonitor belum ada
    #         (dulu: FileNotFoundError saat menulis config) ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_config, asli_port_lhm = cek_pc.LHM_CONFIG, cek_pc.port_lhm
        try:
            folder = os.path.join(tmp, "LibreHardwareMonitor")
            cek_pc.LHM_CONFIG = os.path.join(folder, "LibreHardwareMonitor.config")
            cek_pc.port_lhm = lambda: cek_pc.LHM_PORT
            assert not os.path.isdir(folder)
            cek_pc.atur_lhm()            # dulu crash di sini
            assert os.path.isfile(cek_pc.LHM_CONFIG)
            assert isi_config()["runWebServerMenuItem"] == "true"
        finally:
            cek_pc.LHM_CONFIG = asli_config
            cek_pc.port_lhm = asli_port_lhm

    # ---- 2) LHM dari folder lain berjalan + file kita belum ada:
    #         file disiapkan dulu, LHM lama dihentikan, instance baru jalan
    #         (dulu: crash FileNotFoundError di atur_lhm) ----
    dipanggil = {"unduh": 0, "atur": 0, "start": 0}
    asli = {n: getattr(cek_pc, n) for n in ("IS_WINDOWS", "lhm_proses",
                                            "baca_suhu_lhm", "dotnet_release",
                                            "unduh_lhm", "atur_lhm", "LHM_EXE",
                                            "SUHU_SEBAB")}
    asli_startfile = getattr(os, "startfile", None)

    class ProsesLama:                 # LHM dari folder lain; bisa dihentikan
        def terminate(self):
            pass

        def kill(self):
            pass

        def wait(self, timeout=None):
            pass

    def startfile_palsu(jalur, *a):
        dipanggil["start"] += 1

    try:
        cek_pc.IS_WINDOWS = True
        cek_pc.lhm_proses = lambda: ProsesLama()
        cek_pc.baca_suhu_lhm = lambda: ([], "sandi")
        cek_pc.dotnet_release = lambda: 461808
        cek_pc.unduh_lhm = lambda hening=False: \
            dipanggil.__setitem__("unduh", dipanggil["unduh"] + 1) or True
        cek_pc.atur_lhm = lambda: dipanggil.__setitem__("atur", dipanggil["atur"] + 1)
        cek_pc.LHM_EXE = os.path.join(tempfile.gettempdir(), "LHM_tidak_ada.exe")
        os.startfile = startfile_palsu
        assert cek_pc.setup_suhu() is True          # mode penuh (MULAI .bat)
        assert dipanggil == {"unduh": 1, "atur": 1, "start": 1}, dipanggil
        assert cek_pc.SUHU_SEBAB == ""
    finally:
        for n, v in asli.items():
            setattr(cek_pc, n, v)
        if asli_startfile is None:
            del os.startfile
        else:
            os.startfile = asli_startfile

    # ---- 3) hanya_siapkan kini benar-benar menyiapkan file yang belum ada
    #         (dulu: dianggap "sudah terpasang", unduhan tak pernah jalan) ----
    dipanggil2 = {"unduh": 0, "atur": 0, "start": 0}
    try:
        cek_pc.IS_WINDOWS = True
        cek_pc.lhm_proses = lambda: ProsesLama()
        cek_pc.baca_suhu_lhm = lambda: ([], "sandi")
        cek_pc.dotnet_release = lambda: 461808
        cek_pc.unduh_lhm = lambda hening=False: \
            dipanggil2.__setitem__("unduh", dipanggil2["unduh"] + 1) or True
        cek_pc.atur_lhm = lambda: dipanggil2.__setitem__("atur", dipanggil2["atur"] + 1)
        cek_pc.LHM_EXE = os.path.join(tempfile.gettempdir(), "LHM_tidak_ada.exe")

        def startfile_palsu2(jalur, *a):
            dipanggil2["start"] += 1
        os.startfile = startfile_palsu2

        assert cek_pc.setup_suhu(otomatis=True, hanya_siapkan=True) is True
        assert dipanggil2 == {"unduh": 1, "atur": 1, "start": 0}, dipanggil2
    finally:
        for n, v in asli.items():
            setattr(cek_pc, n, v)
        if asli_startfile is None:
            del os.startfile
        else:
            os.startfile = asli_startfile

    # ---- 4) port sensor: LHM dari folder lain menahan 8085 -> port lain;
    #         LHM milik sendiri -> 8085 dipakai apa adanya ----
    class Pemegang:
        def __init__(self, nama, jalur):
            self.nama, self.jalur = nama, jalur

        def name(self):
            return self.nama

        def exe(self):
            return self.jalur

    class PemegangKeras(Pemegang):
        def exe(self):
            raise OSError("access denied")

    asli_pemegang = cek_pc.pemegang_port
    asli_lhm_port, asli_lhm_exe = cek_pc.LHM_PORT, cek_pc.LHM_EXE
    try:
        cek_pc.LHM_PORT = 8085
        cek_pc.LHM_EXE = r"C:\CekPC\LibreHardwareMonitor\LibreHardwareMonitor.exe"
        cek_pc.pemegang_port = lambda port: (
            Pemegang("librehardwaremonitor.exe", r"D:\folder_lain\LHM.exe")
            if port == 8085 else None)
        assert cek_pc.port_lhm() != 8085    # LHM orang lain: cari port lain
        cek_pc.pemegang_port = lambda port: (
            Pemegang("librehardwaremonitor.exe", cek_pc.LHM_EXE)
            if port == 8085 else None)
        assert cek_pc.port_lhm() == 8085    # LHM kita sendiri: bukan masalah
        cek_pc.pemegang_port = lambda port: (
            PemegangKeras("librehardwaremonitor.exe", "-")
            if port == 8085 else None)
        assert cek_pc.port_lhm() != 8085    # tak bisa diperiksa: cari port lain
    finally:
        cek_pc.pemegang_port = asli_pemegang
        cek_pc.LHM_PORT = asli_lhm_port
        cek_pc.LHM_EXE = asli_lhm_exe

    print("Cek fitur perbaikan v1.9.1 (LHM dari folder lain tanpa crash) lulus.")


def tes_v1_10():
    """v1.10: LAN pusat/anak - /pc di bot, anak terpantau di dashboard
    pusat (pemilih PC), berkas .bat firewall dibuat sendiri."""
    assert cek_pc.__version__ == "1.10", cek_pc.__version__
    asli_LAN = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list)
                    else v) for k, v in cek_pc.LAN.items() if k != "kunci"}
    asli_mon = cek_pc.MONITOR

    # ---- 1) /pc di bot: pusat + semua anak, umur laporan, saring nama ----
    try:
        cek_pc.LAN["status_anak"] = {
            "anak-a": {"nama": "ANAK-A", "teks": "ANAK-A\nCPU 5%", "t": time.time()},
            "anak-b": {"nama": "ANAK-B", "teks": "ANAK-B\nCPU 90%",
                       "t": time.time() - 2 * 3600},
        }
        jawab = cek_pc.telegram_jawab_perintah("/pc")
        assert "ANAK-A" in jawab and "ANAK-B" in jawab and "pusat" in jawab, jawab
        assert "baru saja" in jawab and "2 jam lalu" in jawab, jawab
        assert "CPU 5%" in jawab and "CPU 90%" in jawab, jawab
        satu = cek_pc.telegram_jawab_perintah("/pc ANAK-B")
        assert "ANAK-B" in satu and "ANAK-A" not in satu, satu
        kosong = cek_pc.telegram_jawab_perintah("/pc xyz")
        assert "Tidak ada PC yang cocok" in kosong, kosong
        bantuan = cek_pc.telegram_jawab_perintah("/help")
        assert "/pc" in bantuan and "help" not in bantuan[:20], bantuan
        assert cek_pc.telegram_jawab_perintah("halo") == ""  # bukan perintah
    finally:
        cek_pc.LAN["status_anak"] = asli_LAN.get("status_anak", {})

    # ---- 2) alur detak -> dashboard: server pusat sungguhan di localhost ----
    snap = {"hostname": "ANAK-A", "os": "Windows 11", "uptime": 3600,
            "cpu": {"percent": 7.0, "per_core": [3.0, 11.0], "freq_mhz": 2600},
            "cpu_name": "Intel i5", "ram": {"percent": 41.0, "used": 6.5e9,
                                            "total": 16e9, "swap_percent": 3},
            "temps": [], "temps_note": "tidak ada", "disks": [],
            "net": {"ip": "192.168.1.7", "down": 1000, "up": 200},
            "telegram": "aktif", "lan": "anak", "processes": []}

    def buka(path, data=None):
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (port, path), data=data)
        with urllib.request.urlopen(req, timeout=6) as r:
            return r.read()

    asli_status_file = cek_pc.LAN_STATUS_FILE
    with tempfile.TemporaryDirectory() as tmp:
        cek_pc.LAN_STATUS_FILE = os.path.join(tmp, "lan_status.json")
        server = ThreadingHTTPServer(("127.0.0.1", 0), cek_pc.Handler)
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            # anak mengirim detak (teks + snapshot lengkap) ke pusat
            isi = json.dumps({"nama_pc": "ANAK-A", "teks": "ANAK-A\nCPU 7%",
                              "status": snap}).encode("utf-8")
            assert json.loads(buka("/lan/detak", data=isi).decode("utf-8"))["ok"] is True

            # pemilih PC di dashboard: pusat + anak beserta umurnya
            d = json.loads(buka("/api/pcs").decode("utf-8"))
            assert d["pusat"] and len(d["anak"]) == 1, d
            assert d["anak"][0]["key"] == "anak-a" and d["anak"][0]["nama"] == "ANAK-A", d
            assert d["anak"][0]["umur"] == "baru saja", d

            # dashboard memantau anak: snapshot anak + tanda umur
            s = json.loads(buka("/api/stats?pc=ANAK-A").decode("utf-8"))
            assert s["hostname"] == "ANAK-A" and s["cpu"]["percent"] == 7.0, s
            assert s["peran"] == "anak" and s["pc"] == "ANAK-A" and s["umur"] >= 0, s

            # pusat sendiri tetap LIVE (tanpa ?pc=)
            m = cek_pc.Monitor()
            m._tick()
            cek_pc.MONITOR = m
            me = json.loads(buka("/api/stats").decode("utf-8"))
            assert me.get("hostname") and "peran" not in me, me

            # anak yang tak dikenal -> 404 jelas
            try:
                buka("/api/stats?pc=tidak-ada")
                assert False, "harus 404"
            except urllib.error.HTTPError as e:
                assert e.code == 404, e

            # server berkas pusat: version.txt + manifest + file dengan SHA-1
            assert buka("/lan/version.txt").decode("utf-8").strip()
            man = json.loads(buka("/lan/manifest").decode("utf-8"))
            nama_berkas = [b["nama"] for b in man["berkas"]]
            assert "cek_pc.py" in nama_berkas and "version.txt" in nama_berkas, nama_berkas
            with open(os.path.join(os.path.dirname(os.path.abspath(cek_pc.__file__)),
                                   "version.txt"), "rb") as f:
                isi_v = f.read()
            assert buka("/lan/file/version.txt") == isi_v
            sha = hashlib.sha1(isi_v).hexdigest()
            entri = [b for b in man["berkas"] if b["nama"] == "version.txt"][0]
            assert entri["sha1"] == sha and entri["ukuran"] == len(isi_v), entri
        finally:
            cek_pc.MONITOR = asli_mon
            server.shutdown()
            server.server_close()
            cek_pc.LAN_STATUS_FILE = asli_status_file
            cek_pc.LAN["status_anak"] = asli_LAN.get("status_anak", {})

    # ---- 3) status anak tahan restart pusat (termasuk snapshotnya) ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_file = cek_pc.LAN_STATUS_FILE
        try:
            cek_pc.LAN_STATUS_FILE = os.path.join(tmp, "lan_status.json")
            cek_pc.LAN["status_anak"] = {
                "anak-a": {"nama": "ANAK-A", "teks": "CPU 5%",
                           "status": {"hostname": "ANAK-A", "cpu": {"percent": 5}},
                           "t": time.time()}}
            cek_pc.lan_simpan_status()
            cek_pc.LAN["status_anak"] = {}
            cek_pc.lan_muat_status()
            d = cek_pc.LAN["status_anak"]["anak-a"]
            assert d["nama"] == "ANAK-A" and d["teks"] == "CPU 5%", d
            assert d["status"]["hostname"] == "ANAK-A", d
        finally:
            cek_pc.LAN_STATUS_FILE = asli_file
            cek_pc.LAN["status_anak"] = asli_LAN.get("status_anak", {})

    # ---- 4) IZIN_FIREWALL_LAN.bat dibuat sendiri bila belum ada ----
    with tempfile.TemporaryDirectory() as tmp:
        asli_base = cek_pc.BASE_DIR
        try:
            cek_pc.BASE_DIR = tmp
            cek_pc.tulis_izin_firewall()
            jalur = os.path.join(tmp, "IZIN_FIREWALL_LAN.bat")
            assert os.path.isfile(jalur), "berkas .bat firewall belum dibuat"
            with open(jalur, encoding="utf-8") as f:
                isi = f.read()
            assert "8900-8909" in isi and "8901" in isi and "advfirewall" in isi, isi
            cek_pc.tulis_izin_firewall()          # sudah ada: tidak ditimpa
            with open(jalur, encoding="utf-8") as f:
                assert f.read() == isi
        finally:
            cek_pc.BASE_DIR = asli_base

    # ---- 5) detak anak cukup sering supaya dashboard pusat segar ----
    assert cek_pc.LAN_DETAK_JEDA <= 120.0, cek_pc.LAN_DETAK_JEDA

    print("Cek fitur v1.10 (LAN pusat/anak + pemilih PC di dashboard) lulus.")


def main():
    assert cek_pc.suhu_dari_lhm(DATA) == HARAPAN, cek_pc.suhu_dari_lhm(DATA)

    with tempfile.TemporaryDirectory() as tmp:
        cek_pc.LHM_CONFIG = os.path.join(tmp, "LibreHardwareMonitor.config")
        cek_pc.ADDR_FILE = os.path.join(tmp, "alamat_ip.txt")
        cek_pc.QR_FILE = os.path.join(tmp, "qr.png")
        cek_pc.ANALISA_FILE = os.path.join(tmp, "analisa_proses.json")
        cek_pc.LAPORAN_FILE = os.path.join(tmp, "laporan_24jam.txt")

        server = ThreadingHTTPServer(("127.0.0.1", 0), LHMPalsu)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cek_pc.LHM_PORT = server.server_address[1]

        # v1.8: port_lhm() mencari port bebas; di uji ini server palsu
        # memang duduk di LHM_PORT jadi dipaksa saja (uji port_lhm ada
        # sendiri di tes_v1_8)
        asli_port_lhm = cek_pc.port_lhm
        cek_pc.port_lhm = lambda: cek_pc.LHM_PORT
        cek_pc.atur_lhm()
        assert isi_config()["runWebServerMenuItem"] == "true"
        assert isi_config()["listenerPort"] == str(cek_pc.LHM_PORT)
        tersimpan = isi_config()["authenticationPassword"]
        assert len(tersimpan) == 32
        cek_pc.atur_lhm()           # dijalankan ulang: sandi tidak boleh berganti
        assert isi_config()["authenticationPassword"] == tersimpan
        LHMPalsu.hash_sandi = sha(tersimpan)
        hasil, alasan = cek_pc.baca_suhu_lhm()
        assert hasil == HARAPAN and alasan == "", (hasil, alasan)

        # LHM ditutup (menyimpan hash) lalu dibuka lagi: harus tetap terbaca
        pohon = ET.parse(cek_pc.LHM_CONFIG)
        for e in pohon.getroot().iter("add"):
            if e.get("key") == "authenticationPassword":
                e.set("value", sha(tersimpan))
        pohon.write(cek_pc.LHM_CONFIG)
        LHMPalsu.hash_sandi = sha(sha(tersimpan))
        hasil, alasan = cek_pc.baca_suhu_lhm()
        assert hasil == HARAPAN and alasan == "", (hasil, alasan)

        # v1.7: sandi salah -> alasan 'sandi' (LHM perlu dinyalakan ulang)
        LHMPalsu.hash_sandi = sha("ngawur")
        hasil, alasan = cek_pc.baca_suhu_lhm()
        assert hasil == [] and alasan == "sandi", (hasil, alasan)

        # v1.7: LHM hidup tapi tidak punya sensor suhu -> alasan 'kosong'
        # (config kini berisi sha(tersimpan), jadi sandi efektifnya itu)
        LHMPalsu.hash_sandi = sha(sha(tersimpan))
        LHMPalsu.data = {"Text": "Sensor", "Children": [
            {"Text": "PC", "Children": [alat("Intel Core i5", "/intelcpu/0",
                                              sensor("CPU Total", "12,0 %", "Load"))]}]}
        hasil, alasan = cek_pc.baca_suhu_lhm()
        assert hasil == [] and alasan == "kosong", (hasil, alasan)
        LHMPalsu.data = DATA

        server.shutdown()
        server.server_close()
        cek_pc.port_lhm = asli_port_lhm
        # v1.7: web server mati -> alasan 'mati'
        hasil, alasan = cek_pc.baca_suhu_lhm()
        assert hasil == [] and alasan == "mati", (hasil, alasan)

        # alamat_ip.txt ikut berubah saat IP berubah
        monitor = cek_pc.Monitor()
        asli_local_ip = cek_pc.local_ip
        for ip in ("192.168.1.5", "192.168.1.77", "127.0.0.1"):
            cek_pc.local_ip = lambda ip=ip: ip
            monitor.update_address()
            with open(cek_pc.ADDR_FILE, encoding="utf-8") as f:
                teks = f.read()
            assert (ip if ip != "127.0.0.1" else "tidak terhubung") in teks, teks
            assert monitor.ip == ip
        cek_pc.local_ip = asli_local_ip      # pulihkan untuk tes berikutnya

        # v1.3: analisa tersimpan ke file dan bisa dimuat kembali
        cek_pc.analisa_catat(monitor.analisa,
                             {"tes.exe": {"cpu": 5.0, "mem": 123456}}, time.time())
        monitor.simpan_analisa()
        assert os.path.isfile(cek_pc.ANALISA_FILE)
        assert os.path.isfile(cek_pc.LAPORAN_FILE)
        with open(cek_pc.LAPORAN_FILE, encoding="utf-8") as f:
            assert "tes.exe" in f.read()
        muat = cek_pc.analisa_buka()
        assert any("tes.exe" in b for b in muat["bucket"].values()), muat

    tes_v1_2()
    tes_v1_3()
    tes_v1_4()
    tes_v1_5()
    tes_v1_6()
    tes_v1_7()
    tes_v1_7_1()
    tes_v1_8()
    tes_v1_9()
    tes_v1_9_1()
    tes_v1_10()
    print("Semua cek lulus.")


if __name__ == "__main__":
    main()
