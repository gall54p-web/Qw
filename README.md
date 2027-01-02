# CekPC - Cek Kondisi PC

Program kecil untuk memantau kondisi PC (CPU, RAM, disk, suhu,
jaringan, proses terberat) langsung dari browser HP/iPhone -
lewat Wi-Fi lokal maupun dari mana saja lewat internet
(tunnel Cloudflare gratis).

v1.14.4 - laporan harian Telegram kini ringkas tapi jelas: 3 teratas
CPU & RAM plus satu baris sebab untuk yang terberat, tetap dibarengi
kesimpulan kesehatan & suhu (laporan lengkap tetap tersimpan di
laporan_24jam.txt); pesan alamat saat program dinyalakan tidak lagi
dobel - dulu setelah pesan "program aktif + IP lokal" program
mengirim lagi pesan alamat lengkap yang mengulang IP lokal & Wi-Fi
yang sama begitu tunnel internet siap, sekarang kabar susulannya
hanya berisi alamat internet yang baru siap; dan sensor suhu "macet"
disembunyikan otomatis - pin suhu motherboard yang tidak tersambung
(mis. "Temperature #3" milik chip Nuvoton) melapor angka tetap 90-an
derajat padahal ruangan dingin sehingga kartu Suhu & siaga kesehatan
salah lapor; sensor yang nilainya tak pernah berubah dan tinggi kini
disembunyikan, dan dimunculkan kembali begitu nilainya benar-benar
berubah.

v1.14.3 - kartu "Aplikasi Terberat" kini TIGA daftar live: di
bawah "Terberat CPU" (v1.14, 10 aplikasi) ada "Terbanyak RAM"
dan "Terberat GPU" (pemakaian kartu grafis per aplikasi - berguna
saat main game atau PC berat padahal CPU santai; tiap +-15 detik,
jam pembacaannya tertulis) - masing-masing 5 teratas. Kartu
"Riwayat 24 Jam" dihapus dari dashboard: yang mencatat dan
menganalisa beban 24 jam kini murni tugas Agen Analisis (kartu
"Agen Analisis", laporan harian Telegram, laporan_24jam.txt).
Agen Perbaikan kini pintar memilih program yang boleh ditutup:
program yang masih dipakai (jendela aktif / dipakai < 3,5 jam)
tidak pernah ditutup; program jarang dipakai boleh ditutup
sendiri; program rutin hanya setelah disetujui lewat Telegram
(agen mengirim penjelasannya, balas YA/TIDAK; tanpa jawaban 30
menit tidak ditutup). Pemakaian GPU per aplikasi dibaca dari
fitur bawaan Windows 10 1709+; di Windows lebih lama daftar GPU
menjelaskan penyebabnya sendiri.

v1.14.2 - semua pesan ke bot Telegram kini menyebut nama PC-nya
(siaga kesehatan kritis/pulih, tindakan Agen Perbaikan, pemasangan
pembaruan, pesan percobaan; dulu hanya pesan alamat dan laporan
harian yang menyebut nama) - bila beberapa PC memakai bot yang
sama, langsung ketahuan PC mana yang sedang berkabar.

v1.14.1 - perbaikan "pembaruan baru tidak terdeteksi": pemeriksaan
version.txt kini selalu meminta salinan segar (alamat diberi penanda
unik sehingga singgahan CDN - raw GitHub ±5 menit, jsdelivr lebih
lama - dilompati), berkas program yang diunduh saat memperbarui juga
selalu segar, dan ditambah sumber cadangan baru: CDN jsdelivr untuk
repo UTAMA - PC yang jaringannya memblokir raw GitHub (kantor/ISP
tertentu) kini tetap melihat versi terbaru, bukan hanya repo cadangan
CPU yang bisa tertinggal versinya.

v1.14 - perbaikan "daftar aplikasi terberat di dashboard": kotak
"Aplikasi Terberat" kini menampilkan aplikasi yang sedang berjalan
secara LANGSUNG (live, diperbarui tiap 2 detik) dan satu baris per
APLIKASI - dulu per proses, jadi chrome.exe bisa muncul 5-6 baris
dengan angka kecil-kecil dan tampak seperti riwayat yang tidak
berubah. Semua proses bernama sama kini dijumlah ("chrome (5)"
artinya 5 proses), angka CPU menjadi persen dari total PC (sama
seperti Task Manager), dan jam pembaruan tertulis di pojok kartu
supaya jelas datanya hidup. Kartu rata-rata di bawahnya diberi
judul "Riwayat 24 Jam" supaya tidak tertukar dengan yang live;
angkanya juga kini persen dari total PC. Sekalian diperbaiki:
kartu "Agen Analisis" dan "Agen Perbaikan" (v1.13) yang ternyata
tidak pernah tampil karena HTML-nya tidak pernah dibuat kini muncul
dan diperbarui otomatis, serta pembaruan v1.13 yang macet (tidak
pernah bisa menyelesaikan pemasangannya sendiri, PC terjebak
mencoba berulang tiap 6 jam) dibebaskan - program utuh kembali
diterbitkan sebagai pasangan seumur.

v1.13 - dua agen pintar: (1) AGEN PERBAIKAN - saat PC kritis
(RAM >= 92%, CPU >= 95%, suhu >= 85 derajat, disk nyaris penuh)
program memperbaiki sendiri secara bertahap dan aman: memangkas
memori proses terberat TANPA menutupnya, menurunkan prioritas
program penyebab beban, membersihkan file sementara berumur > 7
hari, dan sebagai pilihan terakhir menutup program penyebabnya -
hanya setelah kritis bertahan +-3 menit, hanya program pengguna
(proses sistem Windows, program pemantau, sensor suhu, tunnel,
antivirus tidak pernah disentuh; ada batas 8 penutupan/hari dan
jeda 1 jam per program). Setiap tindakan tampil di kartu "Agen
Perbaikan" dashboard dan dikabarkan ke Telegram. Pengaturan:
config_perbaikan.txt (aktif=off mematikan agen; tutup_program=off
melarang penutupan program). (2) AGEN ANALISIS - dari data 24 jam,
satu program terberat CPU dan satu terbanyak RAM dianalisa
sebabnya: bekerja tanpa henti, beban terjadwal jam tertentu,
ledakan sesaat, kebocoran memori (RAM naik terus tanpa kembali),
banyak proses sekaligus, dan sumbangannya terhadap beban PC -
lengkap dengan saran penanganan. Tampil di kartu "Agen Analisis"
dashboard, laporan harian Telegram jam 20:00, dan
laporan_24jam.txt.

v1.12.2 - kartu "Kesehatan Komponen" tidak pernah hilang lagi: penyebab
fitur kesehatan tidak muncul di sebagian PC (padahal versi sudah
terbaru) ditemukan - pasangan berkas program tidak seumur (cek_pc.py
baru tapi cek_pc_b.py yang menggambar dashboard masih lama, akibat
unduhan dari cache CDN yang basi). Pembaruan kini memeriksa pasangan
berkas seumur sebelum memasang (tidak pernah terpasang setengah),
pasangan yang salah diperbaiki sendiri saat program menyala, dan
halaman dashboard memuat ulang dirinya begitu program diperbarui.

v1.12 - kartu "Kesehatan Komponen" di dashboard: satu kesimpulan
SEHAT / WASPADA / KRITIS untuk seluruh komponen PC (CPU, RAM,
kapasitas penyimpanan, kesehatan disk fisik/SMART, suhu, GPU,
baterai, jaringan + internet, lama menyala), diperiksa otomatis
tiap 1 menit; komponen yang kritis (disk rusak, suhu menahun,
RAM penuh, jaringan putus, dsb.) langsung dikabarkan ke bot
Telegram (pengingat ulang paling cepat 1 jam sekali selama masih
kritis, dan kabar "pulih" saat semua kembali sehat); laporan
harian 24 jam kini membawa kesimpulan kesehatan. Dirancang untuk
PC yang menyala 24 jam.

v1.11 - fitur LAN pusat/anak (v1.10) dicabut seluruhnya: tanpa server
LAN, siaran UDP, PERAN.txt, IZIN_FIREWALL_LAN.bat, perintah /pc, dan
pemilih PC di dashboard. Tiap PC kembali berdiri sendiri - laporan
langsung ke bot Telegram dan pembaruan langsung dari GitHub (PC harus
punya internet). Sisa berkas lama (PERAN.txt, lan_status_anak.json,
IZIN_FIREWALL_LAN.bat) boleh dihapus dari folder program - tidak
dipakai lagi. Perbaikan lain tetap seperti v1.10: LibreHardwareMonitor
yang berjalan dari folder lain tidak lagi membuat crash
(FileNotFoundError ... LibreHardwareMonitor.config).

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
- Kesehatan komponen (v1.12): satu kartu meringkas kesehatan
  seluruh komponen - CPU, RAM, penyimpanan, disk fisik (SMART),
  suhu, GPU, baterai, jaringan/internet, lama menyala - dengan
  status SEHAT/WASPADA/KRITIS per komponen, diperiksa ulang tiap
  1 menit, dan siaga Telegram bila ada komponen yang kritis
- Aplikasi terberat yang sedang berjalan, live: tiga daftar -
  Terberat CPU (10 aplikasi) & Terbanyak RAM (5 teratas) tiap
  2 detik, dan Terberat GPU (5 teratas) tiap +-15 detik, satu
  baris per aplikasi (v1.14, diperluas v1.14.3)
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
  (kartu "Agen Analisis" di dashboard, laporan_24jam.txt,
  ringkasan harian ke Telegram)
- Agen Perbaikan (v1.13): PC kritis diperbaiki sendiri -
  pangkas memori, turunkan prioritas, bersihkan file
  sementara, tutup program penyebab (bila diizinkan; sejak
  v1.14.3 hanya yang jarang dipakai atau dengan persetujuan
  Telegram)
- Agen Analisis (v1.13): program terberat CPU & RAM 24 jam
  dianalisa sebab keberatannya beserta saran penanganan.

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
- `cek_pc_b.py`          : program utama, bagian 2 (dashboard,
  tunnel, dll; dimuat cek_pc.py - selalu diperbarui bersama)
- `version.txt`          : nomor versi terbaru
- `PANDUAN.txt`          : panduan lengkap
- `MULAI_CEK_PC.bat`     : menjalankan (Windows)
- `STOP_CEK_PC.bat`      : menghentikan (Windows)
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
tidak pernah dikirim ke mana pun.
