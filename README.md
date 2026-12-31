# CekPC - Cek Kondisi PC

Program kecil untuk memantau kondisi PC (CPU, RAM, disk, suhu,
jaringan, proses terberat) langsung dari browser HP/iPhone -
lewat Wi-Fi lokal maupun dari mana saja lewat internet
(tunnel Cloudflare gratis).

v1.10 - LAN pusat & anak: PC tanpa internet tetap ke-update dan
terpantau. PC yang punya internet otomatis menjadi pusat, PC yang
tidak punya (anak) menemukannya lewat siaran di LAN: laporan anak
diteruskan pusat ke bot Telegram yang sama (tiap pesan bernama
PC-nya), anak mengambil pembaruan lewat server HTTP kecil di pusat
(port 8900, diperiksa SHA-1 per berkas), kirim /pc ke bot untuk
melihat kondisi semua PC sekaligus, dan dashboard pusat (termasuk
yang dibuka dari internet lewat HP) kini punya pemilih PC: kondisi
anak yang dipilih - CPU, RAM, suhu, disk, proses - tampil seperti
kondisi pusat beserta umur datanya; pilihan diingat di HP. Juga:
perbaikan crash "FileNotFoundError ... LibreHardwareMonitor.config"
saat LibreHardwareMonitor berjalan dari folder lain, dan
IZIN_FIREWALL_LAN.bat kini dibuat sendiri oleh program.

v1.9 - perbaikan "gagal kirim ke Telegram: [SSL:
CERTIFICATE_VERIFY_FAILED] certificate verify failed:
self-signed certificate in certificate chain" (jaringan
kantor/sekolah/hotspot/antivirus yang menyisipkan sertifikat
sendiri): pengiriman Telegram kini otomatis dicoba ulang tanpa
pemeriksaan sertifikat (dicatat di log; koneksi tetap terenkripsi
HTTPS) supaya pesan tetap sampai - berlaku juga untuk pendengaran
chat_id baru, unduhan file sensor/cloudflared, dan pembaruan
otomatis; jaringan kantor bisa tetap terperiksa penuh dengan
menaruh sertifikat akarnya sebagai file CA_SERTIFIKAT.pem di
folder program.

v1.8 - perbaikan "bot Telegram diam di satu PC, suhu mati di PC
lain": config_telegram.txt kini terbaca benar apa pun format
simpanan Notepadnya (UTF-8 BOM / Unicode dulu membuat token tidak
ketemu sehingga bot diam total); config yang diisi SETELAH program
jalan langsung aktif tanpa restart (dibaca ulang tiap 15 detik);
PC yang internetnya lewat proxy tetap bisa kirim (fallback ke
pengaturan proxy Windows); baris "Telegram" di dashboard dan
alamat_ip.txt menuliskan keadaan sebenarnya (terkirim / belum
diisi / gagal + sebabnya); sensor suhu tidak lagi mati karena
port 8085 dipakai program lain (pindah port otomatis) atau karena
LibreHardwareMonitor lama tidak bisa ditutup (tetap dijalankan
ulang); percobaan sensor tidak berhenti di 3 kali (tiap ±1 jam).

Fitur utama:
- Dashboard web ringan, tampilan disesuaikan untuk layar HP
- CPU (total + per kernel), RAM, disk, suhu CPU/GPU/SSD, jaringan
- Grafik tren CPU & RAM 24 jam terakhir dengan pilihan tampilan
  60 menit (v1.7; satu titik 24 jam = rata-rata per menit, pilihan
  rentang diingat di HP). Sumbu waktu memakai jam PC agar benar
  walau jam HP/PC berbeda (v1.5)
- 10 proses paling berat
- PIN opsional untuk mengamankan dashboard
- Alamat PC otomatis dikirim ke bot Telegram setiap dinyalakan
  dan setiap alamat berubah (atur di config_telegram.txt);
  sejak v1.4 pesan pertama dikirim SEGERA (tidak menunggu tunnel
  Cloudflare siap), alamat internet menyusul begitu siap; sejak
  v1.7.1 pesan yang gagal (internet belum siap saat PC menyala)
  dicoba lagi otomatis tiap 30 detik sampai terkirim; sejak v1.8
  config terbaca ulang tanpa restart, format simpanan Notepad apa
  pun terbaca, PC lewat proxy tetap bisa kirim, dan keadaan
  Telegram (terkirim/gagal + sebabnya) tampil di dashboard; sejak
  v1.9 jaringan yang menyisipkan sertifikat SSL sendiri (kantor,
  antivirus, hotspot) tidak lagi membuat pengiriman kandas
- LAN pusat & anak (v1.10): PC tanpa internet di rumah/kantor
  tetap terpantau - laporannya diteruskan pusat ke bot Telegram,
  kondisinya bisa dilihat dari dashboard pusat (pemilih PC), dan
  pembaruannya diambil lewat HTTP dari pusat. Peran ditentukan
  otomatis; file PERAN.txt bisa memaksanya.
- Browser di PC tidak dibuka otomatis saat program dinyalakan /
  dijalankan ulang setelah pembaruan (v1.4) - dashboard dipakai dari HP
- cloudflared (tunnel Cloudflare) otomatis diganti versi terbaru
  bila salinannya sudah lebih tua dari sekitar 120 hari (v1.4)
- Pembaruan otomatis: program mengecek repo pembaruan (version.txt)
  setiap 6 jam, lalu memperbarui dirinya sendiri. Repo utama:
  `gall54p-web/Qw` (privat, butuh token sekali isi di
  `config_github.txt`); repo cadangan: `gall54p-web/CPU` (publik).
  Periksa hubungan & token: `python cek_pc.py --cek-github`
- Port server pulih otomatis (v1.6): bila port 8000 dipakai sisa
  proses lama, sisa itu dihentikan; bila dipakai program lain,
  program otomatis pindah ke port bebas berikutnya - alamat baru
  langsung dikirim ke Telegram dan tertulis di alamat_ip.txt
- Suhu lebih tangguh di Windows 10 (v1.7): .NET Framework 4.7.2
  (syarat LibreHardwareMonitor 0.9.6) diperiksa lebih dulu beserta
  petunjuk memasangnya; LibreHardwareMonitor yang mati/salah atur
  dinyalakan ulang otomatis; kotak Suhu menuliskan penyebab yang
  sebenarnya bila sensor tidak terbaca. Sejak v1.7.1: unduhan file
  sensor yang gagal karena internet belum siap diulang otomatis
  tiap beberapa menit sampai berhasil, dan pemeriksaan .NET dibaca
  langsung dari registry Windows (instan, tidak bisa kehabisan
  waktu seperti cara PowerShell lama). Sejak v1.8: port sensor
  pindah otomatis bila 8085 dipakai program lain; LHM lama yang
  tidak bisa ditutup tetap digantikan instance baru; percobaan
  menyalakan sensor tidak berhenti di 3 kali (tiap ±1 jam)
- Analisa 24 jam: aplikasi apa yang paling memberatkan CPU & RAM
  (dashboard, laporan_24jam.txt, ringkasan harian ke Telegram)

## Cara pakai (Windows)
1. Ekstrak semua file ke satu folder, misal C:\CekPC\
2. Klik dua kali MULAI_CEK_PC.bat
3. Scan kode QR yang muncul dengan kamera HP

Hentikan dengan STOP_CEK_PC.bat. Panduan lengkap (bahasa
Indonesia) ada di PANDUAN.txt.

## Pembaruan
Versi terbaru selalu ada di branch `main` repo utama
`gall54p-web/Qw` (privat). Untuk menerbitkan versi baru: perbarui
`cek_pc.py` DAN `cek_pc_b.py` (keduanya selalu bersama), lalu
naikkan angka di `version.txt`. Semua PC yang memakai program ini
akan memperbarui dirinya sendiri dalam 6 jam berikutnya (repo
cadangan `gall54p-web/CPU` tetap terbaca bila repo utama tidak
bisa dihubungi).

## File
- `cek_pc.py`            : program utama, bagian 1 (Python 3.7+,
  butuh psutil)
- `cek_pc_b.py`          : program utama, bagian 2 (LAN, dashboard,
  dll; dimuat cek_pc.py - selalu diperbarui bersama)
- `version.txt`          : nomor versi terbaru
- `PANDUAN.txt`          : panduan lengkap
- `MULAI_CEK_PC.bat`     : menjalankan (Windows)
- `STOP_CEK_PC.bat`      : menghentikan (Windows)
- `IZIN_FIREWALL_LAN.bat`: membuka port LAN untuk pusat/anak
  (dibuat otomatis oleh program; jalankan sekali di tiap PC)
- `test_cek_pc.py`       : pengecekan otomatis (opsional)
- `laporan_24jam.txt`    : laporan analisa harian (dibuat otomatis
  saat program berjalan)

`config_telegram.txt` (pengaturan notifikasi Telegram) dan
`config_github.txt` (token repo privat) dibuat otomatis saat
pertama kali dijalankan. Isi token & chat_id milik Anda sendiri
di PC - kedua file itu sengaja diabaikan git supaya isinya tidak
pernah ikut terunggah.

## Catatan privasi
Data PC hanya mengalir lewat jalur terenkripsi Cloudflare ke
perangkat yang membuka alamatnya. Alamat PC juga dikirim ke
server Telegram agar bisa diteruskan ke bot Anda; data lain
tidak pernah dikirim ke mana pun. Laporan anak hanya lewat
jaringan lokal (LAN) ke pusat - tidak pernah keluar rumah.
