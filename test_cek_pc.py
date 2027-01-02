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


def tes_v1_11():
    """v1.11: fitur LAN pusat/anak (v1.10) sudah dicabut seluruhnya -
    tidak ada lagi simbol, endpoint, teks dashboard, atau berkas
    yang berbau LAN di kedua berkas program."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 11), cek_pc.__version__

    # ---- 1) tidak ada lagi simbol LAN di namespace program ----
    for nama in ("LAN", "LAN_PORT_HTTP", "LAN_PORT_SIAR", "LAN_FILE_PUSAT",
                 "LAN_STATUS_FILE", "LAN_DETAK_JEDA", "LAN_FILE_BOLEH",
                 "IZIN_FIREWALL_ISI",
                 "lan_loop", "lan_status_teks", "lan_daftar_pc",
                 "lan_detak_sekali", "lan_simpan_status", "lan_muat_status",
                 "lan_cek_versi_pusat", "lan_pasang_dari_pusat",
                 "lan_kirim_laporan", "lan_pusat_aktif", "lan_versi_pusat",
                 "lan_manifest", "tulis_izin_firewall",
                 "status_singkat", "durasi_teks", "umur_teks",
                 "status_semua_pc", "telegram_jawab_perintah",
                 "telegram_perintah_loop"):
        assert not hasattr(cek_pc, nama), nama

    # ---- 2) sumber kedua berkas tidak lagi memuat penanda LAN ----
    folder = os.path.dirname(os.path.abspath(cek_pc.__file__))
    with open(os.path.join(folder, "cek_pc.py"), encoding="utf-8") as f:
        src1 = f.read()
    with open(os.path.join(folder, "cek_pc_b.py"), encoding="utf-8") as f:
        src2 = f.read()
    for penanda in ("/lan/", "/api/pcs", "pcsel", "pcbar", "cekpc_pc",
                    "lan_detak", "status_anak", "telegram_perintah_loop",
                    "lan_status_teks", "PERAN.txt", "IZIN_FIREWALL"):
        assert penanda not in src2, penanda
    for penanda in ("/lan/", "/api/pcs", "pcsel", "pcbar", "lan_detak",
                    "telegram_perintah_loop", "lan_status_teks"):
        assert penanda not in src1, penanda

    # ---- 3) pesan mulai & file alamat kembali tanpa LAN / /pc ----
    pesan = cek_pc.pesan_mulai({}, "127.0.0.1")
    assert "/pc" not in pesan, pesan
    asli_addr = cek_pc.ADDR_FILE
    try:
        with tempfile.TemporaryDirectory() as tmp:
            cek_pc.ADDR_FILE = os.path.join(tmp, "alamat_ip.txt")
            cek_pc.write_address_file("127.0.0.1")
            with open(cek_pc.ADDR_FILE, encoding="utf-8") as f:
                isi = f.read()
            assert "LAN" not in isi, isi
    finally:
        cek_pc.ADDR_FILE = asli_addr

    print("Cek fitur v1.11 (fitur LAN pusat/anak sudah dicabut) lulus.")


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
            # v1.14.1: semua unduhan kini meminta salinan segar
            assert panggilan == [("cek_pc.py", True),
                                 ("cek_pc_b.py", True),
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
            # v1.14.1: unduhan pertama sudah meminta salinan segar,
            # jadi pasangan yang baik langsung diterima tanpa unduhan
            # ulang (dulu butuh panggilan ketiga untuk yang segar)
            assert panggilan == [("cek_pc.py", True),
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

    print("Cek fitur v1.12.2 (pasangan berkas selalu seumur) lulus.")





def tes_v1_13():
    """v1.13: Agen Perbaikan + Agen Analisis."""
    with tempfile.TemporaryDirectory() as tmp:
        asli = {n: getattr(cek_pc, n) for n in
                ("PERBAIKAN_FILE", "ANALISA_FILE", "LAPORAN_FILE")}
        try:
            cek_pc.PERBAIKAN_FILE = os.path.join(tmp, "config_perbaikan.txt")
            cek_pc.ANALISA_FILE = os.path.join(tmp, "analisa_proses.json")
            cek_pc.LAPORAN_FILE = os.path.join(tmp, "laporan_24jam.txt")

            # ---- agen perbaikan: proses yang dilindungi ----
            for nama in ("svchost.exe", "python.exe", "explorer.exe",
                         "librehardwaremonitor.exe", "cloudflared.exe",
                         "msmpeng.exe", ""):
                assert cek_pc.proses_dilindungi(nama), nama
            assert cek_pc.proses_dilindungi("aplikasiKU.exe",
                                            {"aplikasiku.exe"})
            assert not cek_pc.proses_dilindungi("chrome.exe")

            # ---- config_perbaikan.txt: contoh dibuat & nilai terbaca ----
            cfg = cek_pc.baca_config_perbaikan()
            assert os.path.isfile(cek_pc.PERBAIKAN_FILE)
            assert cfg["aktif"] == "on" and cfg["tutup_program"] == "on"
            with open(cek_pc.PERBAIKAN_FILE, "w", encoding="utf-8") as f:
                f.write("aktif=off\ntutup_program=off\njeda_menit=9\n"
                        "lindungi=excel.exe, myapp.exe\n")
            cfg = cek_pc.baca_config_perbaikan()
            assert cfg["aktif"] == "off" and cfg["jeda_menit"] == "9"
            ekstra = cek_pc._lindungi_ekstra(cfg)
            assert ekstra == {"excel.exe", "myapp.exe"}, ekstra
            assert cek_pc.proses_dilindungi("EXCEL.EXE", ekstra)

            # ---- bersihkan file sementara: hanya yang berumur > 7 hari ----
            folder = os.path.join(tmp, "temp")
            os.makedirs(folder)
            tua = os.path.join(folder, "lama.log")
            baru = os.path.join(folder, "baru.log")
            for jalur, isi in ((tua, "x" * 5000), (baru, "y" * 3000)):
                with open(jalur, "w") as f:
                    f.write(isi)
            umur = time.time() - 8 * 86400
            os.utime(tua, (umur, umur))
            asli_env = {k: os.environ.get(k) for k in ("TEMP", "TMP")}
            try:
                os.environ["TEMP"] = folder
                os.environ.pop("TMP", None)
                bebaskan, jumlah = cek_pc.bersihkan_temp()
            finally:
                for k, v in asli_env.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            assert jumlah == 1 and bebaskan == 5000, (jumlah, bebaskan)
            assert not os.path.exists(tua) and os.path.exists(baru)

            # ---- agen analisis: data sintetis 24 jam ----
            jam_ini = int(time.time() // 3600)
            data = {"diperbarui": time.time(), "lapor_hari": "", "bucket": {}}
            # chrome.exe: RAM naik terus 1.0 -> 2.2 GB (pola kebocoran)
            for i in range(20):
                b = data["bucket"].setdefault(str(jam_ini - 20 + i), {})
                mem = int((1.0 + 1.2 * i / 19.0) * 1024 ** 3)
                b["chrome.exe"] = [8.0 * 30, 25.0, mem * 30, mem, 30]
            # backup.exe: hanya sibuk 3 jam (pola terjadwal)
            for ofset in (22, 23, 2):
                b = data["bucket"].setdefault(str(jam_ini - ofset), {})
                b["backup.exe"] = [60.0 * 30, 85.0, 300 * 1024 * 1024 * 30,
                                   300 * 1024 * 1024, 30]
            k = cek_pc.analisa_kenapa(data, time.time(),
                                      total_ram=8 * 1024 ** 3)
            assert k["cpu"] and k["ram"], k
            assert k["ram"]["name"] == "chrome.exe"
            assert k["cpu"]["name"] == "backup.exe"
            gab_ram = " ".join(k["ram"]["kenapa"])
            assert "kebocoran memori" in gab_ram, gab_ram
            gab_cpu = " ".join(k["cpu"]["kenapa"])
            assert "terkonsentrasi" in gab_cpu or "terjadwal" in gab_cpu, gab_cpu
            teks = cek_pc.analisa_kenapa_teks(k)
            assert "chrome.exe" in teks and "backup.exe" in teks, teks

            # data belum cukup -> catatan, bukan error
            k2 = cek_pc.analisa_kenapa({"bucket": {}}, time.time())
            assert k2["cpu"] is None and "mengumpulkan" in k2["catatan"], k2

            # ---- status agen di Monitor mengikuti config ----
            mon = cek_pc.Monitor()
            mon._pb_status_semua({"aktif": "off", "tutup_program": "off"})
            assert mon.perbaikan["aktif"] is False
            assert mon.perbaikan["status"] == "nonaktif"
            mon._pb_status_semua({"aktif": "on", "tutup_program": "on"})
            assert mon.perbaikan["aktif"] is True
            assert mon.perbaikan["status"] == "siaga"
        finally:
            for n, v in asli.items():
                setattr(cek_pc, n, v)

def tes_v1_14():
    """v1.14: kartu "Aplikasi Terberat" menampilkan aplikasi yang sedang
    berjalan secara LANGSUNG, satu baris per APLIKASI (dulu per proses -
    chrome.exe muncul berulang dengan angka kecil sehingga tampak
    seperti riwayat yang tidak berubah). Sekalian: kartu Agen
    (v1.13.0) yang tidak pernah tampil kini punya HTML-nya, dan
    pasangan berkas kembali seumur (pembaruan v1.13.0 yang macet
    dibebaskan)."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 14), cek_pc.__version__

    MB = 1048576

    class ProsesPalsu:
        def __init__(self, pid, nama, cpu, mem):
            self.pid, self.cpu_v, self.mem_v = pid, cpu, mem
            self.info = {"pid": pid, "name": nama}

        def cpu_percent(self, interval=None):
            return self.cpu_v

        def memory_info(self):
            class M:
                rss = self.mem_v
            return M()

    daftar = [
        ProsesPalsu(4, "chrome.exe", 30.0, 100 * MB),
        ProsesPalsu(5, "chrome.exe", 20.0, 200 * MB),
        ProsesPalsu(6, "Chrome.EXE", 10.0, 50 * MB),    # kapital beda = 1 app
        ProsesPalsu(7, "svchost.exe", 5.0, 30 * MB),
        ProsesPalsu(8, "System Idle Process", 90.0, 0),  # bukan beban nyata
        ProsesPalsu(9, "explorer.exe", 1.5, 80 * MB),
        ProsesPalsu(0, "System", 2.0, 1),                # pid 0 dilewati
    ]
    for i in range(12):                                  # >10 aplikasi
        daftar.append(ProsesPalsu(100 + i, "app%d.exe" % i, 0.2, MB))

    # Monitor tanpa __init__ (cukup atribut yang dipakai read_processes)
    mon = cek_pc.Monitor.__new__(cek_pc.Monitor)
    mon._ncpu = 4
    mon._agregat_proses = {}
    asli_iter = cek_pc.psutil.process_iter
    cek_pc.psutil.process_iter = lambda attrs=None, ad_value=None: iter(daftar)
    try:
        hasil = mon.read_processes()
    finally:
        cek_pc.psutil.process_iter = asli_iter

    # chrome: 3 proses -> SATU baris, (30+20+10)/4 inti = 15.0% total PC
    assert hasil[0]["name"] == "chrome", hasil
    assert hasil[0]["n"] == 3 and hasil[0]["cpu"] == 15.0, hasil
    assert hasil[0]["mem"] == 350 * MB, hasil
    assert hasil[1]["name"] == "svchost" and hasil[1]["cpu"] == 1.2, hasil
    nama_baris = [r["name"] for r in hasil]
    assert "System Idle Process" not in nama_baris, nama_baris
    assert len(hasil) == 10, len(hasil)               # maksimal 10 aplikasi
    # daftar hidup: yang CPU-nya paling tinggi sekarang selalu di atas
    assert nama_baris[:3] == ["chrome", "svchost", "explorer"], nama_baris

    # agregat analisa 24 jam tetap per nama proses utuh (dengan .exe),
    # tanpa System Idle - data lama & Agen Analisis tidak terganggu
    ag = mon._agregat_proses
    assert ag["chrome.exe"]["cpu"] == 60.0 and ag["chrome.exe"]["mem"] == 350 * MB, ag
    assert "system idle process" not in ag, ag
    assert ag["app0.exe"]["cpu"] == 0.2, ag

    # ---- kartu dashboard: judul baru + jam pembaruan + (jumlah proses)
    #      + kartu Agen yang dulu hilang kini ada ----
    # (kartu "Riwayat 24 Jam" milik v1.14 dihapus lagi di v1.14.3 -
    #  pengecekannya ada di tes_v1_14_3)
    p = cek_pc.PAGE_HTML
    assert "Aplikasi Terberat" in p, "judul kartu berganti"
    assert 'id="pl-sub"' in p, "jam pembaruan tampil"
    assert "'langsung '+jamSkrg()" in p               # jam pembaruan per 2 dtk
    assert "(p.n>1?' ('+p.n+')':'')" in p             # jumlah proses tertulis
    assert "renderAgen(d);" in p                      # agen analisis digambar
    assert "var nc=(d&&d.ncpu)||1" in p and "avg/nc" in p  # agen: % total PC
    for elemen in ('id="agcpu"', 'id="agram"', 'id="ag-sub"',
                   'id="ag-cpu-judul"', 'id="ag-ram-judul"',
                   'id="card-agen1"', 'id="pb-badge"', 'id="pb-ringkas"',
                   'id="pb-terakhir"', 'id="pb-jumlah"', 'id="pb-ditutup"',
                   'id="pb-mode"'):
        assert elemen in p, "kartu Agen kurang " + elemen

    # ---- pasangan berkas seumur (pembaruan v1.13.0 yang macet bebas) ----
    folder = os.path.dirname(os.path.abspath(cek_pc.__file__))
    with open(os.path.join(folder, "cek_pc_b.py"), encoding="utf-8") as f:
        v_b = cek_pc.versi_b_dari_kode(f.read())
    assert cek_pc.versi_tuple(v_b) >= cek_pc.versi_tuple(cek_pc.__version__), v_b
    assert "_STUB_V1130" not in cek_pc.PAGE_HTML and "_BOOTSTRAP" not in cek_pc.PAGE_HTML

    # ---- _ncpu terisi di Monitor sungguhan & _tick tetap jalan ----
    m = cek_pc.Monitor()
    assert isinstance(m._ncpu, int) and m._ncpu >= 1, m._ncpu
    m._tick()
    proses = m.state["processes"]
    assert isinstance(proses, list) and len(proses) <= 10, proses
    if proses:                                        # PC uji punya proses
        assert set(proses[0]) == {"name", "cpu", "mem", "n"}, proses[0]

    print("Cek fitur v1.14 (aplikasi terberat live + kartu agen) lulus.")


def tes_v1_14_1():
    """v1.14.1: versi baru yang sudah terbit di repo SELALU terdeteksi.

    Penyebab "pembaruan tidak terdeteksi": (1) pemeriksaan version.txt
    mendapat salinan lama dari singgahan CDN, (2) PC yang hanya bisa
    mencapai jsdelivr hanya melihat repo CPU yang tertinggal versinya.
    Perbaikan: pemeriksaan versi selalu segar + sumber jsdelivr untuk
    repo utama (sebelum repo CPU)."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 14, 1), cek_pc.__version__

    # ---- 1) daftar sumber baru: raw Qw, raw CPU, jsdelivr Qw, jsdelivr CPU ----
    urls = cek_pc.url_file("version.txt")
    assert len(urls) == 4, urls
    assert urls[0].endswith("/gall54p-web/Qw/main/version.txt"), urls
    assert urls[1].endswith("/gall54p-web/CPU/main/version.txt"), urls
    assert "cdn.jsdelivr.net/gh/gall54p-web/Qw@" in urls[2], urls
    assert "cdn.jsdelivr.net/gh/gall54p-web/CPU@" in urls[3], urls
    assert all(u.endswith("/version.txt") for u in urls), urls
    # jsdelivr repo UTAMA duluan (urutan di atas: [2] Qw sebelum [3] CPU):
    # PC yang hanya bisa ke jsdelivr tetap melihat versi TERBARU,
    # bukan versi repo CPU yang tertinggal

    # ---- 2) segarkan=True: SEMUA alamat (termasuk raw) membawa penanda
    #      segar sehingga singgahan CDN dilompati ----
    tertangkap = []
    asli_ambil = cek_pc.ambil_teks

    def ambil_palsu(url, timeout=15.0):
        tertangkap.append(url)
        raise OSError("uji: gagal semua")

    try:
        cek_pc.ambil_teks = ambil_palsu
        cek_pc.ambil_dari_repo("version.txt", segarkan=True)
        assert len(tertangkap) == 4, tertangkap
        for u in tertangkap:                   # tidak ada alamat polos
            assert "segarkan=" in u, u
        # alamat raw pun ikut dibebaskan dari singgahan (inti perbaikan)
        assert "raw.githubusercontent.com" in tertangkap[0], tertangkap
        assert "segarkan=" in tertangkap[0] and "segarkan=" in tertangkap[1], \
            tertangkap
    finally:
        cek_pc.ambil_teks = asli_ambil

    # tanpa segarkan: perilaku lama tetap (alamat polos)
    tertangkap[:] = []
    try:
        cek_pc.ambil_teks = ambil_palsu
        cek_pc.ambil_dari_repo("version.txt")
        assert len(tertangkap) == 4, tertangkap
        assert all("?" not in u for u in tertangkap), tertangkap
    finally:
        cek_pc.ambil_teks = asli_ambil

    # ---- 3) cek_versi_baru selalu meminta salinan segar ----
    panggil = []
    asli_dari = cek_pc.ambil_dari_repo
    try:
        cek_pc.ambil_dari_repo = \
            lambda nama, timeout=15.0, segarkan=False: \
            panggil.append((nama, segarkan)) or None
        assert cek_pc.cek_versi_baru() is None
        assert panggil == [("version.txt", True)], panggil
    finally:
        cek_pc.ambil_dari_repo = asli_dari

    # ---- 4) versi baru yang lebih tinggi terdeteksi walau singgahan basi ----
    class Basi:
        """version.txt singgahan: 1.13.0 (lama) polos, 1.99.0 saat segar."""
        def __call__(self, url, timeout=15.0):
            if "segarkan=" in url:
                return "1.99.0"
            return "1.13.0"

    asli_v, cek_pc.__version__ = cek_pc.__version__, "1.14.1"
    try:
        cek_pc.ambil_teks = Basi()
        assert cek_pc.cek_versi_baru() == "1.99.0"   # yang SEGAR dipakai
        assert cek_pc._sumber_terakhir == \
            "https://raw.githubusercontent.com/gall54p-web/Qw/main/version.txt"
    finally:
        cek_pc.ambil_teks = asli_ambil
        cek_pc.__version__ = asli_v

    # ---- 5) pasangan berkas seumur (cek_pc_b.py ikut 1.14.1) ----
    folder = os.path.dirname(os.path.abspath(cek_pc.__file__))
    with open(os.path.join(folder, "cek_pc_b.py"), encoding="utf-8") as f:
        v_b = cek_pc.versi_b_dari_kode(f.read())
    assert cek_pc.versi_tuple(v_b) >= cek_pc.versi_tuple(cek_pc.__version__), v_b

    print("Cek fitur v1.14.1 (versi baru selalu terdeteksi) lulus.")


def tes_v1_14_2():
    """v1.14.2: SEMUA pesan Telegram menyebut nama PC pengirimnya.

    Bila beberapa PC memakai bot yang sama, pesan tanpa nama tidak
    ketahuan asalnya. Dulu hanya pesan alamat & laporan harian yang
    menyebut nama; kini juga siaga kesehatan, tindakan Agen
    Perbaikan, pemasangan pembaruan, dan pesan percobaan."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 14, 2), cek_pc.__version__

    nama = cek_pc.tag_nama()
    assert isinstance(nama, str) and nama.strip(), nama   # selalu berisi

    # ---- 1) pesan alamat & pesan mulai (termasuk saat state kosong) ----
    assert nama in cek_pc.pesan_alamat("192.168.1.5")
    assert nama in cek_pc.pesan_mulai({}, "192.168.1.5")   # state kosong
    assert "PC-KU" in cek_pc.pesan_mulai(
        {"hostname": "PC-KU", "os": "uji"}, "192.168.1.5")

    terkirim = []
    asli_TG = dict(cek_pc.TG)
    asli_kirim = cek_pc.kirim_telegram
    asli_mon = cek_pc.MONITOR
    try:
        cek_pc.kirim_telegram = lambda t: terkirim.append(t) or True
        cek_pc.TG.update(on=True, siap=True, token="t", chat="1",
                         err="", err_time=0.0, ok_time=0.0,
                         sehat_t=0.0, sehat_pulih=True)

        # ---- 2) pesan percobaan (telegram_test) ----
        terkirim[:] = []
        assert cek_pc.telegram_test() == 0
        assert nama in terkirim[0], terkirim

        # ---- 3) siaga kesehatan: kritis lalu pulih ----
        class MonitorPalsu:
            kesehatan = {"status": "crit",
                         "komponen": [{"nama": "RAM", "status": "crit",
                                       "teks": "95%", "catatan": "penuh"}]}
        cek_pc.MONITOR = MonitorPalsu()
        terkirim[:] = []
        cek_pc.telegram_siaga_kesehatan()
        assert nama in terkirim[0] and "KRITIS" in terkirim[0], terkirim
        MonitorPalsu.kesehatan = {"status": "ok",
                                  "komponen": [{"nama": "RAM", "status": "ok",
                                                "teks": "40%", "catatan": ""}]}
        cek_pc.telegram_siaga_kesehatan()   # pulih -> kabari sekali
        assert len(terkirim) == 2 and nama in terkirim[1], terkirim

        # ---- 4) Agen Perbaikan: tindakan menyebut nama ----
        mon = cek_pc.Monitor.__new__(cek_pc.Monitor)   # tanpa __init__
        mon.perbaikan = {"jumlah": 0, "ditutup": 0, "riwayat": []}
        mon._pb_aksi_t = 0.0
        terkirim[:] = []
        mon._pb_catat("tindakan uji", "uji: detail tindakan")
        assert nama in terkirim[0] and "AGEN PERBAIKAN" in terkirim[0], terkirim
        assert mon.perbaikan["jumlah"] == 1, mon.perbaikan

        # ---- 5) update_loop: pesan "memasang pembaruan" ----
        class Berhenti(Exception):
            pass

        tidur = {"n": 0}

        def tidur_palsu(d):
            tidur["n"] += 1
            if tidur["n"] >= 2:      # jeda 6 jam -> hentikan uji di sini
                raise Berhenti()

        asli = {"UPDATE_DELAY": cek_pc.UPDATE_DELAY,
                "cek_versi_baru": cek_pc.cek_versi_baru,
                "terapkan_pembaruan": cek_pc.terapkan_pembaruan,
                "_sudah_dipasang": cek_pc._sudah_dipasang}
        asli_sleep = time.sleep
        try:
            cek_pc.UPDATE_DELAY = 0.0
            cek_pc.cek_versi_baru = lambda: "9.9"
            cek_pc.terapkan_pembaruan = lambda v: True
            time.sleep = tidur_palsu
            terkirim[:] = []
            try:
                cek_pc.update_loop()
            except Berhenti:
                pass
            assert terkirim and nama in terkirim[0] and "9.9" in terkirim[0], \
                terkirim
        finally:
            cek_pc.UPDATE_DELAY = asli["UPDATE_DELAY"]
            cek_pc.cek_versi_baru = asli["cek_versi_baru"]
            cek_pc.terapkan_pembaruan = asli["terapkan_pembaruan"]
            cek_pc._sudah_dipasang = asli["_sudah_dipasang"]
            time.sleep = asli_sleep
    finally:
        cek_pc.kirim_telegram = asli_kirim
        cek_pc.MONITOR = asli_mon
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 6) laporan harian: judulnya memakai nama yang sama ----
    m = cek_pc.Monitor()
    assert m.hostname == nama, (m.hostname, nama)
    r = {"jam": 2, "cpu": [{"name": "a.exe", "avg": 1.0, "puncak": 2.0,
                            "aktif": 1}], "ram": []}
    assert ("Laporan 24 jam - %s" % nama) in cek_pc.analisa_teks(r, m.hostname)

    print("Cek fitur v1.14.2 (nama PC di semua pesan Telegram) lulus.")


def tes_v1_14_3():
    """v1.14.3: dua daftar live baru - "Terbanyak RAM" dan "Terberat
    GPU" - serta kartu "Riwayat 24 Jam" dihapus dari dashboard karena
    pencatatan & analisa beban 24 jam kini murni tugas Agen Analisis
    (kartu "Agen Analisis", laporan harian Telegram, laporan_24jam.txt)."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 14, 3), cek_pc.__version__

    MB = 1048576

    class ProsesPalsu:
        def __init__(self, pid, nama, cpu, mem):
            self.pid, self.cpu_v, self.mem_v = pid, cpu, mem
            self.info = {"pid": pid, "name": nama}

        def cpu_percent(self, interval=None):
            return self.cpu_v

        def memory_info(self):
            class M:
                rss = self.mem_v
            return M()

    # ---- 1) live_ram: bahan sama dengan read_processes, diurut menurut
    #          RAM; maksimal 10 baris; tanpa bahan -> daftar kosong ----
    daftar = [
        ProsesPalsu(4, "chrome.exe", 30.0, 100 * MB),
        ProsesPalsu(5, "chrome.exe", 20.0, 200 * MB),
        ProsesPalsu(6, "ramhog.exe", 4.0, 900 * MB),   # CPU kecil, RAM besar
        ProsesPalsu(7, "kecil.exe", 2.0, 5 * MB),
    ]
    for i in range(12):                                # >10 aplikasi
        daftar.append(ProsesPalsu(100 + i, "app%d.exe" % i, 0.2, MB))
    mon = cek_pc.Monitor.__new__(cek_pc.Monitor)
    mon._ncpu = 2
    mon._agregat_proses = {}
    mon._live_apl = {}
    asli_iter = cek_pc.psutil.process_iter
    cek_pc.psutil.process_iter = lambda attrs=None, ad_value=None: iter(daftar)
    try:
        cpu = mon.read_processes()
        ram = mon.live_ram()
    finally:
        cek_pc.psutil.process_iter = asli_iter
    assert cpu[0]["name"] == "chrome", cpu          # daftar CPU tak berubah
    # daftar RAM dipimpin pemakan memori terbesar, bukan pemakan CPU
    assert ram[0]["name"] == "ramhog" and ram[0]["mem"] == 900 * MB, ram
    assert set(ram[0]) == {"name", "cpu", "mem", "n"}, ram[0]
    assert ram[0]["cpu"] == 2.0, ram                 # 4.0 / 2 inti
    assert ram[1]["name"] == "chrome" and ram[1]["n"] == 2, ram
    assert len(ram) == 5, len(ram)          # v1.14.3: RAM & GPU 5 teratas
    # Monitor tanpa bahan (mis. baru menyala) -> daftar kosong, bukan error
    mon2 = cek_pc.Monitor.__new__(cek_pc.Monitor)
    assert mon2.live_ram() == [] and mon2.live_gpu() == []

    # ---- 2) baca_gpu_proses: agregasi per aplikasi dari counter GPU
    #          Engine; beberapa mesin GPU dijumlah; maksimal 100%;
    #          PID mati / pid 0 / nilai nyaris nol dilewati ----
    if not cek_pc.IS_WINDOWS:                        # PC uji ini Linux
        h0 = cek_pc.baca_gpu_proses()
        assert h0["apl"] == {} and "1709" in h0["catatan"], h0
    asli_ps_json = cek_pc.ps_json
    asli_iswin = cek_pc.IS_WINDOWS
    cek_pc.IS_WINDOWS = True
    cek_pc.ps_json = lambda cmd, timeout=4.0: [
        {"InstanceName": "pid_4_luid_0x0_0x1_phys_0_eng_0_engtype_3D",
         "CookedValue": 40.0},
        {"InstanceName": "pid_4_luid_0x0_0x1_phys_0_eng_1_engtype_VideoDecode",
         "CookedValue": 20.0},     # mesin lain dari PID sama -> dijumlah
        {"InstanceName": "pid_9_luid_0x0_0x1_phys_0_eng_0_engtype_3D",
         "CookedValue": 250.0},    # > 100 -> dipotong jadi 100
        {"InstanceName": "pid_777_luid_0x0_0x1_phys_0_eng_0_engtype_3D",
         "CookedValue": 10.0},     # PID sudah mati -> dilewati
        {"InstanceName": "pid_0_luid_0x0_0x1_phys_0_eng_0_engtype_3D",
         "CookedValue": 5.0},      # pid 0 -> dilewati
        {"InstanceName": "pid_5_luid_0x0_0x1_phys_0_eng_0_engtype_Copy",
         "CookedValue": 0.01},     # terlalu kecil -> dilewati
    ]
    cek_pc.psutil.process_iter = lambda attrs=None, ad_value=None: iter([
        ProsesPalsu(4, "Game.exe", 0.0, MB),
        ProsesPalsu(9, "BESAR.exe", 0.0, MB),        # kapital -> kunci kecil
        ProsesPalsu(5, "dwm.exe", 0.0, MB),
    ])
    try:
        h = cek_pc.baca_gpu_proses()
    finally:
        cek_pc.ps_json = asli_ps_json
        cek_pc.IS_WINDOWS = asli_iswin
        cek_pc.psutil.process_iter = asli_iter
    assert h["catatan"] == "" and h["t"] > 0, h
    apl = h["apl"]
    assert apl["game"] == ["Game", 60.0, 1], apl      # 40 + 20 satu aplikasi
    assert apl["besar"] == ["BESAR", 100.0, 1], apl   # 250 dipotong 100
    assert set(apl) == {"game", "besar"}, apl         # sisanya dilewati

    # counter terbaca tapi semua nyaris nol -> catatan yang menjelaskan
    cek_pc.ps_json = lambda cmd, timeout=4.0: [
        {"InstanceName": "pid_4_luid_x_eng_0_engtype_3D", "CookedValue": 0.0}]
    cek_pc.IS_WINDOWS = True
    try:
        h = cek_pc.baca_gpu_proses()
    finally:
        cek_pc.ps_json = asli_ps_json
        cek_pc.IS_WINDOWS = asli_iswin
    assert h["apl"] == {} and h["catatan"], h

    # ---- 3) live_gpu: diurut menurut GPU, 5 teratas, jam ikut terkirim ----
    mon._gpu = {"t": 1790000000.0,
                "apl": {"game": ["Game", 88.7, 2],
                        "video": ["Video", 30.2, 1],
                        "dwm": ["dwm", 1.5, 1],
                        "a4": ["a4", 1.2, 1], "a5": ["a5", 1.1, 1],
                        "a6": ["a6", 1.0, 1]},
                "catatan": ""}
    g = mon.live_gpu()
    assert g[0] == {"name": "Game", "gpu": 88.7, "n": 2}, g
    assert len(g) == 5 and g[-1]["name"] == "a5", g   # 5 teratas saja
    mon._gpu = {"t": 0.0, "apl": {}, "catatan": "tidak terbaca - ..."}
    assert mon.live_gpu() == []

    # ---- 4) gpu_loop: hasil pembacaan tersimpan; pembacaan gagal TIDAK
    #          menghapus data yang masih segar (< 90 detik) ----
    m = cek_pc.Monitor()

    class Berhenti(Exception):
        pass

    panggil = {"n": 0}

    def baca_palsu():
        panggil["n"] += 1
        if panggil["n"] == 1:
            return {"t": time.time(), "apl": {"game": ["Game", 5.0, 1]},
                    "catatan": ""}
        if panggil["n"] == 2:
            return {"t": time.time(), "apl": {},
                    "catatan": "tidak terbaca"}   # gagal, data lama segar
        raise Berhenti()

    tidur = {"n": 0}

    def tidur_palsu(d):
        tidur["n"] += 1
        if tidur["n"] >= 2:      # berhenti setelah dua putaran pembacaan
            raise Berhenti()

    asli_baca = cek_pc.baca_gpu_proses
    asli_sleep = time.sleep
    try:
        cek_pc.baca_gpu_proses = baca_palsu
        time.sleep = tidur_palsu
        try:
            m.gpu_loop()
        except Berhenti:
            pass
        assert panggil["n"] == 2, panggil
        assert m._gpu["apl"] == {"game": ["Game", 5.0, 1]}, m._gpu
    finally:
        cek_pc.baca_gpu_proses = asli_baca
        time.sleep = asli_sleep

    # ---- 5) _tick mengirim semua daftar live + info GPU ----
    m2 = cek_pc.Monitor()
    m2._tick()
    for k in ("processes", "proses_ram", "proses_gpu", "gpu_catatan",
              "gpu_ts"):
        assert k in m2.state, k
    assert isinstance(m2.state["gpu_catatan"], str), m2.state
    for k in ("proses_ram", "proses_gpu"):
        assert isinstance(m2.state[k], list) and len(m2.state[k]) <= 5, \
            m2.state[k]

    # ---- 5b) agen perbaikan pintar: pemakaian aplikasi tercatat ----
    now = time.time()
    hari = time.strftime("%Y-%m-%d")
    data = cek_pc.pemakaian_baru()
    cek_pc.pemakaian_catat(data, "Game.EXE", now)           # kunci jadi kecil
    cek_pc.pemakaian_catat(data, "game.exe", now)           # hari sama: 2 menit
    cek_pc.pemakaian_catat(data, "game.exe", now, menit=0)  # sentuh saja
    d = data["game.exe"]
    assert sum(d["menit"].values()) == 2 and d["terakhir"] == now, d
    cek_pc.pemakaian_catat(data, "", now)                   # nama kosong: abaikan
    assert "" not in data, data
    hari_tua = time.strftime("%Y-%m-%d", time.localtime(now - 20 * 86400))
    data["lama.exe"] = {"menit": {hari_tua: 60}, "terakhir": 0.0}
    asli_pem = cek_pc.PEMAKAIAN_FILE
    try:
        with tempfile.TemporaryDirectory() as tmp:
            cek_pc.PEMAKAIAN_FILE = os.path.join(tmp, "pemakaian.json")
            cek_pc.pemakaian_simpan(data)
            muat = cek_pc.pemakaian_buka()
            assert muat["game.exe"]["menit"] == {hari: 2}, muat
            assert not muat["lama.exe"]["menit"], muat   # hari tua dibuang
    finally:
        cek_pc.PEMAKAIAN_FILE = asli_pem

    # ---- 5c) klasifikasi: masih dipakai / rutin / jarang ----
    mon3 = cek_pc.Monitor.__new__(cek_pc.Monitor)
    kemarin = time.strftime("%Y-%m-%d", time.localtime(now - 86400))
    mon3.pemakaian = {
        "kerja.exe": {"menit": {hari: 40}, "terakhir": now - 60},
        "game.exe": {"menit": {hari: 35}, "terakhir": now - 4 * 3600},
        "sekali.exe": {"menit": {hari: 3}, "terakhir": now - 4 * 3600},
        "duahari.exe": {"menit": {hari: 6, kemarin: 6},
                        "terakhir": now - 5 * 3600},
        "fokus.exe": {"menit": {hari: 2}, "terakhir": now - 4 * 3600},
    }
    mon3._fokus_nama = "fokus.exe"
    assert mon3.app_baru_dipakai("kerja.exe")            # < 3,5 jam lalu
    assert mon3.app_baru_dipakai("FOKUS.EXE")            # jendela aktif sekarang
    assert not mon3.app_baru_dipakai("game.exe")         # sudah 4 jam tidak dipakai
    assert not mon3.app_baru_dipakai("takdikenal.exe")   # tanpa data
    assert mon3.app_rutin("kerja.exe")                   # 40 menit total
    assert mon3.app_rutin("duahari.exe")                 # 2 hari berbeda
    assert mon3.app_rutin("takdikenal.exe")              # tanpa data: anggap rutin
    assert not mon3.app_rutin("sekali.exe")              # 3 menit sehari: jarang
    assert not mon3.app_rutin("fokus.exe")               # 2 menit: jarang

    # ---- 5d) gerbang _pb_boleh_tutup ----
    mon3.perbaikan = {"tutup_program": True, "ditutup": 0, "jumlah": 0,
                      "riwayat": []}
    mon3._pb_tutup_nama = {}
    mon3._pb_ditolak = {}
    mon3._pb_setuju = None
    mon3._pb_aksi_t = 0.0
    cfg = {"tutup_program": "on"}
    izin, sebab, minta = mon3._pb_boleh_tutup("kerja.exe", cfg)
    assert not izin and not minta and "masih dipakai" in sebab, (izin, sebab, minta)
    izin, sebab, minta = mon3._pb_boleh_tutup("sekali.exe", cfg)
    assert izin and not minta and sebab == "", (izin, sebab, minta)   # jarang
    izin, sebab, minta = mon3._pb_boleh_tutup("game.exe", cfg)
    assert not izin and minta, (izin, sebab, minta)                   # rutin -> izin Telegram
    mon3._pb_ditolak["game.exe"] = now - 3600                         # ditolak 1 jam lalu
    izin, sebab, minta = mon3._pb_boleh_tutup("game.exe", cfg)
    assert not izin and not minta and "ditolak" in sebab, (izin, sebab, minta)
    mon3._pb_ditolak = {}
    mon3._pb_setuju = {"nama": "x.exe", "selesai": False}             # masih menunggu
    izin, sebab, minta = mon3._pb_boleh_tutup("game.exe", cfg)
    assert not izin and not minta and "menunggu" in sebab, (izin, sebab, minta)
    mon3._pb_setuju = None
    mon3.perbaikan["ditutup"] = cek_pc.PERBAIKAN_TUTUP_MAKS           # batas harian
    izin, sebab, minta = mon3._pb_boleh_tutup("sekali.exe", cfg)
    assert not izin and not minta and "batas harian" in sebab, (izin, sebab, minta)
    mon3.perbaikan["ditutup"] = 0
    mon3.perbaikan["tutup_program"] = False                           # dimatikan config
    izin, sebab, minta = mon3._pb_boleh_tutup("sekali.exe", cfg)
    assert not izin and not minta and "config" in sebab, (izin, sebab, minta)
    mon3.perbaikan["tutup_program"] = True

    # ---- 5e) minta izin lewat Telegram + jawaban TIDAK / YA ----
    terkirim = []
    asli_kirim = cek_pc.kirim_telegram
    asli_semua = cek_pc.cari_semua_pid
    asli_tutup = cek_pc.tutup_proses
    diputuskan = []
    try:
        cek_pc.kirim_telegram = lambda t: terkirim.append(t) or True
        cek_pc.cari_semua_pid = lambda nama: [111, 222]
        cek_pc.tutup_proses = lambda pid: diputuskan.append(pid) or True
        mon3._pb_minta_setuju("game.exe", "RAM 96% - uji")
        assert len(terkirim) == 1, terkirim
        for kata in ("YA", "TIDAK", "game.exe", "AGEN PERBAIKAN", "30 menit"):
            assert kata in terkirim[0], kata            # penjelasan lengkap
        assert mon3._pb_setuju["nama"] == "game.exe", mon3._pb_setuju
        mon3._pb_jawab_setuju(False)                     # -> DITOLAK
        assert mon3._pb_setuju["selesai"] and "game.exe" in mon3._pb_ditolak
        assert len(terkirim) == 2 and "dibiarkan" in terkirim[1], terkirim
        mon3._pb_minta_setuju("game.exe", "RAM 96% - uji")
        mon3._pb_jawab_setuju(True)                      # -> disetujui
        assert diputuskan == [111, 222], diputuskan      # semua prosesnya
        assert mon3.perbaikan["ditutup"] == 1, mon3.perbaikan
        assert "disetujui" in mon3.perbaikan["riwayat"][0]["tindakan"], \
            mon3.perbaikan["riwayat"]
        # izin gagal terkirim -> tidak ada permintaan yang menggantung
        terkirim[:] = []
        cek_pc.kirim_telegram = lambda t: False
        mon3._pb_setuju = None
        mon3._pb_minta_setuju("game.exe", "RAM 96% - uji")
        assert mon3._pb_setuju is None
    finally:
        cek_pc.kirim_telegram = asli_kirim
        cek_pc.cari_semua_pid = asli_semua
        cek_pc.tutup_proses = asli_tutup

    # ---- 5f) setuju_poll: hanya jawaban baru dari chat yang benar ----
    mon3._pb_setuju = {"nama": "game.exe", "ts": now, "selesai": False,
                       "alasan": "uji"}
    mon3._pb_setuju_offset = 0
    mon3._pb_ditolak = {}
    asli_TG = dict(cek_pc.TG)
    asli_getupd = cek_pc.telegram_getupdates

    def getupdates_palsu(token, offset=0, timeout=0):
        return {"result": [
            {"update_id": 7, "message": {"date": now - 100,
                                         "chat": {"id": 12345}, "text": "YA"}},
            {"update_id": 8, "message": {"date": now + 10,
                                         "chat": {"id": 999}, "text": "YA"}},
            {"update_id": 9, "message": {"date": now + 10,
                                         "chat": {"id": 12345},
                                         "text": "tidak"}}]}
    try:
        cek_pc.TG.update(on=True, siap=True, token="t", chat="12345")
        cek_pc.telegram_getupdates = getupdates_palsu
        mon3.setuju_poll()
        # pesan lama & chat salah dilewati; "tidak" dari chat benar dipakai
        assert mon3._pb_setuju_offset == 10, mon3._pb_setuju_offset
        assert mon3._pb_setuju["selesai"], mon3._pb_setuju
        assert "game.exe" in mon3._pb_ditolak, mon3._pb_ditolak
        # hangus tanpa jawaban 30 menit -> tidak ditutup, tanpa bertanya lagi
        mon3._pb_setuju = {"nama": "game.exe", "ts": now - 31 * 60,
                           "selesai": False}
        mon3._pb_ditolak = {}
        mon3.setuju_poll()
        assert mon3._pb_setuju["selesai"] and not mon3._pb_ditolak
    finally:
        cek_pc.telegram_getupdates = asli_getupd
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)

    # ---- 6) dashboard: tiga daftar live ada, kartu riwayat hilang,
    #          Agen Analisis tetap digambar dari /api/analisa ----
    p = cek_pc.PAGE_HTML
    for elemen in ('id="plist"', 'id="plram"', 'id="plgpu"',
                   'id="plram-judul"', 'id="plgpu-judul"',
                   'id="agcpu"', 'id="agram"', 'id="ag-sub"'):
        assert elemen in p, "kartu live/agen kurang " + elemen
    assert "Riwayat 24 Jam" not in p, "kartu riwayat harusnya dihapus"
    for hilang in ('id="ancpu"', 'id="anram"', 'id="an-sub"'):
        assert hilang not in p, "sisa kartu riwayat: " + hilang
    assert "s.proses_ram" in p and "s.proses_gpu" in p, "daftar baru digambar"
    assert "gpu_catatan" in p and "jamDari(" in p, "catatan & jam GPU tampil"
    assert "renderAgen(d);" in p and "/api/analisa" in p, "agen tetap ada"

    # pencatatan 24 jam (bahan Agen Analisis) tidak berubah
    d = cek_pc.analisa_baru()
    cek_pc.analisa_catat(d, {"tes.exe": {"cpu": 5.0, "mem": 123}},
                         time.time())
    r = cek_pc.analisa_ringkas(d, time.time())
    assert r["cpu"] and r["cpu"][0]["name"] == "tes.exe", r

    # ---- 7) pasangan berkas seumur ----
    folder = os.path.dirname(os.path.abspath(cek_pc.__file__))
    with open(os.path.join(folder, "cek_pc_b.py"), encoding="utf-8") as f:
        v_b = cek_pc.versi_b_dari_kode(f.read())
    assert cek_pc.versi_tuple(v_b) >= (1, 14, 3), v_b

    print("Cek fitur v1.14.3 (RAM & GPU live, riwayat 24 jam milik agen) "
          "lulus.")


def tes_v1_14_4():
    """v1.14.4: laporan harian Telegram jadi ringkas, kabar alamat
    internet tidak lagi mengulang IP lokal, dan sensor suhu yang macet
    (nilainya tidak pernah berubah - pin tak tersambung) disembunyikan."""
    assert cek_pc.versi_tuple(cek_pc.__version__) >= (1, 14, 4), cek_pc.__version__

    # ---- 1) laporan singkat: 3 teratas per daftar + sebab utamanya ----
    r = {"jam": 24,
         "cpu": [{"name": "a.exe", "avg": 10.0, "puncak": 30.0, "aktif": 24},
                 {"name": "b.exe", "avg": 5.0, "puncak": 8.0, "aktif": 24},
                 {"name": "c.exe", "avg": 3.0, "puncak": 4.0, "aktif": 24},
                 {"name": "d.exe", "avg": 2.0, "puncak": 3.0, "aktif": 10}],
         "ram": [{"name": "a.exe", "avg": 2 * 1024 ** 3,
                  "puncak": 3 * 1024 ** 3, "aktif": 24},
                 {"name": "e.exe", "avg": 1 * 1024 ** 3,
                  "puncak": 2 * 1024 ** 3, "aktif": 24},
                 {"name": "f.exe", "avg": 512 * 1048576,
                  "puncak": 900 * 1048576, "aktif": 24},
                 {"name": "g.exe", "avg": 100 * 1048576,
                  "puncak": 200 * 1048576, "aktif": 24}]}
    penuh = cek_pc.analisa_teks(r, "PC-KU")
    singkat = cek_pc.analisa_teks(r, "PC-KU", singkat=True)
    assert len(singkat.split("\n")) < len(penuh.split("\n"))    # makin pendek
    assert singkat.count("\n") <= 10, singkat
    for nama in ("a.exe", "b.exe", "c.exe", "e.exe", "f.exe"):
        assert nama in singkat, nama
    for nama in ("d.exe", "g.exe"):                # hanya 3 teratas
        assert nama not in singkat, nama
    assert "(baru" not in singkat                   # data genap 24 jam
    r["jam"] = 5
    assert "(baru 5 jam data)" in cek_pc.analisa_teks(r, "PC-KU", singkat=True)
    # laporan lengkap (laporan_24jam.txt) tidak berubah
    assert "Paling memberatkan CPU:" in penuh and "data 24 jam terakhir" in penuh

    k = {"cpu": {"name": "a.exe", "avg": 10.0, "puncak": 30.0, "aktif": 24,
                 "proses": 3,
                 "kenapa": ["bekerja nyaris tanpa henti - tercatat aktif di "
                            "24 dari 24 jam tanpa jeda berarti"]},
         "ram": {"name": "a.exe", "avg": 2 * 1024 ** 3,
                 "puncak": 3 * 1024 ** 3, "aktif": 24, "proses": 3,
                 "kenapa": ["pemakaian stabil di sekitar 2.0 GB sepanjang "
                            "hari - program memang menampung banyak data"]},
         "catatan": ""}
    ks = cek_pc.analisa_kenapa_teks(k, singkat=True)
    assert "CPU terberat: a.exe" in ks and "bekerja nyaris tanpa henti" \
        in ks, ks
    assert "tanpa jeda berarti" not in ks, ks      # cukup bagian intinya
    assert "RAM terbesar: a.exe" in ks and "pemakaian stabil di sekitar " \
        "2.0 GB" in ks, ks
    assert cek_pc.analisa_kenapa_teks({"cpu": None, "ram": None},
                                      singkat=True) == ""
    assert "ANALISA AGEN" in cek_pc.analisa_kenapa_teks(k)   # versi penuh utuh

    # ---- 2) tunnel siap -> kabar SINGKAT, IP lokal tidak diulang ----
    terkirim = []
    asli_TG = dict(cek_pc.TG)
    asli_kirim = cek_pc.kirim_telegram
    port_lama, tun_lama = cek_pc.PORT, cek_pc.TUNNEL_URL
    try:
        cek_pc.kirim_telegram = lambda t: terkirim.append(t) or True
        cek_pc.PORT = 8000
        cek_pc.TG.update({"token": "t", "chat": "1", "on": True, "siap": True,
                          "last_key": ("192.168.1.5", None), "last_time": 0.0,
                          "err_time": 0.0, "mulai_terkirim": True,
                          "kirim_ip": "192.168.1.5", "kirim_key": None})
        cek_pc.TUNNEL_URL = "https://baru-cek.trycloudflare.com"
        cek_pc.telegram_alamat("192.168.1.5")       # hanya internet yang baru
        cek_pc.telegram_kirim_pesanan()
        assert len(terkirim) == 1, terkirim
        assert "192.168.1.5" not in terkirim[0], terkirim[0]   # tidak dobel
        assert "Satu Wi-Fi" not in terkirim[0], terkirim[0]
        assert "baru-cek.trycloudflare.com" in terkirim[0], terkirim[0]
        # IP lokal benar-benar berubah -> pesan alamat lengkap seperti biasa
        cek_pc.TG["last_key"] = ("192.168.1.5", cek_pc.TUNNEL_URL)
        cek_pc.TG["last_time"] = 0.0
        cek_pc.telegram_alamat("192.168.1.77")
        cek_pc.telegram_kirim_pesanan()
        assert len(terkirim) == 2 and "192.168.1.77" in terkirim[1], terkirim
        assert "Satu Wi-Fi" in terkirim[1], terkirim[1]
    finally:
        cek_pc.kirim_telegram = asli_kirim
        cek_pc.TG.clear(); cek_pc.TG.update(asli_TG)
        cek_pc.PORT, cek_pc.TUNNEL_URL = port_lama, tun_lama

    # ---- 3) sensor suhu macet (tetap 90+ derajat) disembunyikan ----
    mon = cek_pc.Monitor.__new__(cek_pc.Monitor)
    mon._temps_macet = {}
    mon._temps_note = ""
    tampil = None
    for i in range(cek_pc.SUHU_MACET_BACA):
        tampil = mon._saring_suhu_macet(
            [{"label": "Temperature #3", "value": 92.0},
             {"label": "CPU Package", "value": 45.0 + 0.1 * i}])
        if i < cek_pc.SUHU_MACET_BACA - 1:
            assert len(tampil) == 2, tampil   # belum terbukti: masih tampil
    assert [t["label"] for t in tampil] == ["CPU Package"], tampil
    # masih macet -> tetap tersembunyi; nilainya berubah -> hidup lagi
    assert len(mon._saring_suhu_macet(
        [{"label": "Temperature #3", "value": 92.0},
         {"label": "CPU Package", "value": 50.0}])) == 1
    hidup = mon._saring_suhu_macet(
        [{"label": "Temperature #3", "value": 93.5},
         {"label": "CPU Package", "value": 50.0}])
    assert len(hidup) == 2 and hidup[0]["value"] == 93.5, hidup
    # macet tapi nilainya rendah -> tetap dimunculkan (bisa jadi sungguhan)
    mon2 = cek_pc.Monitor.__new__(cek_pc.Monitor)
    mon2._temps_macet = {}
    mon2._temps_note = ""
    for _ in range(cek_pc.SUHU_MACET_BACA * 2):
        tampil2 = mon2._saring_suhu_macet(
            [{"label": "Temperature #5", "value": 40.0}])
    assert tampil2 == [{"label": "Temperature #5", "value": 40.0}], tampil2
    # satu-satunya sensor macet -> daftar kosong + catatan yang menjelaskan
    mon3 = cek_pc.Monitor.__new__(cek_pc.Monitor)
    mon3._temps_macet = {}
    mon3._temps_note = ""
    for _ in range(cek_pc.SUHU_MACET_BACA):
        tampil3 = mon3._saring_suhu_macet(
            [{"label": "Temperature #7", "value": 88.0}])
    assert tampil3 == [] and mon3._temps_note, mon3._temps_note

    print("Cek fitur v1.14.4 (laporan ringkas + alamat tanpa dobel + "
          "sensor macet) lulus.")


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
    tes_v1_11()
    tes_v1_12_2()
    tes_v1_13()
    tes_v1_14()
    tes_v1_14_1()
    tes_v1_14_2()
    tes_v1_14_3()
    tes_v1_14_4()
    print("Semua cek lulus.")


if __name__ == "__main__":
    main()
