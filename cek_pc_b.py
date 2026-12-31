# ==================================================================
#  LAN - PUSAT & ANAK (v1.10)
# ==================================================================
# PC yang tersambung LAN tetapi tidak semuanya punya internet:
#   PUSAT = PC yang bisa membuka GitHub (internet hidup). Ia menyajikan
#           berkas pembaruan ke LAN dan meneruskan laporan anak ke bot
#           Telegram yang sama (setiap pesan memakai nama PC-nya, jadi
#           kelihatan laporan itu punya PC yang mana).
#   ANAK  = PC yang tidak bisa membuka GitHub. Ia mencari pusat lewat
#           siaran UDP di LAN, mengambil pembaruan dari pusat, dan
#           mengirim laporannya lewat pusat.
# Peran ditentukan OTOMATIS tanpa pengaturan; bila hasil otomatis kurang
# pas, buat file PERAN.txt berisi tulisan "pusat" atau "anak" untuk
# memaksa perannya. Jalankan IZIN_FIREWALL_LAN.bat sekali di tiap PC
# agar Windows mengizinkan TCP 8900-8909 dan UDP 8901.

LAN_FILE_BOLEH = ("cek_pc.py", "cek_pc_b.py", "version.txt",
                  "MULAI_CEK_PC.bat", "STOP_CEK_PC.bat", "README.md",
                  "PANDUAN.txt", "test_cek_pc.py", "IZIN_FIREWALL_LAN.bat")


def lan_versi_pusat():
    """Nomor versi yang disajikan pusat ini (isi version.txt / versi program)."""
    try:
        with open(os.path.join(BASE_DIR, "version.txt"), encoding="utf-8") as f:
            isi = f.read().strip()
        if isi:
            return isi
    except OSError:
        pass
    return __version__


def lan_status_teks():
    """Satu baris keadaan LAN untuk dashboard & alamat_ip.txt (v1.10)."""
    p = lan_pusat_aktif()
    if LAN["peran"] == "pusat":
        return "pusat - melayani LAN di port %s" % (LAN.get("port") or LAN_PORT_HTTP)
    if LAN["peran"] == "anak" and p:
        return "anak - lewat pusat %s (%s:%s)" % (p.get("nama"), p.get("ip"), p.get("port"))
    if p:
        return "menemukan pusat %s (%s:%s)" % (p.get("nama"), p.get("ip"), p.get("port"))
    return "berdiri sendiri (belum ada pusat di LAN)"


def lan_peran_paksa():
    """Baca PERAN.txt; "pusat"/"anak" memaksa peran, lainnya deteksi otomatis."""
    try:
        with open(LAN_FILE_PUSAT, encoding="utf-8") as f:
            isi = f.read().strip().lower()
    except OSError:
        return ""
    if isi.startswith("pusat"):
        return "pusat"
    if isi.startswith("anak"):
        return "anak"
    return ""


def lan_atur_peran(peran):
    """Ganti peran LAN sekali saja (dengan catatan di log)."""
    if LAN["peran"] != peran:
        LAN["peran"] = peran
        if peran:
            log("[i] Peran LAN PC ini: %s." % peran)


def lan_catat_pusat(info):
    """Simpan alamat pusat yang baru terdengar dari siaran UDP."""
    if info.get("ip") == local_ip():
        return                          # siaran sendiri: bukan pusat lain
    with LAN["kunci"]:
        lama = LAN["pusat"]
        if lama and lama.get("ip") == info.get("ip") \
                and lama.get("port") == info.get("port"):
            lama.update(t=info.get("t") or time.time(),
                        versi=info.get("versi") or "")
            return
        LAN["pusat"] = dict(info)
    log("[i] Pusat ditemukan di LAN: %s (%s:%s) versi v%s."
        % (info.get("nama"), info.get("ip"), info.get("port"),
           info.get("versi") or "?"))


def lan_pusat_aktif():
    """Alamat pusat yang masih segar (siaran terakhir < LAN_HIDUP_MAKS detik)."""
    with LAN["kunci"]:
        p = LAN["pusat"]
        if p and time.time() - p.get("t", 0.0) <= LAN_HIDUP_MAKS:
            return p
    return None


def lan_http(url, data=None, timeout=8.0):
    """Kirim/ambil HTTP ke pusat di LAN (koneksi lokal, tanpa proxy)."""
    req = urllib.request.Request(url, data=data)
    buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
    with buka(req, timeout=timeout) as r:
        return r.read()


def lan_manifest():
    """Daftar berkas yang bisa diambil anak dari pusat ini (v1.10)."""
    berkas = []
    for nama in LAN_FILE_BOLEH:
        try:
            with open(os.path.join(BASE_DIR, nama), "rb") as f:
                isi = f.read()
        except OSError:
            continue
        berkas.append({"nama": nama, "sha1": hashlib.sha1(isi).hexdigest(),
                       "ukuran": len(isi)})
    return {"program": "CekPC", "versi": lan_versi_pusat(), "berkas": berkas}


def lan_cek_versi_pusat():
    """Versi terbaru di pusat LAN; kembalikan (versi_baru, info_pusat)."""
    p = lan_pusat_aktif()
    if not p:
        return None, None
    try:
        isi = lan_http("http://%s:%d/lan/version.txt" % (p["ip"], p["port"]),
                       timeout=8).decode("utf-8").strip()
    except Exception:
        return None, p
    if isi and versi_tuple(isi) > versi_tuple(__version__):
        return isi, p
    return None, p


def lan_pasang_dari_pusat(v_baru, p, skrip_tujuan=None, folder_tujuan=None):
    """Unduh & pasang pembaruan dari pusat di LAN (seperti dari GitHub).

    Semua berkas diperiksa sidik jarinya (SHA-1) satu per satu - berkas
    yang rusak di tengah jalan tidak akan pernah dipasang. cek_pc.py
    juga di-compile dulu untuk memastikan isinya utuh.
    skrip_tujuan / folder_tujuan: dipakai pengujian; tanpanya pembaruan
    ditulis ke file dan folder program ini sendiri.
    """
    log("[i] Mengunduh pembaruan dari pusat %s (%s:%s)..."
        % (p.get("nama"), p.get("ip"), p.get("port")))
    try:
        man = json.loads(lan_http("http://%s:%d/lan/manifest"
                                  % (p["ip"], p["port"]),
                                  timeout=10).decode("utf-8"))
        unduh = {}
        for b in man.get("berkas") or []:
            nama = str(b.get("nama") or "")
            if nama not in LAN_FILE_BOLEH:
                continue
            isi = lan_http("http://%s:%d/lan/file/%s"
                           % (p["ip"], p["port"], nama), timeout=60)
            if hashlib.sha1(isi).hexdigest() != b.get("sha1"):
                raise ValueError("sidik jari (SHA-1) %s tidak cocok" % nama)
            unduh[nama] = isi
    except Exception as e:
        log("[X] Gagal mengunduh dari pusat: %s" % e)
        return False
    if "cek_pc.py" not in unduh:
        log("[X] Pusat tidak menyajikan cek_pc.py. Pembaruan dibatalkan.")
        return False
    kode = unduh["cek_pc.py"].decode("utf-8", "replace")
    try:
        compile(kode, "cek_pc.py", "exec")       # pastikan file tidak rusak
        if "cek_pc_b.py" in unduh:
            compile(unduh["cek_pc_b.py"].decode("utf-8", "replace"),
                    "cek_pc_b.py", "exec")
    except SyntaxError as e:
        log("[X] Berkas dari pusat tidak valid (%s). Pembaruan dibatalkan." % e)
        return False
    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
    if not m or versi_tuple(m.group(1)) <= versi_tuple(__version__):
        log("[X] Berkas dari pusat bukan versi lebih baru. Pembaruan dibatalkan.")
        return False
    skrip = skrip_tujuan or os.path.abspath(__file__)
    try:
        shutil.copy2(skrip, skrip + ".lama")      # cadangan versi lama
    except OSError:
        pass
    sementara = skrip + ".baru"
    try:
        with open(sementara, "wb") as f:
            f.write(unduh["cek_pc.py"])
        os.replace(sementara, skrip)
    except OSError as e:
        log("[X] Gagal menulis file baru: %s" % e)
        return False
    # berkas pendamping (.bat, PANDUAN, dsb.) ikut diperbarui bila ada
    tujuan = folder_tujuan or BASE_DIR
    for nama, isi in unduh.items():
        if nama == "cek_pc.py":
            continue
        try:
            with open(os.path.join(tujuan, nama), "wb") as f:
                f.write(isi)
        except OSError:
            pass
    log("[ok] Pembaruan dari pusat selesai: v%s -> v%s (cadangan: cek_pc.py.lama)"
        % (__version__, v_baru))
    return True


def lan_kirim_laporan(teks):
    """Anak: kirim laporan ke pusat di LAN. True bila terkirim/masuk antrean.

    Dipakai bila pengiriman langsung ke Telegram gagal (PC tanpa internet).
    Pesan diberi nama PC bila belum ada, supaya di Telegram kelihatan
    laporan itu punya PC yang mana. Bila pusat sedang tidak dapat
    dihubungi, laporan disimpan di antrean lokal dan dicoba lagi berkala.
    """
    if not teks:
        return False
    nama = platform.node() or "PC"
    if nama.lower() not in teks[:80].lower():
        teks = "[CekPC] %s (anak)\n%s" % (nama, teks)
    p = lan_pusat_aktif()
    if p:
        try:
            data = json.dumps({"nama_pc": nama, "teks": teks[:3900]}).encode("utf-8")
            balasan = lan_http("http://%s:%d/lan/lapor" % (p["ip"], p["port"]),
                               data=data, timeout=6)
            if json.loads(balasan.decode("utf-8")).get("ok"):
                return True
        except Exception:
            pass
    with LAN["kunci"]:
        q = LAN["antrian_lapor"]
        if len(q) >= 30:
            q.pop(0)
        q.append(teks[:3900])
    return True                     # masuk antrean: akan dicoba lagi berkala


def lan_anak_kosongkan():
    """Anak: kirim laporan yang tertantrian ke pusat (satu per satu)."""
    while True:
        p = lan_pusat_aktif()
        if not p:
            return
        with LAN["kunci"]:
            if not LAN["antrian_lapor"]:
                return
            teks = LAN["antrian_lapor"][0]
        try:
            data = json.dumps({"nama_pc": platform.node() or "PC",
                               "teks": teks}).encode("utf-8")
            balasan = lan_http("http://%s:%d/lan/lapor" % (p["ip"], p["port"]),
                               data=data, timeout=6)
            ok = bool(json.loads(balasan.decode("utf-8")).get("ok"))
        except Exception:
            ok = False
        if not ok:
            return                  # pusat belum bisa dihubungi: nanti lagi
        with LAN["kunci"]:
            if LAN["antrian_lapor"] and LAN["antrian_lapor"][0] == teks:
                LAN["antrian_lapor"].pop(0)


def lan_simpan_status():
    """Pusat: simpan laporan status anak ke file (tahan restart)."""
    with LAN["kunci"]:
        anak = {k: {"nama": v.get("nama") or k,
                    "teks": v.get("teks") or "",
                    "t": v.get("t") or 0.0}
                for k, v in LAN["status_anak"].items()}
    try:
        with open(LAN_STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump(anak, f)
    except OSError:
        pass


def lan_muat_status():
    """Pusat: muat kembali laporan status anak (yang basi dibuang)."""
    try:
        with open(LAN_STATUS_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return
    if not isinstance(data, dict):
        return
    batas = time.time() - 7 * 86400      # lebih tua dari 7 hari: buang
    with LAN["kunci"]:
        for k, v in data.items():
            if not isinstance(v, dict):
                continue
            t = float(v.get("t") or 0.0)
            if t < batas:
                continue
            LAN["status_anak"][str(k)[:40]] = {
                "nama": str(v.get("nama") or k)[:40],
                "teks": str(v.get("teks") or "")[:1900], "t": t}


def lan_detak_sekali():
    """Anak: kirim kondisi singkat PC ini ke pusat (tiap beberapa menit).

    Pusat menyimpan laporan terakhir tiap anak, jadi perintah /pc di
    bot Telegram selalu punya data segar dari semua PC.
    """
    p = lan_pusat_aktif()
    if not p:
        return False
    try:
        data = json.dumps({"nama_pc": platform.node() or "PC",
                           "teks": status_singkat()[:1900]}).encode("utf-8")
        balasan = lan_http("http://%s:%d/lan/detak" % (p["ip"], p["port"]),
                           data=data, timeout=6)
        return bool(json.loads(balasan.decode("utf-8")).get("ok"))
    except Exception:
        return False


def lan_dengar_loop():
    """Anak: dengarkan siaran "aku pusat" di LAN (UDP 8901)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("", LAN_PORT_SIAR))
    except OSError as e:
        log("[!] Pendengar siaran LAN tidak bisa menyala: %s" % e)
        return
    while True:
        try:
            data, alamat = s.recvfrom(2048)
            info = json.loads(data.decode("utf-8"))
            if info.get("program") != "CekPC":
                continue
            ip = str(info.get("ip") or alamat[0])
            lan_catat_pusat({"nama": str(info.get("nama") or "PC")[:40],
                             "ip": ip,
                             "port": int(info.get("port") or LAN_PORT_HTTP),
                             "versi": str(info.get("versi") or ""),
                             "t": time.time()})
        except Exception:
            time.sleep(1)


def lan_mulai_server_pusat():
    """Pusat: pasang server berkas pembaruan di LAN; kembalikan port atau None."""
    if LAN["server"] is not None:
        return LAN["port"]
    for port in range(LAN_PORT_HTTP, LAN_PORT_HTTP + 10):
        try:
            srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
        except OSError:
            continue
        srv.daemon_threads = True
        LAN["server"] = srv
        LAN["port"] = port
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        log("[i] Pusat siap melayani LAN di port %d (TCP)." % port)
        log("    Bila PC lain tidak menemukan pusat ini, jalankan sekali di")
        log("    PC ini: IZIN_FIREWALL_LAN.bat (klik kanan - Run as administrator).")
        return port
    log("[!] Semua port %d-%d sibuk - pusat tidak melayani LAN."
        % (LAN_PORT_HTTP, LAN_PORT_HTTP + 9))
    return None


def lan_siar_sekali():
    """Pusat: kirim satu siaran "aku pusat" ke seluruh LAN (UDP 8901)."""
    port = LAN["port"] or LAN_PORT_HTTP
    isi = json.dumps({"program": "CekPC", "nama": platform.node() or "PC",
                      "ip": local_ip(), "port": port,
                      "versi": __version__}).encode("utf-8")
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.sendto(isi, ("<broadcast>", LAN_PORT_SIAR))
    except Exception:
        pass
    finally:
        s.close()


def lan_pusat_teruskan():
    """Pusat: teruskan laporan anak yang tertantrion ke Telegram (satu per satu)."""
    with LAN["kunci"]:
        if not LAN["antrian_pusat"]:
            return
        item = LAN["antrian_pusat"][0]
    if kirim_telegram(item["teks"]):
        with LAN["kunci"]:
            if LAN["antrian_pusat"] and LAN["antrian_pusat"][0] is item:
                LAN["antrian_pusat"].pop(0)
    # gagal (mis. Telegram sedang sibuk): tetap di antrean, dicoba lagi nanti


def lan_loop():
    """Thread LAN (v1.10): tentukan peran, jalankan siaran/antrean/pusat.

    Peran otomatis: PC yang GitHub-nya masih terbaca (dicatat cek_versi_baru
    di thread pembaruan) menjadi pusat; PC yang mendengar siaran pusat dan
    bukan pusat menjadi anak. File PERAN.txt bisa memaksa keduanya.
    """
    lan_muat_status()      # v1.10: laporan status anak tahan restart
    threading.Thread(target=lan_dengar_loop, daemon=True).start()
    while True:
        try:
            paksa = lan_peran_paksa()
            github_terbaca = (time.time() - LAN.get("github_t", 0.0)
                              < 2 * UPDATE_INTERVAL)
            if paksa:
                peran = paksa
            elif github_terbaca:
                peran = "pusat"
            elif lan_pusat_aktif():
                peran = "anak"
            else:
                peran = ""
            lan_atur_peran(peran)
            if LAN["peran"] == "pusat":
                if lan_mulai_server_pusat():
                    lan_siar_sekali()
                lan_pusat_teruskan()
            elif LAN["peran"] == "anak":
                lan_anak_kosongkan()
                # v1.10: detak - laporan kondisi singkat untuk /pc
                if time.time() - LAN["detak_t"] >= LAN_DETAK_JEDA:
                    LAN["detak_t"] = time.time()
                    lan_detak_sekali()
        except Exception:
            pass
        time.sleep(15 if LAN["peran"] != "pusat" else LAN_SIAR_JEDA)


# ==================================================================
#  PERINTAH BOT: /pc - cek PC mana pun kapan pun (v1.10)
# ==================================================================

def umur_teks(detik):
    """Berapa lama laporan itu masuk: 'baru saja', '5 mnt lalu', dst."""
    detik = max(0, int(detik))
    if detik < 120:
        return "baru saja"
    if detik < 90 * 60:
        return "%d mnt lalu" % round(detik / 60)
    if detik < 36 * 3600:
        return "%d jam lalu" % round(detik / 3600)
    return "%d hari lalu" % round(detik / 86400)


def status_semua_pc(cari=""):
    """Susun jawaban perintah /pc: pusat (langsung) + semua anak.

    cari tidak kosong: hanya PC yang namanya memuat teks itu.
    Anak yang pernah melapor tapi laporannya hilang (mis. pusat baru
    restart dan filenya basi) tetap tercantum dengan waktu terakhir
    terlihat, jadi selalu kelihatan PC mana saja yang ikut terpantau.
    """
    aku = platform.node() or "PC"

    def cocok(nama):
        return (not cari) or cari.lower() in (nama or "").lower()

    with LAN["kunci"]:
        anak = {k: dict(v) for k, v in LAN["status_anak"].items()}
    bagian = []
    if cocok(aku):
        bagian.append("[%s - pusat, LANGSUNG]\n%s" % (aku, status_singkat()))
    for k in sorted(anak, key=lambda x: (anak[x].get("t") or 0), reverse=True):
        d = anak[k]
        nama = d.get("nama") or k
        if not cocok(nama):
            continue
        umur = umur_teks(time.time() - (d.get("t") or 0))
        isi = d.get("teks") or "(belum pernah mengirim laporan status)"
        bagian.append("[%s - anak, laporan %s]\n%s" % (nama, umur, isi))
    if not bagian:
        daftar = ", ".join([aku] + [d.get("nama") or k for k, d in anak.items()])
        return ("[CekPC] Tidak ada PC yang cocok dengan \"%s\".\n"
                "PC yang dikenal: %s" % (cari, daftar))
    kepala = "[CekPC] Status PC - %s" % time.strftime("%d/%m/%Y %H:%M")
    if cari:
        kepala += " (cari: %s)" % cari
    return kepala + "\n\n" + "\n\n".join(bagian)


def telegram_jawab_perintah(teks):
    """v1.10: ubah pesan yang masuk ke bot menjadi jawaban (atau '')."""
    kata = (teks or "").split()
    if not kata:
        return ""
    cmd = kata[0].lstrip("/").partition("@")[0].lower()
    if cmd in ("pc", "status", "semua", "cek", "lihat"):
        return status_semua_pc(" ".join(kata[1:]).strip())
    if cmd in ("help", "bantuan", "mulai", "start", "tolong"):
        return ("[CekPC] Perintah yang dikenal (v%s):\n"
                "  /pc         - kondisi semua PC sekarang\n"
                "  /pc <nama>  - kondisi satu PC saja\n"
                "  /help       - daftar perintah ini\n"
                "Laporan penting tetap dikirim otomatis: alamat IP saat "
                "menyala, peringatan, dan laporan harian tiap PC."
                % __version__)
    return ""


def telegram_perintah_loop():
    """v1.10: dengarkan perintah /pc dari bot (hanya dijalankan pusat).

    Hanya pusat (PC yang punya internet) yang mendengarkan bot. Bila
    dua PC sama-sama mendengarkan, Telegram menolak salah satunya
    (HTTP 409) - itu dideteksi lalu didiamkan sementara supaya tidak
    saling berebut jawaban. Hanya chat_id yang terdaftar di
    config_telegram.txt yang dijawab; orang lain yang menemukan bot
    tidak menerima apa pun.
    """
    offset = 0
    jeda = 5.0
    while True:
        try:
            if not (TG["on"] and TG["siap"]) or LAN["peran"] != "pusat":
                time.sleep(10)
                continue
            data = urlencode({"offset": offset, "timeout": 25}).encode("utf-8")
            req = urllib.request.Request(TELEGRAM_API % (TG["token"], "getUpdates"),
                                         data=data)
            buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
            with buka(req, timeout=35) as r:
                hasil = json.loads(r.read().decode("utf-8"))
            jeda = 5.0
            for u in hasil.get("result") or []:
                offset = max(offset, u["update_id"] + 1)
                m = u.get("message") or u.get("channel_post") or {}
                chat = (m.get("chat") or {}).get("id")
                if str(chat) != str(TG["chat"]):
                    continue           # bukan chat yang terdaftar: diam saja
                jawab = telegram_jawab_perintah((m.get("text") or "").strip())
                if jawab and not kirim_telegram(jawab):
                    time.sleep(2)      # pengiriman lain sedang berjalan
                    kirim_telegram(jawab)
        except urllib.error.HTTPError as e:
            if e.code == 409:          # PC lain juga mendengarkan bot ini
                jeda = 120.0
                if time.time() - TG["err_time"] > 600:
                    TG["err_time"] = time.time()
                    log("[!] Bot ini juga didengarkan PC lain - perintah /pc")
                    log("    dari PC ini didiamkan sementara (tidak berebut).")
            else:
                jeda = 15.0
            time.sleep(jeda)
        except Exception:
            time.sleep(jeda)
