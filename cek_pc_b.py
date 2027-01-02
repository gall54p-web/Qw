# ==================================================================
#  LANJUTAN PROGRAM: cek_pc_b.py (bagian 2 dari cek_pc.py)
# ==================================================================
# Berkas ini dimuat oleh cek_pc.py lewat exec() ke dalam namespace
# yang sama, jadi keduanya selalu diperbarui BERSAMA. Isinya: tunnel
# Cloudflare, dashboard web, pengelolaan proses, dan main().

# v1.12.2: penanda usia berkas ini - cek_pc.py membandingkannya dengan
# versinya sendiri; bila tidak sama (pasangan berkas tidak seumur),
# pasangan yang benar diunduh lagi otomatis.
CEK_PC_B_VERSI = "1.14.3"

# ==================================================================
#  TUNNEL CLOUDFLARE (akses dari internet)
# ==================================================================

def find_cloudflared():
    name = "cloudflared.exe" if IS_WINDOWS else "cloudflared"
    for base in (BASE_DIR, os.path.join(BASE_DIR, "bin")):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            return p
    return shutil.which("cloudflared")


def download_cloudflared():
    plat = platform.system()
    mach = platform.machine().lower()
    if plat == "Windows" and mach in ("amd64", "x86_64"):
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
        name = "cloudflared.exe"
    elif plat == "Linux" and mach in ("amd64", "x86_64", "aarch64", "arm64"):
        arm = "arm64" if "arm" in mach else "amd64"
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-" + arm
        name = "cloudflared"
    else:
        log("[X] Unduh cloudflared manual dari:")
        log("    https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/")
        return None
    dst = os.path.join(BASE_DIR, name)
    if os.path.isfile(dst):
        return dst
    log("[i] Mengunduh cloudflared dari situs resmi Cloudflare...")

    def hook(n, bs, total):
        if total > 0:
            pct = min(100, int(n * bs * 100.0 / total))
            print("    progres %3d%%" % pct, end="\r", flush=True)

    try:
        unduh_url(url, dst, reporthook=hook)   # v1.9: tahan sertifikat tak dikenal
        print()
        if plat == "Linux":
            os.chmod(dst, 0o755)
        return dst
    except Exception as e:
        log("")
        log("[X] Unduhan gagal: %s" % e)
        try:
            os.remove(dst)
        except Exception:
            pass
        return None


def segarkan_cloudflared():
    """Ganti binary cloudflared (unduhan kita) bila sudah tua (v1.4).

    cloudflared versi lama bisa lambat / gagal membuat tunnel di
    jaringan baru. Salinan milik kita di folder program diganti versi
    terbaru dari halaman resmi Cloudflare bila sudah lebih tua dari
    +-120 hari; cloudflared milik winget tidak disentuh (diperbarui
    winget sendiri). Gagal unduh bukan masalah: versi lama dipakai.
    """
    nama = "cloudflared.exe" if IS_WINDOWS else "cloudflared"
    berkas = os.path.join(BASE_DIR, nama)
    if not os.path.isfile(berkas):
        return
    try:
        umur = time.time() - os.path.getmtime(berkas)
    except OSError:
        return
    if umur < CLOUDFLARED_MAKS_UMUR:
        return
    plat = platform.system()
    mach = platform.machine().lower()
    if plat == "Windows" and mach in ("amd64", "x86_64"):
        url = ("https://github.com/cloudflare/cloudflared/releases/latest/"
               "download/cloudflared-windows-amd64.exe")
    elif plat == "Linux" and mach in ("amd64", "x86_64", "aarch64", "arm64"):
        url = ("https://github.com/cloudflare/cloudflared/releases/latest/"
               "download/cloudflared-linux-"
               + ("arm64" if "arm" in mach else "amd64"))
    else:
        return
    log("[i] cloudflared sudah %d hari - mengunduh versi terbaru..."
        % int(umur // 86400))
    sementara = berkas + ".baru"
    try:
        unduh_url(url, sementara)          # v1.9: tahan sertifikat tak dikenal
        if os.path.getsize(sementara) < 5 * 1024 * 1024:
            raise ValueError("ukuran unduhan tidak wajar")
        if plat == "Linux":
            os.chmod(sementara, 0o755)
        os.replace(sementara, berkas)       # gagal bila exe sedang jalan
        log("[ok] cloudflared diperbarui ke versi terbaru.")
    except Exception as e:
        log("[!] Gagal menyegarkan cloudflared (%s); lanjut versi lama." % e)
        try:
            os.remove(sementara)
        except Exception:
            pass


def start_tunnel(port):
    global TUNNEL_PROC
    exe = find_cloudflared()
    if not exe:
        log("")
        log("[!] cloudflared belum terpasang (diperlukan untuk mode internet).")
        try:
            ans = input("    Unduh otomatis sekarang? (Y/n): ").strip().lower()
        except EOFError:
            ans = "y"
        if ans in ("", "y", "ya"):
            exe = download_cloudflared()
        if not exe:
            log("[i] Mode internet dibatalkan. Tetap bisa dipakai lewat Wi-Fi yang sama:")
            return None
    log("[i] Membuat tunnel internet via cloudflared...")
    try:
        proc = subprocess.Popen(
            [exe, "tunnel", "--url", "http://127.0.0.1:%d" % port,
             "--no-autoupdate", "--protocol", "http2"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace")
    except Exception as e:
        log("[X] Gagal menjalankan cloudflared: %s" % e)
        return None
    TUNNEL_PROC = proc
    found = {}
    siap = threading.Event()

    def _reader():
        try:
            for line in proc.stdout:
                if "url" not in found:
                    m = TUNNEL_URL_RE.search(line)
                    if m:
                        found["url"] = m.group(0)
                        continue
                low = line.lower()
                if "url" in found and "registered tunnel connection" in low:
                    siap.set()
                if "err" in low or "failed" in low or "unable" in low:
                    found.setdefault("err", line.strip()[:180])
        except Exception:
            pass
        siap.set()

    threading.Thread(target=_reader, daemon=True).start()
    siap.wait(25)
    url = found.get("url")
    if not url:
        log("[X] Tunnel gagal dibuat dalam 25 detik.")
        if found.get("err"):
            log("    " + found["err"])
        log("    Cek koneksi internet PC, lalu jalankan ulang program ini.")
        log("    Atau pakai mode lokal (Wi-Fi sama): python cek_pc.py")
        try:
            proc.kill()
        except Exception:
            pass
        return None
    return (proc, url)


def jaga_tunnel(port, proc):
    """Buat ulang tunnel bila cloudflared mati / gagal; alamat baru ikut dicatat."""
    global TUNNEL_URL
    jeda = 10
    while True:
        # shortcut: hanya mendeteksi proses cloudflared yang berhenti; kalau alamat
        # mati tapi prosesnya tetap hidup, pakai STOP lalu MULAI lagi.
        if proc:
            proc.wait()
            TUNNEL_URL = None
            log("[!] Tunnel terputus, membuat ulang...")
            jeda = 10
        time.sleep(jeda)
        tun = start_tunnel(port)
        if tun:
            proc, TUNNEL_URL = tun
            show_url(TUNNEL_URL, "ALAMAT INTERNET BARU")
        else:
            proc = None
            jeda = min(jeda * 2, 600)


def show_url(url, judul):
    log("")
    log("=" * 60)
    log("  " + judul)
    log("  " + url)
    log("=" * 60)
    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(url)
        qr.make(fit=True)
        qr.print_ascii(invert=True)
        log("  Kode QR juga tersimpan: " + QR_FILE)
        log("  Scan kode QR di atas dengan kamera iPhone untuk membuka.")
    except ImportError:
        log("  (opsional: python -m pip install qrcode  -> tampil kode QR)")
    except Exception:
        pass
    log("=" * 60)
# ==================================================================
#  HALAMAN WEB
# ==================================================================

PAGE_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0a0e14">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>Cek Kondisi PC</title>
<style>
:root{
  --bg:#0a0e14; --card:#121923; --card2:#0e141d; --line:#1e2a38;
  --txt:#e9eef5; --dim:#8b98a9;
  --green:#26e07f; --green2:rgba(38,224,127,.15);
  --blue:#43b5ff; --amber:#ffb454; --red:#ff5d5d;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--bg);color:var(--txt);
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,system-ui,sans-serif;
  -webkit-font-smoothing:antialiased}
body{padding:max(14px,env(safe-area-inset-top)) 14px max(24px,env(safe-area-inset-bottom));
  max-width:520px;margin:0 auto}
header{display:flex;justify-content:space-between;align-items:center;margin:4px 2px 14px}
h1{font-size:20px;font-weight:800;letter-spacing:.2px}
.dim{color:var(--dim);font-size:11.5px;margin-top:3px;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis;max-width:66vw}
.live{display:flex;align-items:center;gap:6px;font-size:11px;color:var(--green);
  background:var(--green2);padding:5px 10px;border-radius:999px;font-weight:800}
.dot{width:7px;height:7px;border-radius:50%;background:var(--green);animation:pulse 1.6s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.2}}
.offline{position:sticky;top:0;z-index:9;background:rgba(255,93,93,.14);color:#ffb3b3;
  border:1px solid rgba(255,93,93,.4);padding:9px 12px;border-radius:12px;
  font-size:12.5px;margin-bottom:12px}
.hidden{display:none}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;
  padding:14px 14px 12px;margin-bottom:12px}
.sec{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}
.sec h2{font-size:11.5px;text-transform:uppercase;letter-spacing:1.3px;color:var(--dim);font-weight:800}
.sec .note{font-size:10.5px;color:var(--dim);max-width:56vw;overflow:hidden;
  white-space:nowrap;text-overflow:ellipsis}
.row{display:flex;align-items:center;gap:12px}
.big{font-size:44px;font-weight:800;line-height:1;font-variant-numeric:tabular-nums;min-width:86px}
.big small{font-size:18px;font-weight:700;color:var(--dim)}
.bar{flex:1;height:9px;border-radius:99px;background:#0b1119;border:1px solid var(--line);overflow:hidden}
.bar i{display:block;height:100%;border-radius:99px;
  background:linear-gradient(90deg,#19c46a,var(--green));transition:width .6s}
.bar.b i{background:linear-gradient(90deg,#2a94d8,var(--blue))}
.card.warn .big{color:var(--amber)}
.card.crit .big{color:var(--red)}
.card.warn .bar i{background:linear-gradient(90deg,#d09142,var(--amber))}
.card.crit .bar i{background:linear-gradient(90deg,#d64d4d,var(--red))}
.bar i.warn{background:var(--amber)!important}
.bar i.crit{background:var(--red)!important}
.sub{font-size:12px;color:var(--dim);margin-top:8px}
.cores{display:grid;grid-template-columns:repeat(auto-fit,minmax(34px,1fr));gap:6px;margin-top:12px}
.core{background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:5px 4px 6px;text-align:center}
.core b{display:block;font-size:9.5px;color:var(--dim);font-weight:700;margin-bottom:4px}
.core .cb{height:4px;border-radius:99px;background:#0b1119;overflow:hidden}
.core .cb i{display:block;height:100%;background:var(--green)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:var(--card2);border:1px solid var(--line);border-radius:12px;padding:9px 13px;min-width:88px}
.chip b{display:block;font-size:20px;font-weight:800;font-variant-numeric:tabular-nums}
.chip span{font-size:10px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px}
.chip.ok b{color:var(--green)}
.chip.warn{border-color:rgba(255,180,84,.55)}
.chip.warn b{color:var(--amber)}
.chip.crit{border-color:rgba(255,93,93,.55)}
.chip.crit b{color:var(--red)}
.hint{font-size:11.5px;color:var(--dim);line-height:1.55}
.kv{display:flex;justify-content:space-between;gap:10px;font-size:13px;padding:7px 0;
  border-bottom:1px dashed rgba(30,42,56,.75)}
.kv:last-child{border-bottom:none}
.kv span{color:var(--dim)}
.kv b{font-weight:700;font-variant-numeric:tabular-nums;word-break:break-all;text-align:right}
.spd{display:flex;gap:8px;margin-top:10px}
.spd div{flex:1;background:var(--card2);border:1px solid var(--line);border-radius:12px;padding:9px 13px}
.spd b{display:block;font-size:16px;font-weight:800;font-variant-numeric:tabular-nums}
.spd span{font-size:10px;color:var(--dim);letter-spacing:.5px;text-transform:uppercase}
#chart{width:100%;height:190px;display:block}
.rng{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden}
.rng button{background:none;border:none;color:var(--dim);font-size:10.5px;
  font-weight:700;padding:4px 11px;cursor:pointer;font-family:inherit}
.rng button.on{background:var(--green2);color:var(--green)}
.legend{display:flex;gap:16px;font-size:11.5px;color:var(--dim);margin-top:8px}
.legend b{color:var(--txt);font-variant-numeric:tabular-nums}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px}
.drow{margin-bottom:10px}
.drow:last-child{margin-bottom:0}
.dtop{display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:5px}
.dtop b{font-weight:700}
.dtop span{color:var(--dim);font-variant-numeric:tabular-nums}
.dtop span.warn{color:var(--amber)}
.dtop span.crit{color:var(--red)}
.plist{display:flex;flex-direction:column;gap:6px}
.prow{display:flex;align-items:center;gap:10px;background:var(--card2);
  border:1px solid var(--line);border-radius:10px;padding:8px 11px}
.prow .nm{flex:1;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.prow b{font-size:12.5px;font-variant-numeric:tabular-nums;color:var(--green);
  min-width:54px;text-align:right;font-weight:700}
.prow span{font-size:11px;color:var(--dim);min-width:66px;text-align:right;font-variant-numeric:tabular-nums}
.sehat-top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px}
.badge{padding:6px 14px;border-radius:999px;font-weight:800;font-size:14px;
  letter-spacing:.6px;background:var(--green2);color:var(--green)}
.card.warn .badge{background:rgba(255,180,84,.16);color:var(--amber)}
.card.crit .badge{background:rgba(255,93,93,.16);color:var(--red)}
.hrow{display:flex;align-items:center;gap:9px;padding:7px 0;
  border-bottom:1px dashed rgba(30,42,56,.75);font-size:12.5px}
.hrow:last-child{border-bottom:none}
.hdot{width:9px;height:9px;border-radius:50%;flex:none;background:var(--green)}
.hdot.warn{background:var(--amber)}
.hdot.crit{background:var(--red)}
.hdot.na{background:#5a6675}
.hnm{font-weight:700;min-width:86px}
.hcat{flex:1;color:var(--dim);font-size:11px;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
.hval{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.hval.warn{color:var(--amber)}
.hval.crit{color:var(--red)}
.hval.na{color:var(--dim);font-weight:400}
.foot{text-align:center;color:var(--dim);font-size:10.5px;margin:6px 0 4px}
</style>
</head>
<body>
<header>
  <div>
    <h1>Cek Kondisi PC</h1>
    <div id="sub" class="dim">memuat data...</div>
  </div>
  <div class="live" id="live"><span class="dot"></span><span id="livetxt">LIVE</span></div>
</header>

<div id="offline" class="offline hidden">Koneksi ke PC terputus. Mencoba lagi...</div>

<section class="card" id="card-sehat">
  <div class="sec"><h2>Kesehatan Komponen</h2><span class="note" id="sehat-sub">memeriksa...</span></div>
  <div class="sehat-top">
    <span class="badge" id="sehat-badge">...</span>
    <span class="hint" id="sehat-ringkas">memeriksa seluruh komponen PC</span>
  </div>
  <div id="sehat-list"></div>
</section>

<section class="card" id="card-cpu">
  <div class="sec"><h2>CPU</h2><span class="note" id="cpu-sub"></span></div>
  <div class="row">
    <div class="big"><span id="cpu-num">-</span><small>%</small></div>
    <div class="bar"><i id="cpu-bar" style="width:0%"></i></div>
  </div>
  <div class="cores" id="cores"></div>
</section>

<section class="card" id="card-ram">
  <div class="sec"><h2>RAM</h2><span class="note">memori</span></div>
  <div class="row">
    <div class="big"><span id="ram-num">-</span><small>%</small></div>
    <div class="bar b"><i id="ram-bar" style="width:0%"></i></div>
  </div>
  <div class="sub" id="ram-sub">-</div>
</section>

<section class="card">
  <div class="sec"><h2>Grafik CPU &amp; RAM</h2>
    <span class="rng">
      <button id="rg24" type="button" onclick="setRange('24')">24 jam</button><button id="rg60" type="button" onclick="setRange('60')">60 mnt</button>
    </span>
  </div>
  <canvas id="chart"></canvas>
  <div class="legend">
    <span><i style="background:var(--green)"></i>CPU <b id="lc">-</b></span>
    <span><i style="background:var(--blue)"></i>RAM <b id="lr">-</b></span>
  </div>
</section>

<section class="card">
  <div class="sec"><h2>Suhu</h2><span class="note">hijau &lt;70&deg;C - oranye 70-85&deg;C - merah &gt;85&deg;C</span></div>
  <div class="chips" id="temps"></div>
</section>

<section class="card">
  <div class="sec"><h2>Penyimpanan</h2></div>
  <div id="disks"></div>
</section>

<section class="card">
  <div class="sec"><h2>Jaringan</h2></div>
  <div class="kv"><span>Nama PC</span><b id="host">-</b></div>
  <div class="kv"><span>IP Lokal</span><b id="ip">-</b></div>
  <div class="kv"><span>Lama Menyala</span><b id="uptime">-</b></div>
  <div class="kv"><span>Telegram</span><b id="tg">-</b></div>
  <div class="spd">
    <div><b id="down">-</b><span>Unduh</span></div>
    <div><b id="up">-</b><span>Unggah</span></div>
  </div>
</section>

<section class="card">
  <div class="sec"><h2>Aplikasi Terberat</h2><span class="note" id="pl-sub">sedang berjalan</span></div>
  <div class="sub" style="margin-bottom:6px">Terberat CPU</div>
  <div class="plist" id="plist"></div>
  <div class="sub" style="margin:10px 0 6px" id="plram-judul">Terbanyak RAM</div>
  <div class="plist" id="plram"></div>
  <div class="sub" style="margin:10px 0 6px" id="plgpu-judul">Terberat GPU</div>
  <div class="plist" id="plgpu"></div>
</section>

<section class="card">
  <div class="sec"><h2>Agen Analisis</h2><span class="note" id="ag-sub">mengumpulkan data...</span></div>
  <div class="sub" id="ag-cpu-judul" style="margin-bottom:6px">Terberat CPU 24 jam - kenapa?</div>
  <div class="plist" id="agcpu"></div>
  <div class="sub" id="ag-ram-judul" style="margin:10px 0 6px">Terbanyak RAM 24 jam - kenapa?</div>
  <div class="plist" id="agram"></div>
</section>

<section class="card" id="card-agen1">
  <div class="sec"><h2>Agen Perbaikan</h2><span class="note">PC kritis ditangani sendiri</span></div>
  <div class="sehat-top">
    <span class="badge" id="pb-badge">...</span>
    <span class="hint" id="pb-ringkas">memeriksa keadaan PC tiap 1 menit</span>
  </div>
  <div class="kv"><span>Tindakan terakhir</span><b id="pb-terakhir">-</b></div>
  <div class="kv"><span>Total tindakan</span><b id="pb-jumlah">-</b></div>
  <div class="kv"><span>Program ditutup</span><b id="pb-ditutup">-</b></div>
  <div class="kv"><span>Menutup program</span><b id="pb-mode">-</b></div>
</section>

<p class="foot" id="versi">Diperbarui otomatis tiap 2 detik - v%%VERSI%%</p>

<script>
var VERSI_HALAMAN='%%VERSI%%';   // v1.12.2: versi program saat halaman ini dibuat
var $=function(id){return document.getElementById(id)};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){
  return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function fmtSize(b){b=b||0;
  return b>=1073741824?(b/1073741824).toFixed(1)+' GB':(b/1048576).toFixed(0)+' MB';}
function fmtSpeed(v){v=v||0;
  return v>=1048576?(v/1048576).toFixed(1)+' MB/s':(v/1024).toFixed(0)+' KB/s';}
function fmtUp(s){s=Math.max(0,Math.floor(s||0));
  var d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);
  return d>0?d+' hari '+h+' jam':(h>0?h+' jam '+m+' mnt':m+' mnt');}
function cls(p){return p>=85?'crit':(p>=60?'warn':'');}
// v1.14: jam pembaruan kartu "Aplikasi Terberat" - terlihat hidup
function jamSkrg(){var d=new Date();function z(n){return (n<10?'0':'')+n;}
  return z(d.getHours())+':'+z(d.getMinutes())+':'+z(d.getSeconds());}
// v1.14.3: jam dari tanggal tertentu (mis. waktu pembacaan GPU)
function jamDari(d){function z(n){return (n<10?'0':'')+n;}
  return z(d.getHours())+':'+z(d.getMinutes())+':'+z(d.getSeconds());}

function render(s){
  $('sub').textContent=s.hostname+' - '+s.os;
  var c=s.cpu.percent;
  $('cpu-num').textContent=Math.round(c);
  $('cpu-bar').style.width=Math.min(100,c)+'%';
  $('card-cpu').className='card '+cls(c);
  var f=s.cpu.freq_mhz?(' - '+(s.cpu.freq_mhz/1000).toFixed(2)+' GHz'):'';
  $('cpu-sub').textContent=((s.cpu_name||'CPU')+f).slice(0,48);
  var hs='',i,v;
  for(i=0;i<s.cpu.per_core.length;i++){v=s.cpu.per_core[i];
    hs+='<div class="core"><b>'+(i+1)+'</b><div class="cb"><i style="width:'
      +Math.min(100,v)+'%;'+(v>=85?'background:var(--red)':(v>=60?'background:var(--amber)':''))
      +'"></i></div></div>';}
  $('cores').innerHTML=hs;
  var r=s.ram;
  $('ram-num').textContent=Math.round(r.percent);
  $('ram-bar').style.width=r.percent+'%';
  $('card-ram').className='card '+cls(r.percent);
  $('ram-sub').textContent=fmtSize(r.used)+' / '+fmtSize(r.total)+' dipakai - swap '
    +Math.round(r.swap_percent||0)+'%';
  if(s.temps&&s.temps.length){
    hs='';for(i=0;i<s.temps.length;i++){var t=s.temps[i];
      var lv=t.value>=85?'crit':(t.value>=70?'warn':'ok');   // v1.12.1: warna suhu
      hs+='<div class="chip '+lv+'"><b>'+t.value.toFixed(0)+'&deg;C</b><span>'+esc(t.label)+'</span></div>';}
    $('temps').innerHTML=hs;
  }else{
    $('temps').innerHTML='<p class="hint">'+esc(s.temps_note||'Suhu tidak tersedia.')+'</p>';
  }
  hs='';for(i=0;i<s.disks.length;i++){var d=s.disks[i],cl2=cls(d.percent);
    hs+='<div class="drow"><div class="dtop"><b>'+esc(d.device)+'</b><span class="'+cl2+'">'
      +fmtSize(d.used)+' / '+fmtSize(d.total)+' ('+Math.round(d.percent)+'%)</span></div>'
      +'<div class="bar"><i class="'+cl2+'" style="width:'+d.percent+'%"></i></div></div>';}
  $('disks').innerHTML=hs||'<p class="hint">Tidak ada disk terbaca.</p>';
  $('host').textContent=s.hostname;
  $('ip').textContent=s.net.ip;
  $('uptime').textContent=fmtUp(s.uptime);
  $('tg').textContent=s.telegram||'-';
  $('down').textContent=fmtSpeed(s.net.down);
  $('up').textContent=fmtSpeed(s.net.up);
  hs='';for(i=0;i<s.processes.length;i++){var p=s.processes[i];
    hs+='<div class="prow"><div class="nm">'+esc(p.name)+(p.n>1?' ('+p.n+')':'')
      +'</div><b>'+(p.cpu||0)+'%</b><span>'+fmtSize(p.mem)+'</span></div>';}
  $('plist').innerHTML=hs||'<p class="hint">Belum ada data.</p>';
  // v1.14.3: dua daftar live baru - Terbanyak RAM & Terberat GPU
  var rl=s.proses_ram||[],j;
  hs='';for(j=0;j<rl.length;j++){p=rl[j];
    hs+='<div class="prow"><div class="nm">'+esc(p.name)+(p.n>1?' ('+p.n+')':'')
      +'</div><b>'+fmtSize(p.mem)+'</b><span>'+(p.cpu||0)+'% CPU</span></div>';}
  $('plram').innerHTML=hs||'<p class="hint">Belum ada data.</p>';
  var gl=s.proses_gpu||[];
  hs='';for(j=0;j<gl.length;j++){p=gl[j];
    hs+='<div class="prow"><div class="nm">'+esc(p.name)+(p.n>1?' ('+p.n+')':'')
      +'</div><b>'+(p.gpu||0)+'%</b><span>GPU</span></div>';}
  $('plgpu').innerHTML=hs
    ||'<p class="hint">'+esc(s.gpu_catatan||'GPU sedang tidak dipakai aplikasi apa pun')+'</p>';
  var gj=$('plgpu-judul');
  if(gj)gj.textContent='Terberat GPU'+(s.gpu_ts
    ?' (dibaca '+jamDari(new Date(s.gpu_ts*1000))+')':'');
  var ps=$('pl-sub');if(ps)ps.textContent='langsung '+jamSkrg();
  document.title='CPU '+Math.round(c)+'% - RAM '+Math.round(r.percent)+'%';
  $('lc').textContent=Math.round(c)+'%';
  $('lr').textContent=Math.round(r.percent)+'%';
  var fv=$('versi');    // v1.12.1: versi program di kaki halaman
  if(fv&&s.versi)fv.textContent='Diperbarui otomatis tiap 2 detik - v'+s.versi;
}

var H={t:[],cpu:[],ram:[],t24:[],cpu24:[],ram24:[]};
// v1.7: pilihan rentang grafik - '24' (24 jam, titik per menit) atau
// '60' (60 menit, titik 5 detik). Pilihan terakhir diingat di HP.
var MODE='24';
try{if(localStorage.getItem('cekpc_rg')==='60')MODE='60'}catch(e){}
function setRange(m){MODE=m;try{localStorage.setItem('cekpc_rg',m)}catch(e){}
  var a=$('rg24'),b=$('rg60');
  if(a)a.className=MODE==='24'?'on':'';
  if(b)b.className=MODE==='60'?'on':'';
  draw();}
(function(){var a=$('rg24'),b=$('rg60');
  if(a)a.className=MODE==='24'?'on':'';
  if(b)b.className=MODE==='60'?'on':'';})();
function j(u){return fetch(u,{cache:'no-store'}).then(function(r){
  if(!r.ok)throw 0;return r.json();});}
// v1.12.2: bila program di PC sudah versi baru sedangkan halaman ini
// masih tua (mis. tab dashboard lama yang tidak pernah ditutup),
// halaman dimuat ulang SENDIRI - sekali per versi, tidak berulang.
var MUAT_KE='';
try{MUAT_KE=sessionStorage.getItem('cekpc_muatulang')||''}catch(e){}
function tick(){j('/api/stats').then(function(d){
  render(d);$('offline').classList.add('hidden');
  if(d.versi&&d.versi!==VERSI_HALAMAN&&MUAT_KE!==d.versi){
    MUAT_KE=d.versi;
    try{sessionStorage.setItem('cekpc_muatulang',d.versi)}catch(e){}
    $('livetxt').textContent='MUAT ULANG';
    $('sub').textContent='Memuat ulang halaman - program diperbarui ke v'+d.versi+'...';
    setTimeout(function(){location.reload()},1500);
  }
}).catch(function(){$('offline').classList.remove('hidden');});}
function tickH(){j('/api/history').then(function(d){H=d;draw();}).catch(function(){});}

function draw(){
  var c=$('chart');
  try{
    var dpr=window.devicePixelRatio||1;
    var W=c.clientWidth,Hh=c.clientHeight||190;
    if(!W)return;
    c.width=Math.round(W*dpr);c.height=Math.round(Hh*dpr);
    var x=c.getContext('2d');
    x.setTransform(dpr,0,0,dpr,0,0);
    x.clearRect(0,0,W,Hh);
    var pl=34,pr=6,pt=8,pb=18,iw=W-pl-pr,ih=Hh-pt-pb;
    // v1.5: patokan waktu memakai jam PC (dikirim server lewat /api/history),
    // bukan jam HP, supaya grafik tetap benar walau jam kedua alat berbeda.
    // v1.7: dua rentang - 24 jam (MODE '24') atau 60 menit (MODE '60').
    var m24=MODE==='24';
    var now=H.now||Math.floor(Date.now()/1000);
    var t0=now-(m24?86400:3600)+60,t1=now+60;
    function X(t){return pl+(t-t0)/(t1-t0)*iw}
    function Y(v){return pt+ih-v/100*ih}
    x.font='10px -apple-system,system-ui,sans-serif';
    var v,i;
    for(i=0;i<5;i++){v=[0,25,50,75,100][i];
      x.strokeStyle='rgba(139,152,169,.16)';
      x.beginPath();x.moveTo(pl,Y(v)+.5);x.lineTo(W-pr,Y(v)+.5);x.stroke();
      x.fillStyle='#8b98a9';x.textAlign='right';x.fillText(''+v,pl-7,Y(v)+3);}
    x.textAlign='center';
    if(m24){
      for(i=0;i<7;i++){var jm=[24,20,16,12,8,4,0][i],tj=now-jm*3600,xj=X(tj);
        x.strokeStyle='rgba(139,152,169,.07)';
        x.beginPath();x.moveTo(xj+.5,pt);x.lineTo(xj+.5,pt+ih);x.stroke();
        x.fillStyle='#8b98a9';x.fillText(jm===0?'0j':'-'+jm+'j',xj,Hh-5);}
    }else{
      for(i=0;i<5;i++){var m=[60,45,30,15,0][i],t=now-m*60,xx=X(t);
        x.strokeStyle='rgba(139,152,169,.07)';
        x.beginPath();x.moveTo(xx+.5,pt);x.lineTo(xx+.5,pt+ih);x.stroke();
        x.fillStyle='#8b98a9';x.fillText(m===0?'0m':'-'+m+'m',xx,Hh-5);}
    }
    var t=m24?(H.t24||[]):(H.t||[]),cpu=m24?(H.cpu24||[]):(H.cpu||[]),
        ram=m24?(H.ram24||[]):(H.ram||[]);
    var n=Math.min(t.length,cpu.length,ram.length);
    if(n<t.length){t=t.slice(0,n);cpu=cpu.slice(0,n);ram=ram.slice(0,n);}
    if(!n){
      x.fillStyle='#8b98a9';x.textAlign='center';
      x.fillText('Mengumpulkan data, mohon tunggu...',W/2,pt+ih/2);return;}
    function path(arr){x.beginPath();
      for(var k=0;k<arr.length;k++){var px=X(t[k]),py=Y(Math.max(0,Math.min(100,arr[k])));
        if(k)x.lineTo(px,py);else x.moveTo(px,py);}}
    function fill(arr,col){if(arr.length<2)return;path(arr);
      x.lineTo(X(t[t.length-1]),pt+ih);x.lineTo(X(t[0]),pt+ih);x.closePath();
      var g=x.createLinearGradient(0,pt,0,pt+ih);
      g.addColorStop(0,col+'44');g.addColorStop(1,col+'00');
      x.fillStyle=g;x.fill();}
    function line(arr,col){if(!arr.length)return;path(arr);
      x.strokeStyle=col;x.lineWidth=2;x.lineJoin='round';x.lineCap='round';
      x.stroke();x.lineWidth=1;}
    fill(ram,'#43b5ff');fill(cpu,'#26e07f');
    line(ram,'#43b5ff');line(cpu,'#26e07f');
    if(t.length===1){x.fillStyle='#26e07f';
      x.beginPath();x.arc(X(t[0]),Y(cpu[0]),2.5,0,7);x.fill();}
    if(m24&&t.length>1&&t[t.length-1]-t[0]<7200){
      x.fillStyle='#8b98a9';x.textAlign='left';
      x.fillText('mengumpulkan data 24 jam...',pl+4,pt+12);}
  }catch(e){
    // v1.5: jangan gagal diam-diam - tampilkan masalahnya di kotak grafik
    try{
      var x2=c.getContext('2d');
      x2.setTransform(1,0,0,1,0,0);
      x2.clearRect(0,0,c.width,c.height);
      x2.fillStyle='#ff8f8f';x2.font='12px system-ui,sans-serif';
      x2.textAlign='left';
      x2.fillText('Grafik error: '+(e&&e.message?e.message:e),8,20);
    }catch(_){}
  }
}
function fmtGB(b){b=b||0;
  return b>=1073741824?(b/1073741824).toFixed(1)+' GB':(b/1048576).toFixed(0)+' MB';}
// v1.14.3: kartu riwayat rata-rata 24 jam dihapus dari dashboard -
// yang mencatat & menganalisa beban 24 jam kini murni tugas Agen
// Analisis (kartu ini). Data /api/analisa tetap diambil untuk
// diagnosisnya.
function tickA(){j('/api/analisa').then(function(d){
  renderAgen(d);   // v1.14: kartu Agen Analisis akhirnya digambar
}).catch(function(){});}

// v1.12: kartu Kesehatan Komponen - status tiap komponen PC
var SEHAT_LBL={ok:'SEHAT',warn:'WASPADA',crit:'KRITIS',na:'-'};
function renderSehat(d){
  if(!d||!d.komponen||!d.komponen.length){
    $('sehat-sub').textContent=(d&&d.catatan)||'memeriksa...';
    return;}
  var map={ok:'',warn:'warn',crit:'crit'};
  $('sehat-badge').textContent=SEHAT_LBL[d.status]||'-';
  $('card-sehat').className='card '+(map[d.status]||'');
  $('sehat-ringkas').textContent=d.ringkas||'';
  try{$('sehat-sub').textContent='diperiksa '
    +new Date((d.ts||0)*1000).toLocaleTimeString('id-ID',
      {hour:'2-digit',minute:'2-digit'})+' - otomatis tiap 1 menit';}
  catch(e){$('sehat-sub').textContent='otomatis tiap 1 menit';}
  var h='',i,k;
  for(i=0;i<d.komponen.length;i++){k=d.komponen[i];
    h+='<div class="hrow"><span class="hdot '+(k.status||'na')+'"></span>'
      +'<span class="hnm">'+esc(k.nama)+'</span>'
      +'<span class="hcat">'+esc(k.catatan||'')+'</span>'
      +'<span class="hval '+(k.status||'na')+'">'+esc(k.teks||'-')+'</span></div>';}
  $('sehat-list').innerHTML=h;
}
function tickS(){j('/api/kesehatan').then(function(d){
  renderSehat(d);}).catch(function(){});}

// v1.13: AGEN ANALISIS - "kenapa program terberat jadi seberat itu"
function renderAgen(d){
  var k=d&&d.kenapa;
  var nc=(d&&d.ncpu)||1;   // v1.14: tampilkan persen dari total PC
  if(!k){
    $('agcpu').innerHTML='<p class="hint">fitur ini perlu program v1.13+ '
      +'(jalankan python cek_pc.py --update)</p>';
    $('agram').innerHTML='';
    return;}
  if(!k.cpu&&!k.ram){
    $('agcpu').innerHTML='<p class="hint">'+esc(k.catatan||'data belum cukup')+'</p>';
    $('agram').innerHTML='';
    $('ag-sub').textContent='mengumpulkan data 24 jam...';
    return;}
  function blok(x,fmt){
    var h='<div class="prow"><div class="nm"><b>'+esc(x.name)+'</b></div>'
      +'<b>'+fmt+'</b><span></span></div>';
    if(x.kenapa&&x.kenapa.length){
      h+='<div style="margin-top:6px">';
      for(var i=0;i<x.kenapa.length;i++)
        h+='<p class="hint" style="margin:3px 0">\u2022 '+esc(x.kenapa[i])+'</p>';
      h+='</div>';
    }
    return h;
  }
  if(k.cpu){
    $('ag-cpu-judul').textContent='Terberat CPU 24 jam - kenapa? (rata '
      +(k.cpu.avg/nc).toFixed(1)+'%, puncak '+(k.cpu.puncak/nc).toFixed(1)
      +'%, '+k.cpu.aktif+' jam aktif)';
    $('agcpu').innerHTML=blok(k.cpu,(k.cpu.avg/nc).toFixed(1)+'% CPU rata');
  }
  if(k.ram){
    $('ag-ram-judul').textContent='Terbanyak RAM 24 jam - kenapa? (rata '
      +fmtGB(k.ram.avg)+', puncak '+fmtGB(k.ram.puncak)+', '+k.ram.aktif+' jam aktif)';
    $('agram').innerHTML=blok(k.ram,fmtGB(k.ram.avg)+' RAM rata');
  }
  try{$('ag-sub').textContent='dianalisa '
    +new Date((k.dibuat||0)*1000).toLocaleTimeString('id-ID',
      {hour:'2-digit',minute:'2-digit'})+' - diperbarui tiap 5 menit';}
  catch(e){$('ag-sub').textContent='diperbarui tiap 5 menit';}
}

// v1.13: AGEN PERBAIKAN - kartu status tindakan perbaikan otomatis
function renderPerbaikan(d){
  if(!d){return;}
  if(d.catatan&&!d.terakhir){
    $('pb-badge').textContent='-';
    $('pb-ringkas').textContent=d.catatan;
    return;}
  $('pb-badge').textContent=d.aktif?'SIAGA':'NONAKTIF';
  $('card-agen1').className='card '+(d.aktif?'':'warn');
  $('pb-ringkas').textContent=d.aktif
    ?'PC kritis diperbaiki sendiri: pangkas memori - turunkan prioritas - tutup program penyebabnya'
    :'agen dimatikan lewat config_perbaikan.txt';
  if(d.terakhir){
    var jm='';
    try{jm=new Date(d.terakhir.ts*1000).toLocaleString('id-ID',
      {day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})+' - ';}catch(e){}
    $('pb-terakhir').textContent=jm+d.terakhir.tindakan;
    $('pb-terakhir').title=d.terakhir.detail||'';
  }else{
    $('pb-terakhir').textContent='belum ada (PC sehat)';
  }
  $('pb-jumlah').textContent=String(d.jumlah||0)+' tindakan';
  $('pb-ditutup').textContent=String(d.ditutup||0)+' program';
  $('pb-mode').textContent=d.tutup_program===false
    ?'OFF - hanya pangkas memori & prioritas (config_perbaikan.txt)'
    :'ON - boleh menutup program penyebab kritis';
}
function tickP(){j('/api/perbaikan').then(function(d){
  renderPerbaikan(d);}).catch(function(){});}

window.addEventListener('resize',draw);

setInterval(tick,2000);
setInterval(tickH,7000);
setInterval(tickA,60000);
setInterval(tickS,15000);
setInterval(tickP,30000);   // v1.13: Agen Perbaikan
tick();tickH();tickA();tickS();tickP();
</script>
</body>
</html>
"""

# v1.12.2: sematkan versi program ke halaman (mengganti penanda
# %%VERSI%% di atas) supaya halaman tahu usianya sendiri dan bisa
# memuat ulang sendiri bila program di PC sudah lebih baru.
PAGE_HTML = PAGE_HTML.replace("%%VERSI%%", __version__)

LOGIN_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0a0e14">
<title>Cek Kondisi PC - Masukkan PIN</title>
<style>
body{background:#0a0e14;color:#e9eef5;font-family:-apple-system,system-ui,sans-serif;
  display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}
.box{background:#121923;border:1px solid #1e2a38;border-radius:18px;padding:30px 26px;
  width:290px;text-align:center}
h1{font-size:18px;margin:0 0 6px}
p{color:#8b98a9;font-size:12.5px;margin:0 0 18px}
input{width:100%;box-sizing:border-box;padding:13px;border-radius:12px;
  border:1px solid #1e2a38;background:#0b1119;color:#e9eef5;font-size:20px;
  text-align:center;letter-spacing:8px;outline:none}
input:focus{border-color:#26e07f}
button{margin-top:12px;width:100%;padding:13px;border:none;border-radius:12px;
  background:linear-gradient(90deg,#19c46a,#26e07f);color:#052a17;font-weight:800;font-size:15px}
</style>
</head>
<body>
<div class="box">
<h1>Cek Kondisi PC</h1>
<p>Masukkan PIN untuk membuka dashboard</p>
<input id="p" type="password" inputmode="numeric" autocomplete="off" autofocus>
<button onclick="go()">Buka Dashboard</button>
</div>
<script>
function go(){var v=document.getElementById('p').value;
  if(v)window.location.href='/login?pin='+encodeURIComponent(v);}
document.getElementById('p').addEventListener('keydown',function(e){
  if(e.key==='Enter')go();});
</script>
</body>
</html>
"""


# ==================================================================
#  SERVER HTTP
# ==================================================================

def _pin_cookie_value():
    return hashlib.sha256(("cekpc-" + PIN).encode("utf-8")).hexdigest()[:32]


class Handler(BaseHTTPRequestHandler):
    server_version = "CekPC/" + __version__

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _ok(self):
        if not PIN:
            return True
        c = self.headers.get("Cookie", "") or ""
        return ("%s=%s" % (COOKIE_OK, _pin_cookie_value())) in c

    def do_GET(self):
        path, _, qs = self.path.partition("?")
        if path == "/login":
            pin = (parse_qs(qs).get("pin") or [""])[0]
            if PIN and pin == PIN:
                body = ('<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">'
                        '<meta http-equiv="refresh" content="0; url=/"><title>Berhasil</title>'
                        '</head><body style="background:#0a0e14;color:#e9eef5;'
                        'font-family:system-ui">PIN benar, membuka dashboard...</body></html>')
                self._send(200, body, extra=[
                    ("Set-Cookie", "%s=%s; Path=/; Max-Age=31536000; SameSite=Lax"
                     % (COOKIE_OK, _pin_cookie_value()))])
            else:
                body = ('<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">'
                        '<meta http-equiv="refresh" content="3; url=/"><title>PIN salah</title>'
                        '</head><body style="background:#0a0e14;color:#ff8f8f;'
                        'font-family:system-ui">PIN salah, kembali ke halaman PIN...</body></html>')
                self._send(403, body)
            return
        if path in ("/", "/index.html"):
            if not self._ok():
                self._send(200, LOGIN_HTML)
            else:
                self._send(200, PAGE_HTML)
            return
        if path == "/api/stats":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                self._send(200, json.dumps(MONITOR.snapshot()),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/analisa":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                d = analisa_ringkas(MONITOR.analisa, time.time())
                # v1.13: AGEN ANALISIS - diagnosis "kenapa berat" program
                # terberat CPU & RAM ikut dikirim (guarded: pasangan berkas
                # tidak seumur tidak pernah bikin error)
                k = getattr(MONITOR, "agen_analisis", None)
                if isinstance(k, dict):
                    d["kenapa"] = k
                # v1.14: jumlah inti CPU ikut dikirim supaya angka riwayat
                # bisa ditampilkan sebagai persen dari total PC
                d["ncpu"] = max(1, getattr(MONITOR, "_ncpu", 1) or 1)
                self._send(200, json.dumps(d),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/perbaikan":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                # v1.13: status AGEN PERBAIKAN (guarded seperti /api/kesehatan
                # supaya pasangan berkas tidak seumur tetap aman)
                pb = getattr(MONITOR, "perbaikan", None)
                if pb is None:
                    pb = {"aktif": False, "tutup_program": False,
                          "status": "na", "terakhir": None,
                          "jumlah": 0, "ditutup": 0, "riwayat": [],
                          "catatan": "pasangan berkas program belum seumur - "
                                     "jalankan python cek_pc.py --update"}
                self._send(200, json.dumps(pb),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/history":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                self._send(200, json.dumps(MONITOR.history()),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/api/kesehatan":
            if not self._ok():
                self._send(401, '{"error":"masukkan PIN"}', "application/json; charset=utf-8")
            elif MONITOR:
                # v1.12.2: getattr - bila berkas pasangannya tidak seumur
                # (cek_pc.py di folder ini lebih tua dari v1.12), MONITOR
                # belum punya data kesehatan; kirim struktur kosong yang
                # menjelaskan alasannya, bukan gagal diam-diam.
                kh = getattr(MONITOR, "kesehatan", None)
                if kh is None:
                    kh = {"ts": 0.0, "status": "na", "ringkas": "",
                          "komponen": [],
                          "catatan": "pasangan berkas program belum seumur - "
                                     "jalankan python cek_pc.py --update"}
                self._send(200, json.dumps(kh),
                           "application/json; charset=utf-8")
            else:
                self._send(503, '{"error":"belum siap"}', "application/json; charset=utf-8")
            return
        if path == "/health":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return
        self._send(404, "404 tidak ditemukan", "text/plain; charset=utf-8")

    def do_POST(self):
        path, _, _ = self.path.partition("?")
        self._send(404, "404 tidak ditemukan", "text/plain; charset=utf-8")

    def log_message(self, *args):
        pass


# ==================================================================
#  LATAR BELAKANG (tanpa jendela CMD)
# ==================================================================

def adalah_cekpc(p):
    """True bila proses p menjalankan cek_pc.py (folder mana pun).

    v1.6: dipakai mengenali sisa proses Cek PC lama yang memegang port.
    """
    try:
        cmd = [os.path.normcase(a) for a in p.cmdline()]
    except (psutil.Error, OSError):
        return False
    return any(a == "cek_pc.py" or a.endswith(os.sep + "cek_pc.py") for a in cmd)


def cari_instance(semua_folder=False):
    """Proses cek_pc.py yang berjalan di latar belakang.

    semua_folder=False : hanya yang menjalankan file cek_pc.py di folder
                         ini (untuk MULAI/pembaruan - salinan Cek PC di
                         folder lain tidak diganggu).
    semua_folder=True  : cek_pc.py dari folder mana pun (untuk STOP dan
                         membersihkan sisa proses lama - v1.6).
    """
    aku = {os.getpid()} | {p.pid for p in psutil.Process().parents()}
    skrip = os.path.normcase(os.path.abspath(__file__))
    hasil = []
    for p in psutil.process_iter():
        try:
            if p.pid in aku:
                continue
            if semua_folder:
                if adalah_cekpc(p):
                    hasil.append(p)
            elif any(os.path.normcase(a) == skrip for a in p.cmdline()):
                hasil.append(p)
        except (psutil.Error, OSError):
            continue
    return hasil


def pemegang_port(port):
    """Proses yang sedang MENDENGAR di port itu; None bila tak diketahui."""
    try:
        for k in psutil.net_connections(kind="inet"):
            if (k.status == psutil.CONN_LISTEN and k.laddr
                    and k.laddr.port == port and k.pid):
                try:
                    return psutil.Process(k.pid)
                except psutil.Error:
                    return None
    except Exception:
        pass
    return None


def hentikan_proses(p):
    """Matikan proses beserta anak-anaknya (cloudflared ikut mati)."""
    daftar = [p]
    try:
        daftar += p.children(recursive=True)
    except psutil.Error:
        pass
    for q in daftar:
        try:
            q.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(daftar, timeout=5)


def stop_background():
    daftar = cari_instance(semua_folder=True)   # v1.6: folder mana pun
    if not daftar:
        log("[i] Cek PC tidak sedang berjalan di latar belakang.")
        return
    anak = []
    for p in daftar:
        try:
            anak += p.children(recursive=True)      # termasuk cloudflared
        except psutil.Error:
            pass
    for p in anak + daftar:
        try:
            p.kill()
        except psutil.Error:
            pass
    log("[i] Cek PC sudah dihentikan.")


def _baca(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def start_background(args):
    """Jalankan server tanpa jendela, tunggu alamatnya siap, lalu tampilkan."""
    if cari_instance():
        log("[i] Cek PC sudah berjalan di latar belakang.")
    else:
        if args.internet and not find_cloudflared():
            download_cloudflared()      # di sini supaya progresnya terlihat
        try:
            os.remove(ADDR_FILE)
        except OSError:
            pass
        cmd = [sys.executable, os.path.abspath(__file__), "--port", str(args.port),
               "--no-browser", "--latar"]
        if args.internet:
            cmd.append("--internet")
        if args.pin:
            cmd += ["--pin", args.pin]
        if args.telegram_token:
            cmd += ["--telegram-token", args.telegram_token]
        if args.telegram_chat_id:
            cmd += ["--telegram-chat-id", args.telegram_chat_id]
        # CREATE_NO_WINDOW: powershell & cloudflared ikut tidak memunculkan jendela
        opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
                else {"start_new_session": True})
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            proc = subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                                    stdout=f, stderr=subprocess.STDOUT, **opsi)
        log("[i] Menyalakan di latar belakang, tunggu sebentar...")
        for _ in range(60):
            time.sleep(1)
            if proc.poll() is not None:
                log("[X] Program gagal berjalan. Catatan terakhir (cek_pc.log):")
                log(_baca(LOG_FILE)[-1500:])
                sys.exit(1)
            isi = _baca(ADDR_FILE)
            if isi and (not args.internet or TUNNEL_URL_RE.search(isi)):
                break

    isi = _baca(ADDR_FILE)
    m = TUNNEL_URL_RE.search(isi)
    if m:
        show_url(m.group(0), "BUKA DARI IPHONE  (bisa dari mana saja)")
    elif not args.internet:
        # v1.6: port bisa berbeda dari yang diminta (pindah otomatis);
        # ambil port sebenarnya dari alamat_ip.txt tulisan instance baru
        m2 = re.search(r"Satu Wi-Fi\s*:\s*http://[\d.]+:(\d+)", isi)
        show_url("http://%s:%s" % (local_ip(), m2.group(1) if m2 else args.port),
                 "BUKA DARI IPHONE  (Wi-Fi yang sama dengan PC)")
    else:
        log("[!] Alamat internet belum tersedia. Program terus mencoba di latar")
        log("    belakang; alamatnya akan muncul di alamat_ip.txt (rincian: cek_pc.log).")
    log(isi)
    token, chat = gabung_telegram(args)
    if token and chat:
        log("[i] Notifikasi Telegram aktif (chat %s)." % chat)
    else:
        log("[i] Notifikasi Telegram belum aktif. Isi config_telegram.txt -")
        log("    v1.8: tanpa restart, begitu disimpan langsung aktif sendiri")
        log("    (carinya di PANDUAN.txt).")
    # v1.4: browser di PC tidak lagi dibuka otomatis - dashboard
    # ditujukan dibuka dari HP/iPhone, bukan di PC sendiri.


# ==================================================================
#  MAIN
# ==================================================================

class Server(ThreadingHTTPServer):
    # Di Windows SO_REUSEADDR membiarkan dua program memakai port yang sama.
    allow_reuse_address = not IS_WINDOWS


class ServerPaksa(Server):
    """Server dengan SO_REUSEADDR - hanya untuk pemulihan port (v1.6).

    Dipakai ikat_port SATU-SAATUNYA setelah dipastikan tidak ada yang
    mendengarkan di port itu, supaya port yang cuma tertahan bekas
    koneksi lama (TIME_WAIT) tetap bisa dipakai kembali.
    """
    allow_reuse_address = True


def ikat_port(args):
    """v1.6: pasang server di port; bila sibuk, pulihkan otomatis.

    Dulu program langsung gagal menyala begitu portnya sibuk. Kini:
      1. bila pemegang portnya sisa Cek PC lama, ia dihentikan dulu;
      2. bila tidak ada yang mendengarkan di port itu (hanya bekas
         TIME_WAIT), port tetap dipakai lewat SO_REUSEADDR;
      3. bila benar-benar dipakai program lain, otomatis pindah ke
         port berikutnya yang bebas (maksimal +20).
    args.port diperbarui bila pindah, sehingga alamat yang ditulis ke
    alamat_ip.txt dan dikirim ke Telegram tetap benar.
    Kembalikan objek Server, atau None bila dua puluh port berturut-
    turut semuanya sibuk.
    """
    def coba(reuse=False):
        kelas = ServerPaksa if reuse else Server
        return kelas(("0.0.0.0", args.port), Handler)

    try:
        return coba()                               # kondisi normal
    except OSError:
        pass
    pemegang = pemegang_port(args.port)
    if pemegang and adalah_cekpc(pemegang):
        log("[i] Sisa Cek PC lama masih memegang port %d (PID %d)."
            % (args.port, pemegang.pid))
        log("    Dihentikan dulu supaya yang baru bisa menyala...")
        hentikan_proses(pemegang)
        for _ in range(10):                         # tunggu maks. 10 detik
            time.sleep(1)
            try:
                return coba()
            except OSError:
                if pemegang_port(args.port) is None:
                    try:
                        return coba(reuse=True)     # tinggal bekas TIME_WAIT
                    except OSError:
                        pass
        pemegang = pemegang_port(args.port)
    if pemegang is None:
        # tak ada yang mendengar: hampir pasti bekas TIME_WAIT - aman dipaksa
        try:
            return coba(reuse=True)
        except OSError:
            pass
    else:
        try:
            log("[!] Port %d dipakai program lain: %s (PID %d)."
                % (args.port, pemegang.name(), pemegang.pid))
        except psutil.Error:
            log("[!] Port %d dipakai program lain." % args.port)
    port_minta = args.port
    for args.port in range(port_minta + 1, port_minta + 21):
        try:
            httpd = coba()
        except OSError:
            continue
        log("[i] Otomatis pindah ke port %d - tidak perlu diutak-atik lagi." % args.port)
        return httpd
    args.port = port_minta
    log("[X] Port %d sampai %d semuanya sibuk." % (port_minta, port_minta + 20))
    log("    Hentikan program lain yang memakai port itu, atau nyalakan")
    log("    dengan port pilihan sendiri, contoh:  python cek_pc.py --port 9000")
    return None


def main():
    global MONITOR, PIN, PORT, TUNNEL_URL, LATAR
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(
        prog="cek_pc.py",
        description="Pantau kondisi & kesehatan PC (CPU, RAM, disk, suhu, GPU, jaringan, proses) dari browser iPhone/HP.",
        epilog="contoh: python cek_pc.py --internet --port 8000 --pin 123456")
    ap.add_argument("--port", type=int, default=8000, help="port server (default: 8000)")
    ap.add_argument("--internet", action="store_true",
                    help="akses dari mana saja lewat tunnel Cloudflare (butuh cloudflared)")
    ap.add_argument("--pin", metavar="KODE", help="lindungi dashboard dengan PIN (opsional)")
    ap.add_argument("--no-browser", action="store_true",
                    help="tidak berpengaruh lagi: sejak v1.4 browser tidak "
                         "dibuka otomatis (dipertahankan agar perintah lama tetap sah)")
    ap.add_argument("--background", action="store_true",
                    help="jalankan tanpa jendela; jendela ini boleh ditutup")
    ap.add_argument("--stop", action="store_true",
                    help="hentikan yang berjalan di latar belakang")
    ap.add_argument("--setup-suhu", action="store_true",
                    help="pasang & jalankan LibreHardwareMonitor untuk sensor suhu")
    ap.add_argument("--update", action="store_true",
                    help="periksa & pasang versi terbaru dari GitHub sekarang")
    ap.add_argument("--cek-github", action="store_true",
                    help="periksa hubungan ke repo pembaruan & token, lalu keluar")
    ap.add_argument("--telegram-token", metavar="TOKEN",
                    help="token bot Telegram (menimpa config_telegram.txt)")
    ap.add_argument("--telegram-chat-id", metavar="ID",
                    help="ID chat Telegram tujuan (menimpa config_telegram.txt)")
    ap.add_argument("--telegram-test", action="store_true",
                    help="kirim pesan percobaan ke Telegram lalu keluar")
    ap.add_argument("--telegram-dengar", metavar="TOKEN",
                    help="tunggu pesan masuk ke bot untuk mengetahui chat_id Anda")
    ap.add_argument("--latar", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--menunggu-restart", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    GH["token"] = baca_config_github().get("token", "")     # v1.5
    if args.stop:
        return stop_background()
    if args.setup_suhu:
        return 0 if setup_suhu() else 1
    if args.telegram_dengar:
        return telegram_dengar(args.telegram_dengar.strip())
    token, chat = gabung_telegram(args)
    TG["token"], TG["chat"] = token, chat
    TG["on"] = bool(token and chat)
    TG["dari_cli"] = bool(getattr(args, "telegram_token", None)
                          or getattr(args, "telegram_chat_id", None))
    # v1.8: ingat isi config_telegram.txt yang barusan dibaca; bila nanti
    # file itu diubah (mis. token baru diisi), muat_ulang_telegram()
    # langsung menerapkannya tanpa perlu restart.
    global TG_MTIME
    try:
        TG_MTIME = os.stat(TELEGRAM_FILE).st_mtime
    except OSError:
        TG_MTIME = None
    if args.telegram_test:
        return telegram_test()
    if args.cek_github:
        return cek_github()
    if args.update:
        return jalankan_update_manual()
    if args.background:
        return start_background(args)
    if args.pin:
        PIN = args.pin.strip()
    LATAR = bool(args.latar)

    # v1.6: port sibuk tidak lagi membuat program gagal menyala -
    # sisa Cek PC lama dihentikan, dan bila perlu pindah port otomatis.
    port_minta = args.port
    if args.menunggu_restart:
        httpd = None
        for _ in range(45):        # instance lama sedang mati; tunggu portnya lepas
            try:
                httpd = Server(("0.0.0.0", args.port), Handler)
                break
            except OSError:
                time.sleep(1)
        if httpd is None:
            log("[!] Port %d belum lepas juga - memulihkan..." % args.port)
            httpd = ikat_port(args)
    else:
        httpd = ikat_port(args)
    if httpd is None:
        sys.exit(1)                # penjelasannya sudah ditulis ikat_port
    PORT = args.port               # bisa berbeda dari port_minta (pindah otomatis)
    if args.port != port_minta:
        log("[i] Dashboard memakai port %d. Alamat terbaru selalu ada di" % args.port)
        log("    alamat_ip.txt dan dikirim ke Telegram.")

    simpan_args(args.port)
    MONITOR = Monitor()
    MONITOR.start()
    for _ in range(80):
        if MONITOR.state:
            break
        time.sleep(0.1)
    st = MONITOR.state or {}

    ip = local_ip()
    log("")
    log("=" * 60)
    log("  CEK KONDISI PC  - dashboard sudah berjalan   (v%s)" % __version__)
    log("=" * 60)
    log("  Nama PC    : %s" % st.get("hostname", "-"))
    log("  Sistem     : %s" % st.get("os", "-"))
    log("  CPU        : %s" % (st.get("cpu_name") or "-"))
    log("  IP Lokal   : %s" % ip)
    log("  Di PC ini  : http://localhost:%d" % args.port)
    log("  Satu Wi-Fi : http://%s:%d" % (ip, args.port))
    if PIN:
        log("  PIN aktif  : %s" % PIN)
    if TG["on"]:
        log("  Telegram   : aktif (chat %s)" % TG["chat"])
    log("  Pembaruan  : github.com/%s/%s (utama) + %s (cadangan)"
        % (REPO_OWNER, REPO_NAME, REPO_CADANGAN))
    if not GH["token"]:
        log("               repo utama privat: token belum diisi di")
        log("               config_github.txt (caranya: PANDUAN.txt)")
    log("  Live       : CPU, RAM, dan GPU per aplikasi (v1.14.3)")
    log("  Analisa    : beban 24 jam dicatat & dianalisa Agen Analisis")
    log("  Kesehatan  : seluruh komponen diperiksa tiap 1 menit (v1.12)")
    log("  Agen Perbaikan  : PC kritis diperbaiki sendiri (v1.13)")
    log("  Agen Analisis   : sebab program terberat dianalisa (v1.13)")
    log("=" * 60)

    # v1.8: pesan "program aktif" + alamat kini dikirim oleh telegram_loop
    # (thread khusus): PC yang internetnya lambat tidak pernah membuat
    # dashboard menunggu, dan pesan yang gagal terus dicoba ulang tiap
    # 30 detik sampai benar-benar terkirim. Bila token/chat_id diisi
    # SETELAH program menyala pun langsung aktif tanpa restart.
    if TG["on"]:
        TG["siap"] = True

    if args.internet:
        segarkan_cloudflared()               # v1.4: ganti binary tua dulu
        tun = start_tunnel(args.port)
        if tun:
            TUNNEL_URL = tun[1]
            show_url(TUNNEL_URL, "BUKA DARI IPHONE  (bisa dari mana saja)")
        if find_cloudflared():
            threading.Thread(target=jaga_tunnel, daemon=True,
                             args=(args.port, tun[0] if tun else None)).start()
    else:
        show_url("http://%s:%d" % (ip, args.port),
                 "BUKA DARI IPHONE  (Wi-Fi yang sama dengan PC)")

    # v1.2: periksa pembaruan dari GitHub secara berkala
    threading.Thread(target=update_loop, daemon=True).start()

    # v1.8: pengirim Telegram + pembaca ulang config + laporan harian
    threading.Thread(target=telegram_loop, daemon=True).start()

    # v1.4: browser di PC tidak lagi dibuka otomatis saat dinyalakan /
    # dijalankan ulang setelah pembaruan - dashboard ini dipakai dari HP.

    log("")
    log("  Tekan Ctrl+C untuk berhenti.")
    log("")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("")
        log("[i] Program dihentikan. Sampai jumpa!")
    finally:
        try:
            httpd.server_close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
