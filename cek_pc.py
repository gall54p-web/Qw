#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEK KONDISI PC - pantau PC Anda dari iPhone / HP
=================================================
Menampilkan CPU, RAM, disk, suhu, jaringan, aplikasi paling berat,
dan grafik CPU/RAM 24 jam terakhir (bisa diperinci 60 menit) pada
halaman web yang bisa dibuka lewat Safari iPhone, dari Wi-Fi lokal
maupun dari mana saja lewat internet (tunnel Cloudflare).

CARA PAKAI
----------
  Mode internet (dari mana saja) : python cek_pc.py --internet
  Mode lokal    (Wi-Fi sama)     : python cek_pc.py
  Ganti port                     : python cek_pc.py --port 8080
  Dengan PIN (opsional)          : python cek_pc.py --internet --pin 123456
  Jalan di latar belakang        : python cek_pc.py --background --internet
  Hentikan yang di latar belakang: python cek_pc.py --stop
  Pasang sensor suhu (Windows)   : python cek_pc.py --setup-suhu
  Periksa pembaruan dari GitHub  : python cek_pc.py --update
  Periksa hubungan ke repo       : python cek_pc.py --cek-github
  Tes kirim pesan Telegram       : python cek_pc.py --telegram-test

BARU DI VERSI 1.14.4 (laporan harian ringkas + 2 perbaikan)
----------------------------------------------------------------------
  - LAPORAN HARIAN TELEGRAM KINI RINGKAS. Dulu laporan jam 20:00
    memuat 5 program terberat CPU + 5 pemakai RAM terbesar lengkap
    dengan analisa panjang per program - lebih dari 25 baris di HP.
    Sekarang: 3 teratas per daftar plus satu baris sebab untuk si
    terberat; kesimpulan kesehatan dan suhu tetap ikut. Laporan
    lengkap tetap tersimpan di laporan_24jam.txt.
  - PESAN ALAMAT SAAT MENYALA TIDAK LAGI DOBEL. Dulu program
    mengirim pesan "program aktif + IP lokal", lalu begitu tunnel
    internet siap mengirim LAGI pesan alamat lengkap yang memuat IP
    lokal & Wi-Fi yang sama - terasa seperti pesan ganda. Sekarang
    kabar susulannya hanya berisi alamat internet yang baru siap itu.
  - SENSOR SUHU "MACET" DISEMBUNYIKAN. Pin suhu motherboard yang
    tidak tersambung apa pun (paling sering "Temperature #3" dst.
    dari chip Nuvoton/NCT) melapor angka tetap - biasanya 90-an
    derajat - padahal tidak mengukur kenyataan, sehingga kartu Suhu
    dan siaga kesehatan jadi menakut-nakuti. Sensor yang nilainya
    tidak pernah berubah sedikit pun beberapa pembacaan berturut-turut
    dan nilainya tinggi kini disembunyikan otomatis, dan dimunculkan
    kembali begitu nilainya benar-benar berubah.

BARU DI VERSI 1.14.3 (RAM & GPU live; riwayat 24 jam kini murni
----------------------------------------------------------------------
  - KARTU "APLIKASI TERBERAT" KINI TIGA DAFTAR LIVE. Di bawah
    daftar "Terberat CPU" yang sudah ada sejak v1.14, kini ada dua
    daftar baru yang juga hidup: "Terbanyak RAM" (aplikasi yang
    paling banyak memakan memori saat ini) dan "Terberat GPU"
    (aplikasi yang paling banyak memakai kartu grafis - terlihat
    saat main game, editing video, atau PC terasa berat padahal
    CPU-nya santai). CPU & RAM diperbarui tiap 2 detik, GPU tiap
    +-15 detik (pembacaannya lebih berat, jam pembacaannya tertulis
    di kartu). Daftar CPU memuat 10 aplikasi; daftar RAM dan GPU
    masing-masing 5 teratas.
  - KARTU "RIWAYAT 24 JAM" DIHAPUS DARI DASHBOARD. Dashboard kini
    murni menampilkan keadaan SEKARANG. Pencatatan dan analisa
    beban sepanjang 24 jam sepenuhnya ditangani Agen Analisis:
    kartu "Agen Analisis" (kenapa program terberat jadi seberat
    itu), laporan harian Telegram jam 20:00, dan laporan_24jam.txt.
    Data yang dicatat tidak berkurang - hanya tampilannya di
    dashboard yang dirapikan.
  - AGEN PERBAIKAN KINI PINTAR MEMILIH PROGRAM YANG BOLEH DITUTUP.
    Dulu ia bisa menutup program yang sedang Anda kerjakan begitu
    PC kritis 3 menit. Sekarang: (1) program yang MASIH DIPAKAI
    (jendelanya sedang aktif, atau dipakai dalam 3,5 jam terakhir)
    TIDAK PERNAH ditutup - paling jauh memorinya dipangkas dan
    prioritasnya diturunkan; (2) program yang jarang dipakai /
    bukan rutinitas boleh ditutup sendiri seperti biasa; (3) program
    RUTIN (dipakai >= 30 menit seluruhnya, atau di >= 2 hari
    berbeda) hanya boleh ditutup setelah Anda MENYETUJUI lewat
    Telegram - agen mengirim penjelasannya (program apa, kenapa,
    kapan terakhir dipakai), Anda balas YA untuk mengizinkan atau
    TIDAK untuk menolak. Tanpa jawaban dalam 30 menit: tidak
    ditutup. Penolakan diingat 6 jam (tidak ditanya ulang terus).
    Pemakaian program dicatat otomatis di pemakaian_aplikasi.json.
  - Pemakaian GPU per aplikasi dibaca dari performance counter
    bawaan Windows 10 versi 1709 (Fall Creators Update) ke atas.
    Di Windows lebih lama daftar "Terberat GPU" menuliskan
    penyebabnya sendiri; daftar CPU dan RAM tetap jalan normal.

BARU DI VERSI 1.14.2 (nama PC di setiap pesan Telegram)
----------------------------------------------------------------------
  - SEMUA pesan yang dikirim ke bot Telegram kini menyebut NAMA PC
    pengirimnya: siaga kesehatan kritis dan pulihnya, tindakan Agen
    Perbaikan, pemberitahuan memasang pembaruan, sampai pesan
    percobaan --telegram-test. Dulu hanya pesan alamat dan laporan
    harian yang menyebut nama PC; pesan lain hanya menulis "PC" -
    bila beberapa PC memakai bot yang sama, tidak ketahuan PC mana
    yang sedang berkabar. Sekarang setiap pesan langsung menyebut
    namanya.

BARU DI VERSI 1.14.1 (versi baru di repo kini SELALU terdeteksi)
----------------------------------------------------------------------
  - PEMBARUAN BARU TIDAK TERDETEKSI - DIPERBAIKI. Penyebabnya ada
    dua: (1) pemeriksaan version.txt bisa mendapat salinan LAMA dari
    singgahan CDN (raw GitHub menyimpan salinan +-5 menit, CDN jsdelivr
    jauh lebih lama), dan (2) PC yang jaringannya tidak bisa mencapai
    raw GitHub (diblokir kantor/ISP) hanya melihat repo cadangan CPU
    yang versinya tertinggal - versi terbaru tidak pernah terlihat.
    Sekarang: pemeriksaan versi SELALU meminta salinan segar (alamat
    diberi penanda unik sehingga singgahan dilompati), berkas program
    yang diunduh saat memperbarui juga selalu segar, dan ditambah
    sumber cadangan baru: CDN jsdelivr untuk repo UTAMA - jadi PC yang
    hanya bisa mencapai jsdelivr pun tetap melihat versi terbaru.
    (Sumber repo CPU tetap ada, tapi paling akhir karena bisa
    tertinggal versinya.)

BARU DI VERSI 1.14.0 (aplikasi terberat LIVE + kartu agen diperbaiki)
----------------------------------------------------------------------
  - KOTAK "APLIKASI TERBERAT" KINI BENAR-BENAR LANGSUNG (LIVE) DAN PER
    APLIKASI. Dulu daftar ini per PROSES: chrome.exe bisa muncul 5-6
    baris dengan angka kecil-kecil sehingga tampak seperti daftar beku
    / riwayat yang tidak berubah. Sekarang satu baris per APLIKASI -
    semua prosesnya dijumlah (chrome (5) artinya 5 proses), angka CPU
    adalah persen dari TOTAL PC (sama seperti Task Manager), dan di
    pojok kartu tertulis jam pembaruannya ("langsung 14:03:07")
    supaya jelas datanya hidup, diperbarui tiap 2 detik. Kartu
    rata-rata di bawahnya diberi judul "Riwayat 24 Jam" dan angkanya
    kini juga persen dari total PC.
  - KARTU "AGEN ANALISIS" DAN "AGEN PERBAIKAN" AKHIRNYA TAMPIL.
    Kedua agen pintar v1.13.0 ternyata tidak pernah terlihat di
    dashboard: bagian HTML kartunya tidak pernah dibuat dan data
    analisisnya tidak pernah digambar. Sekarang keduanya tampil dan
    diperbarui otomatis (analisa tiap 5 menit, perbaikan tiap 30
    detik).
  - PEMBARUAN v1.13.0 YANG MACET DIBEBASKAN. Sistem pembaruan v1.13.0
    ternyata tidak pernah bisa menyelesaikan pemasangannya sendiri
    (penanda pasangan cek_pc_b.py tidak pernah naik ke 1.13.0),
    sehingga PC yang sudah mengambilnya terjebak mencoba berulang
    tiap 6 jam. Sekarang program utuh diterbitkan langsung sebagai
    pasangan seumur (cek_pc.py + cek_pc_b.py v1.14.0) - pembaruan
    dari versi apa pun (v1.9 s.d. v1.13.0) kembali lancar tanpa
    pasang ulang manual.

BARU DI VERSI 1.13.0 (dua agen pintar: perbaikan otomatis & analisis sebab)
----------------------------------------------------------------------
  - AGEN PERBAIKAN: PC KRITIS DIPERBAIKI SENDIRI. Saat komponen PC
    masuk taraf KRITIS (RAM >= 92%, CPU >= 95%, suhu >= 85 derajat,
    disk nyaris penuh), agen ini turun tangan bertahap dan aman:
    memangkas memori proses terberat TANPA menutupnya (Windows),
    menurunkan prioritas program penyebab beban, membersihkan file
    sementara berumur > 7 hari saat disk nyaris penuh, dan sebagai
    pilihan terakhir menutup program penyebabnya - hanya setelah
    keadaan kritis bertahan beberapa menit, hanya untuk program
    pengguna (proses sistem Windows, program pemantau ini, sensor
    suhu, dan antivirus tidak pernah disentuh). Setiap tindakan
    dicatat di dashboard dan dikabarkan ke Telegram. Pengaturannya
    ada di config_perbaikan.txt (bisa dimatikan: aktif=off; mode
    menutup program juga bisa dimatikan terpisah: tutup_program=off).
  - AGEN ANALISIS: KENAPA PROGRAM TERBERAT JADI SEBERAT ITU. Dari
    data 24 jam, agen ini mengambil SATU program terberat CPU dan
    SATU program terbanyak RAM lalu mendiagnosis sebabnya: bekerja
    tanpa henti sepanjang hari, beban yang datang terjadwal pada
    jam tertentu (pembaruan/pemindaian), ledakan sesaat lalu tenya,
    kebocoran memori (RAM naik terus tanpa kembali), banyak proses
    sekaligus (satu per tab/pekerjaan), dan berapa persen beban
    seluruh PC yang disumbangkannya - lengkap dengan saran
    penanganannya. Hasilnya tampil di kartu "Agen Analisis"
    dashboard, ikut dalam laporan harian Telegram jam 20:00, dan
    tersimpan di laporan_24jam.txt.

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

BARU DI VERSI 1.12.1 (suhu berwarna merah-hijau - ringkas tapi detail)
----------------------------------------------------------------------
  - KOTAK SUHU DI DASHBOARD KINI BERWARNA. Tampilan tetap ringkas
  (nama sensor + angka) tapi angkanya diberi warna: HIJAU = normal
  (di bawah 70 derajat), ORANYE = mulai panas (70-85), MERAH =
  kepanasan (di atas 85) - sekali lirik langsung ketahuan sensor
  mana yang perlu diperhatikan.
  - SUHU DI TELEGRAM JUGA BERWARNA. Laporan harian 24 jam kini membawa
  deretan suhu tiap sensor lengkap dengan penanda warnanya, dan siaga
  kesehatan kritis ikut menandai suhu yang kepanasan.
  - VERSI PROGRAM KELIHATAN DI DASHBOARD. Bagian bawah halaman kini
  menuliskan versi yang sedang berjalan, jadi mudah memastikan HP
  membuka halaman versi terbaru (bila tertulis versi lama, cukup muat
  ulang halamannya).

BARU DI VERSI 1.12 (kesehatan seluruh komponen PC - untuk PC 24 jam)
----------------------------------------------------------------------
  - KARTU "KESEHATAN KOMPONEN" DI DASHBOARD. PC yang menyala 24 jam
  butuh lebih dari sekadar angka beban: kini ada satu kartu yang
  meringkas kesehatan SEMUA komponen - CPU, RAM, kapasitas
  penyimpanan, kesehatan disk fisik (SMART), suhu, GPU, baterai,
  jaringan (termasuk sambungan internet), dan lama menyala - tiap
  komponen berstatus titik hijau/kuning/merah plus satu kesimpulan
  besar SEHAT / WASPADA / KRITIS di atasnya. Diperiksa ulang
  otomatis tiap 1 menit oleh thread sendiri, jadi dashboard tetap
  ringan seperti biasa.
  - SIAGA TELEGRAM BILA ADA KOMPONEN KRITIS. Disk yang mulai rusak,
  suhu yang menahun, RAM yang penuh, atau jaringan yang putus
  langsung dikabarkan ke bot Telegram (diingatkan ulang paling
  cepat 1 jam sekali selama masih kritis, dan sekali lagi ketika
  semua komponen pulih) - PC 24 jam tidak perlu diintip terus
  menerus untuk tahu ada masalah.
  - LAPORAN HARIAN MEMBAWA KESEHATAN. Ringkasan 24 jam yang dikirim
  ke Telegram tiap malam (jam 20:00) kini ditambah satu baris
  kesimpulan kesehatan komponen saat laporan dibuat.

BARU DI VERSI 1.11.1 (pesan jelas saat instalasi Python di PC rusak)
----------------------------------------------------------------------
  - TRACEBACK MENTAH "DLL load failed while importing select" TIDAK LAGI
  MUNCUL SAAT PROGRAM DINYALAKAN. Pesan itu sebenarnya tanda
  instalasi Python di PC itu yang rusak (misalnya berkas dua versi
  Python tercampur di satu folder, atau Python 32-bit dipasang di
  Windows 64-bit), bukan kesalahan program Cek PC - dan program
  tidak bisa memperbaikinya sendiri. Sekarang bila itu terjadi,
  program berhenti dengan pesan yang menjelaskan apa yang terjadi
  dan cara memasang ulang Python dengan benar, bukan traceback
  mentah yang menakutkan.

BARU DI VERSI 1.11 (fitur LAN pusat/anak dihapus kembali)
----------------------------------------------------------------------
  - FITUR LAN PUSAT/ANAK (v1.10) DICABUT SELURUHNYA. Pemantauan PC
  tanpa internet lewat pusat di LAN, pemilih PC di dashboard,
  perintah /pc di bot, server pembaruan LAN, siaran UDP, PERAN.txt,
  dan IZIN_FIREWALL_LAN.bat dihapus dari program. Tiap PC kembali
  berdiri sendiri: laporan langsung ke bot Telegram dan pembaruan
  langsung dari GitHub (PC harus punya internet).
  - Sisa berkas lama boleh dihapus dari folder program: PERAN.txt,
  lan_status_anak.json, dan IZIN_FIREWALL_LAN.bat (tidak dipakai lagi).

BARU DI VERSI 1.10 (LHM dari folder lain tidak lagi membuat crash; fitur LAN-nya dihapus di v1.11)
----------------------------------------------------------------------
  - LHM DARI FOLDER LAIN TIDAK LAGI MEMBUAT CRASH. Bila
  LibreHardwareMonitor sedang berjalan dari folder lain sementara
  foldernya belum ada di folder program, MULAI_CEK_PC.bat dulu
  berhenti total dengan error FileNotFoundError - kini file sensor
  disiapkan dulu, LHM lama dihentikan bila bisa (bila tidak, port
  sensor otomatis pindah), lalu instance baru dinyalakan.

BARU DI VERSI 1.9  (perbaikan: gagal kirim ke Telegram karena sertifikat SSL)
--------------------------------------------------------------------------------
  - GAGAL KIRIM "CERTIFICATE_VERIFY_FAILED ... self-signed certificate in
  certificate chain". Sebagian jaringan (kantor, sekolah, hotspot,
  maupun antivirus yang memeriksa HTTPS) menyisipkan sertifikat
  buatan sendiri di tiap koneksi HTTPS, sehingga Python menolak
  mengirim apa pun dan bot Telegram diam padahal internetnya sehat.
  Sekarang pengiriman otomatis dicoba ulang tanpa pemeriksaan
  sertifikat (dicatat di log; koneksi tetap terenkripsi HTTPS, hanya
  keaslian sertifikatnya tidak bisa diperiksa pada jaringan itu) -
  berlaku juga untuk pendengaran chat_id baru, unduhan file sensor/
  cloudflared, dan pembaruan otomatis. Keadaan itu diingat selama
  program jalan, jadi hanya percobaan pertama yang dua kali.
  - PC KANTOR BISA TETAP TERPERIKSA PENUH: simpan sertifikat akar
  jaringan (dari IT kantor) sebagai file CA_SERTIFIKAT.pem di
  folder program - sertifikatnya ikut dipercaya dan pemeriksaan
  sertifikat jalan normal (lihat PANDUAN.txt).

BARU DI VERSI 1.8  (perbaikan: bot Telegram diam di satu PC, suhu mati di PC lain)
--------------------------------------------------------------------------------
  - BOT YANG DIAM KARENA config_telegram.txt. Ternyata config yang disimpan
  dengan Notepad bisa berawalan tanda BOM (disimpan sebagai "UTF-8 with
  BOM" / "Unicode") sehingga token & chat_id-nya tidak terbaca - bot
  diam total tanpa pesan apa pun. Sekarang semua format simpanan
  Notepad terbaca benar.
  - BOT LANGSUNG AKTIF TANPA RESTART. Dulu token/chat_id hanya dibaca
  sekali saat program menyala; bila config diisi SETELAH program
  jalan, bot tetap diam sampai di-restart. Sekarang perubahan
  config_telegram.txt terbaca otomatis (dicek tiap 15 detik).
  - PC YANG BUTUH PROXY. Bila PC ini internetnya lewat proxy, kirim ke
  api.telegram.org kini dicoba juga lewat pengaturan proxy Windows
  setelah koneksi langsung gagal (dulu: langsung menyerah).
  - PESAN TIDAK MENUNDA DASHBOARD. Semua pengiriman Telegram pindah ke
  thread sendiri; pesan yang gagal terus dicoba ulang tiap 30 detik
  sampai terkirim, tanpa pernah membuat statistik/dashboard tersendat.
  - STATUS TELEGRAM TERLIHAT. Baris "Telegram" di dashboard (kartu
  Jaringan) dan di alamat_ip.txt kini menuliskan keadaan sebenarnya:
  terkirim / belum diisi / gagal kirim + sebabnya (mis. token salah).
  - SUHU MATI KARENA PORT 8085 DIPAKAI PROGRAM LAIN. Web server sensor
  (LibreHardwareMonitor) kini otomatis memakai port bebas berikutnya
  bila 8085 sedang dipakai program lain - dulu suhu mati diam-diam.
  - SUHU MATI KARENA LHM LAMA TIDAK BISA DITUTUP. LibreHardwareMonitor
  yang berjalan sebagai administrator tidak bisa dihentikan program
  ini; kini tetap dijalankan ulang dengan pengaturan benar + kotak
  Suhu menjelaskan cara menutupnya sendiri bila perlu.
  - PENCOBAAN SUHU TIDAK BERHENTI DI 3X. Bila jendela izin Windows
  terlewat, sensor dicoba nyalakan lagi setiap +-1 jam (dulu: menyerah
  sampai program dijalankan ulang). Bila .NET Framework terlalu lama,
  halaman unduhnya dibuka otomatis saat MULAI dijalankan.

BARU DI VERSI 1.7.1  (perbaikan untuk PC yang internetnya lama siap)
-------------------------------------------------------------------
  - ALAMAT IP KINI PASTI SAMPAI KE TELEGRAM. Bila internet PC baru
  menyala lama (mis. Wi-Fi butuh beberapa menit untuk terhubung),
  pesan alamat yang gagal terkirim saat program menyala kini
  dicoba lagi otomatis tiap 30 detik sampai benar-benar terkirim.
  (Dulu: bila IP lokal tidak berubah, pesan yang gagal itu tidak
  pernah dicoba lagi sehingga bot Telegram tidak pernah memberi
  alamat IP.)
  - SENSOR SUHU TIDAK LAGI MATI HANYA KARENA INTERNET LAMBAR.
  File sensor (LibreHardwareMonitor) yang gagal diunduh saat
  program menyala (internet belum siap) kini dicoba lagi otomatis
  tiap beberapa menit tanpa batas, tanpa jendela izin apa pun;
  begitu unduhan selesai, sensor dinyalakan sendiri. Kotak Suhu
  juga kini menjelaskan bila penyebabnya file belum terunduh.
  - PERIKSA .NET FRAMEWORK LEBIH ANDAL. Windows 10 yang baru
  menyala sering menjalankan PowerShell sangat lambat sehingga
  pemeriksaan .NET 4.7.2 (syarat sensor suhu) tidak sempat
  memberi jawaban dan penyebab suhu mati tidak ketahuan. Kini
  dibaca langsung dari registry Windows - instan dan pasti.
  - Bila internet belum siap, alamat IP lokal tetap ditampilkan
  (diambil dari kartu Wi-Fi/LAN), bukan "tidak terhubung".

BARU DI VERSI 1.7
-----------------
  - GRAFIK 24 JAM. Grafik CPU/RAM kini menampilkan 24 jam terakhir
  (satu titik = rata-rata per menit). Ada tombol kecil di kotak
  grafik untuk berganti tampilan 24 jam <-> 60 menit; pilihan
  terakhir diingat di HP Anda.
  - SUHU LEBIH TANGGUH DI WINDOWS 10. Penyebab suhu mati yang paling
  umum kini ditangani sendiri oleh program: .NET Framework 4.7.2
  (syarat LibreHardwareMonitor 0.9.6 yang belum ada di Windows 10
  lama) diperiksa lebih dulu lengkap dengan petunjuk memasangnya;
  LibreHardwareMonitor yang mati atau salah atur dinyalakan ulang
  otomatis; dan kotak Suhu kini menuliskan penyebab yang
  sebenarnya, bukan pesan umum saja.

BARU DI VERSI 1.6
-----------------
  - PORT TIDAK LAGI MEMBUAT PROGRAM GAGAL. Dulu, bila port 8000 masih
  dipakai (sisa proses lama / program lain), program langsung mati.
  Sekarang: sisa Cek PC lama dihentikan dulu; bila port cuma
  tertahan bekas koneksi lama (TIME_WAIT) tetap dipakai; bila
  benar-benar dipakai program lain, otomatis pindah ke port bebas
  berikutnya. Alamat terbaru selalu dikirim ke Telegram dan tertulis
  di alamat_ip.txt.
  - STOP dan deteksi "sudah berjalan" kini mengenali Cek PC dari
  folder mana pun di PC itu (dulu hanya folder yang sama).

BARU DI VERSI 1.5
-----------------
  - GRAFIK CPU/RAM DIPERBAIKI. Grafik 60 menit ternyata tidak pernah
  menggambar sama sekali sejak versi pertama: data CPU & RAM yang
  sudah dikumpulkan selalu terbuang karena penampung riwayatnya
  salah tulis ukuran (nol). Sekarang data tersimpan dan grafik
  menggambar garis CPU & RAM seperti mestinya.
  - Grafik kini memakai waktu PC sebagai patokan sumbu waktu, jadi
  tetap benar walau jam HP dan jam PC berbeda; dan bila terjadi
  kesalahan menggambar, pesannya tampil di kotak grafik (tidak
  gagal diam-diam lagi).
  - Sumber pembaruan pindah ke repo privat gall54p-web/Qw dengan repo
  cadangan publik gall54p-web/CPU. Repo privat butuh token sekali
  isi di config_github.txt (caranya di PANDUAN.txt); tanpa token,
  pembaruan tetap jalan lewat repo cadangan.
  - Perintah baru:  python cek_pc.py --cek-github  untuk memeriksa
  hubungan ke repo pembaruan dan kebenaran token.

BARU DI VERSI 1.4
-----------------
  - Pesan Telegram "program aktif" kini dikirim SEGERA saat program
  dinyalakan. Dulu ia menunggu tunnel Cloudflare siap dulu (bisa
  puluhan detik) sehingga pesan lama sampai; sekarang pesan pertama
  berisi alamat lokal langsung meluncur, lalu alamat internet
  dikirim menyusul begitu tunnel siap.
  - Browser di PC TIDAK lagi dibuka otomatis saat program dinyalakan
  atau dijalankan ulang setelah pembaruan (dashboard memang dipakai
  dari HP/iPhone).
  - cloudflared (tunnel Cloudflare) otomatis diganti versi terbaru
  bila salinan di folder program sudah lebih tua dari +-120 hari.

BARU DI VERSI 1.3
-----------------
  - Analisa 24 jam: program terus mencatat beban CPU dan RAM tiap
  aplikasi selama 24 jam terakhir. Hasilnya tampil di dashboard
  (bagian "Analisa 24 Jam"), tersimpan di laporan_24jam.txt, dan
  ringkasannya dikirim ke Telegram sekali sehari (jam 20:00).

BARU DI VERSI 1.2
-----------------
  - Alamat PC (IP lokal + alamat internet) otomatis dikirim ke bot
  Telegram setiap program dinyalakan dan setiap kali alamatnya
  berubah. Pengaturannya ada di file config_telegram.txt.
  - Pembaruan otomatis: program mengecek repo GitHub
  (gall54p-web/CPU) saat dinyalakan dan setiap 6 jam; bila ada
  versi baru, ia mengunduh, memasang sendiri, lalu menjalankan
  ulang dirinya.

Kebutuhan : Python 3.7+ dan modul psutil  (python -m pip install psutil)
            Modul qrcode opsional, untuk kode QR di terminal.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import re
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import deque

# v1.11.1: bila instalasi Python di PC rusak (misalnya berkas dua versi
# Python tercampur, atau Python 32-bit di Windows 64-bit), impor ini
# gagal dengan "DLL load failed while importing select" - dulu program
# mati dengan traceback mentah. Sekarang dijelaskan dengan kata-kata
# yang jelas apa yang terjadi dan cara memperbaikinya; program memang
# tidak bisa berjalan sampai Python-nya diperbaiki.
try:
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
except ImportError as _e:
    print("[X] Bagian inti Python gagal dimuat: %s" % _e)
    print("    Ini bukan kesalahan program Cek PC. Tanda seperti ini")
    print("    berarti instalasi Python di PC ini rusak - biasanya")
    print("    berkas dua versi Python tercampur di satu folder, atau")
    print("    Python 32-bit dipasang di Windows 64-bit. Program tidak")
    print("    bisa berjalan sampai instalasi Python diperbaiki.")
    print("")
    print("    Cara memperbaiki:")
    print("      1. Unduh instalasi Python terbaru dari www.python.org")
    print("         (pilih installer Windows 64-bit bila Windows Anda")
    print("         64-bit).")
    print("      2. Jalankan installernya; bila ada pilihan Repair pilih")
    print("         itu. Bila tidak ada, lepaskan Python lama lewat")
    print("         Settings > Apps, lalu pasang yang baru.")
    print("      3. Setelah selesai, pasang lagi modulnya:")
    print("             python -m pip install psutil")
    print("      4. Jalankan lagi MULAI_CEK_PC.bat.")
    sys.exit(1)

from urllib.parse import parse_qs, urlencode

try:
    import psutil
except ImportError:
    print("Modul 'psutil' belum terpasang.")
    print("Jalankan perintah berikut, lalu coba lagi:")
    print("    python -m pip install psutil")
    sys.exit(1)

__version__ = "1.14.4"
IS_WINDOWS = platform.system() == "Windows"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TUNNEL_URL_RE = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")

SAMPLE_INTERVAL = 2.0      # detik - pembaruan statistik
HISTORY_INTERVAL = 5.0      # detik - satu titik grafik (tampilan 60 mnt)
HISTORY_SECONDS = 3600.0    # rentang tampilan rinci: 60 menit
# v1.7: tampilan utama grafik = 24 jam; tiap titik = rata-rata per menit
HISTORY24_INTERVAL = 60.0
HISTORY24_MINUTES = 24 * 60
DISK_INTERVAL = 5.0
TEMP_INTERVAL = 30.0
COOKIE_OK = "cekpc_ok"

ADDR_FILE = os.path.join(BASE_DIR, "alamat_ip.txt")
QR_FILE = os.path.join(BASE_DIR, "qr_cek_pc.png")
LOG_FILE = os.path.join(BASE_DIR, "cek_pc.log")

# Notifikasi Telegram: pengaturan di config_telegram.txt
TELEGRAM_FILE = os.path.join(BASE_DIR, "config_telegram.txt")
TELEGRAM_API = "https://api.telegram.org/bot%s/%s"

# v1.5: token akses repo privat (opsional), pengaturan di config_github.txt
GITHUB_FILE = os.path.join(BASE_DIR, "config_github.txt")

# Pembaruan otomatis dari GitHub (repo tempat versi terbaru disimpan).
# v1.5: repo utama Qw bersifat PRIVAT - butuh token di config_github.txt
# agar bisa dibaca; bila tidak terbaca, program memakai repo cadangan CPU.
REPO_OWNER = "gall54p-web"
REPO_NAME = "Qw"
REPO_CADANGAN = "CPU"
REPO_BRANCH = "main"
UPDATE_INTERVAL = 6 * 3600.0      # cek pembaruan tiap 6 jam
UPDATE_DELAY = 20.0               # jeda sebelum cek pertama setelah mulai

# v1.4: salinan cloudflared milik kita diganti versi terbaru bila lebih tua dari ini
CLOUDFLARED_MAKS_UMUR = 120 * 86400.0
ARGS_FILE = os.path.join(BASE_DIR, ".cekpc_argumen.json")

# Analisa pemakaian per aplikasi: jendela 24 jam (v1.3)
ANALISA_FILE = os.path.join(BASE_DIR, "analisa_proses.json")
LAPORAN_FILE = os.path.join(BASE_DIR, "laporan_24jam.txt")
ANALISA_JENDELA = 24 * 3600.0     # data lebih tua dari ini dibuang
ANALISA_SIMPAN = 300.0            # simpan ke file tiap 5 menit
LAPOR_JAM = 20                    # jam kirim laporan harian ke Telegram
# v1.14.3: jeda pembacaan pemakaian GPU per aplikasi (counter "GPU
# Engine" dibaca lewat PowerShell yang lambat, jadi TIDAK tiap tick
# 2 detik - thread sendiri yang membaca, hasilnya dipakai kartu live)
GPU_INTERVAL = 15.0

# v1.12: pemeriksaan kesehatan seluruh komponen PC (kartu "Kesehatan
# Komponen" di dashboard) - dikumpulkan tiap 1 menit di thread sendiri.
SEHAT_INTERVAL = 60.0
SEHAT_SEMBUH_JEDA = 3600.0        # jeda ulang siaga Telegram komponen kritis

# v1.13: AGEN PERBAIKAN - memperbaiki PC sendiri saat kritis
PERBAIKAN_FILE = os.path.join(BASE_DIR, "config_perbaikan.txt")
PERBAIKAN_INTERVAL = 60.0          # agen memeriksa keadaan tiap 1 menit
PERBAIKAN_JEDA_AKSI = 300.0        # jeda minimal antar tindakan (5 menit)
PERBAIKAN_BUKTI = 3                # x kritis berturut-turut sebelum menutup program
PERBAIKAN_TUTUP_JEDA = 3600.0      # jeda menutup ulang program bernama sama (1 jam)
PERBAIKAN_TUTUP_MAKS = 8           # batas menutup program per hari
PERBAIKAN_TEMP_UMUR = 7 * 86400    # file sementara lebih tua dari ini boleh dihapus
# v1.14.3: aturan pintar menutup program - program yang masih dipakai
# tidak pernah ditutup; program rutin butuh persetujuan Telegram dulu.
PEMAKAIAN_FILE = os.path.join(BASE_DIR, "pemakaian_aplikasi.json")
PEMAKAIAN_SIMPAN = 300.0           # simpan catatan pemakaian tiap 5 menit
PEMAKAIAN_HARI = 14                # riwayat pemakaian dipertahankan 14 hari
FOKUS_INTERVAL = 20.0              # jeda cek jendela yang sedang aktif
DIPAKAI_JENDELA = 3.5 * 3600.0     # "masih dipakai" = dipakai < 3,5 jam lalu
RUTIN_MENIT_MIN = 30               # rutin = total dipakai >= 30 menit ...
RUTIN_HARI_MIN = 2                 # ... atau aktif >= 5 menit di >= 2 hari
SETUJU_TIMEOUT = 30 * 60.0         # permintaan izin hangus setelah 30 menit
SETUJU_DITOLAK_JEDA = 6 * 3600.0   # penolakan diingat 6 jam per program

# LibreHardwareMonitor: program gratis sumber data suhu di Windows.
LHM_DIR = os.path.join(BASE_DIR, "LibreHardwareMonitor")
LHM_EXE = os.path.join(LHM_DIR, "LibreHardwareMonitor.exe")
LHM_CONFIG = os.path.join(LHM_DIR, "LibreHardwareMonitor.config")
LHM_PORT = 8085
LHM_URL = ("https://github.com/LibreHardwareMonitor/LibreHardwareMonitor"
           "/releases/download/v0.9.6/LibreHardwareMonitor.zip")
LHM_SHA256 = "086d9f1b5a99e643edc2cfaaac16051685b551e4c5ac0b32a57c58c0e529c001"

# v1.7: LHM 0.9.6 butuh .NET Framework 4.7.2 (bawaan Windows 10 1803+ /
# Windows 11). Angka "Release" registry 461808 = 4.7.2; lebih kecil
# berarti LHM tidak akan bisa berjalan (penyebab suhu mati yang paling
# sering di Windows 10 yang belum pernah di-update).
DOTNET_MIN = 461808
# v1.8: halaman unduh .NET 4.7.2 (dibuka di browser saat .NET terlalu lama)
DOTNET_HALAMAN = "https://dotnet.microsoft.com/download/dotnet-framework/net472"

# v1.8: pesan peringatan .NET hanya sekali per sesi (tidak tiap percobaan)
_DOTNET_SUDAH = False

PORT = 8000
TUNNEL_URL = None
PIN = None
MONITOR = None
TUNNEL_PROC = None
LATAR = False        # True bila ini instance server yang berjalan di latar belakang

# Keadaan notifikasi Telegram (diisi saat program mulai)
# v1.8: err/ok_time/pakai_proxy untuk status di dashboard; kunci agar
# pengiriman tidak pernah menumpuk; kirim_ip/kirim_key pesan yang sedang
# menunggu terkirim (dikirim ulang oleh telegram_loop sampai sampai).
TG = {"token": "", "chat": "", "on": False, "siap": False,
      "last_key": None, "last_time": 0.0, "err_time": 0.0,
      "err": "", "ok_time": 0.0, "pakai_proxy": False, "dari_cli": False,
      "mulai_terkirim": False, "kirim_ip": None, "kirim_key": None,
      "sehat_t": 0.0, "sehat_pulih": True,     # v1.12: siaga kesehatan
      "kunci": threading.Lock()}

# v1.8: waktu modifikasi config_telegram.txt yang terakhir dibaca
TG_MTIME = None

# v1.5: token GitHub untuk membaca repo privat (diisi saat program mulai)
GH = {"token": ""}

# v1.7: sebab terakhir sensor suhu tidak terbaca - dipakai supaya pesan
# di kotak Suhu menjelaskan masalah yang sebenarnya, bukan tebak-tebakan
SUHU_SEBAB = ""


def log(msg):
    print(msg, flush=True)


# ==================================================================
#  SERTIFIKAT SSL JARINGAN YANG MENYISIPKAN SIJILNYA SENDIRI (v1.9)
# ==================================================================
# Sebagian jaringan (kantor, sekolah, hotspot, maupun antivirus yang
# memeriksa HTTPS) mengganti sertifikat situs dengan sertifikat buatan
# sendiri. Python lalu menolak koneksi dengan pesan
#   "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed:
#    self-signed certificate in certificate chain"
# sehingga pengiriman Telegram kandas padahal internetnya sehat.
# Ditangani berurutan:
#   1. kirim dengan pemeriksaan sertifikat normal (termasuk toko
#      sertifikat Windows); file CA_SERTIFIKAT.pem di folder program
#      (mis. sertifikat kantor dari IT) ikut dipercaya bila ada
#   2. bila yang menolak memang sertifikatnya: kirim ulang sekali tanpa
#      pemeriksaan sertifikat (dicatat di log; koneksi tetap terenkripsi
#      HTTPS, hanya keaslian sertifikatnya tak bisa diperiksa)
# Keadaan "jaringan ini memaksa sertifikat sendiri" diingat selama
# program jalan, jadi hanya percobaan pertama yang dua kali.
CA_FILE = os.path.join(BASE_DIR, "CA_SERTIFIKAT.pem")
_SSL_SANTAI = False          # True = jaringan ini menyisipkan sertifikat


def _ssl_context():
    """Context SSL yang dipakai semua koneksi https program ini.

    Dipasang ke ssl._create_default_https_context (titik yang dibaca
    urllib setiap kali membangun koneksi https) sehingga pengiriman
    Telegram, pendengaran bot, pembaruan otomatis, dan unduhan file
    semuanya memakai pengaturan yang sama.
    """
    if _SSL_SANTAI:
        return ssl._create_unverified_context()
    ctx = ssl.create_default_context()
    if os.path.isfile(CA_FILE):
        try:
            ctx.load_verify_locations(cafile=CA_FILE)
        except (OSError, ssl.SSLError):
            pass                  # isinya bukan sertifikat yang bisa dibaca
    return ctx


def _ssl_pakai_santai():
    """Catat: jaringan ini menyisipkan sertifikat sendiri (lihat atas)."""
    global _SSL_SANTAI
    if _SSL_SANTAI:
        return
    _SSL_SANTAI = True
    urllib.request._opener = None    # opener lama (masih memeriksa) dibuang
    log("[!] Sertifikat SSL jaringan ini tidak dikenal (biasanya kantor,")
    log("    sekolah, hotspot, atau antivirus menyisipkan sertifikatnya")
    log("    sendiri). Program melanjutkan tanpa pemeriksaan sertifikat")
    log("    supaya pengiriman tetap jalan; koneksi tetap terenkripsi")
    log("    (HTTPS). Bila ini PC kantor: minta sertifikat akarnya pada")
    log("    IT, simpan sebagai CA_SERTIFIKAT.pem di folder program, lalu")
    log("    jalankan ulang - pemeriksaan sertifikat jalan penuh lagi.")


def _ssl_gagal_sertifikat(pesan):
    """Apakah kegagalan ini karena sertifikat SSL tidak bisa diperiksa?"""
    return ("CERTIFICATE_VERIFY_FAILED" in pesan
            or "certificate verify failed" in pesan.lower())


def unduh_url(url, tujuan, reporthook=None):
    """Unduh file ke jalur tujuan (pengganti urlretrieve; v1.9).

    Bila sertifikat SSL jaringan ini tidak bisa diperiksa, unduhan
    diulang sekali tanpa pemeriksaan sertifikat supaya file tetap
    terunduh.
    """
    for ulang in (False, True):
        try:
            urllib.request.urlretrieve(url, tujuan, reporthook=reporthook)
            return
        except Exception as e:
            if ulang or not _ssl_gagal_sertifikat(str(e)):
                raise
            _ssl_pakai_santai()


ssl._create_default_https_context = _ssl_context


def local_ip():
    """Cari IP lokal PC (tanpa benar-benar mengirim paket).

    v1.7.1: cara utama (socket ke 8.8.8.8) butuh rute internet yang
    sudah siap. Di PC yang internetnya lama terhubungnya, IP lokal
    sebenarnya sudah ada sejak Wi-Fi/LAN tersambung - jadi bila cara
    utama gagal, ambil dari daftar kartu jaringan (Wi-Fi/LAN) supaya
    dashboard tetap bisa dibuka dari HP satu Wi-Fi.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and ip != "127.0.0.1":
            return ip
    except Exception:
        pass
    try:
        for alamat in psutil.net_if_addrs().values():
            for a in alamat:
                if (a.family == socket.AF_INET and a.address != "127.0.0.1"
                        and not a.address.startswith("169.254.")):
                    return a.address
    except Exception:
        pass
    return "127.0.0.1"


def write_address_file(ip):
    """Tulis alamat terbaru ke alamat_ip.txt di folder program."""
    baris = [
        "Diperbarui    : " + time.strftime("%Y-%m-%d %H:%M:%S"),
        "IP Lokal      : " + (ip if ip != "127.0.0.1" else "tidak terhubung ke jaringan"),
        "Satu Wi-Fi    : " + ("http://%s:%d" % (ip, PORT) if ip != "127.0.0.1" else "-"),
        "Dari internet : " + (TUNNEL_URL or "belum tersedia / tidak aktif"),
        "Telegram      : " + telegram_status(),   # v1.8: keadaan sebenarnya
    ]
    with open(ADDR_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")


def save_qr(url):
    try:
        import qrcode
        qrcode.make(url).save(QR_FILE)
    except Exception:
        pass    # modul qrcode opsional


def ps_run(cmd, timeout=4.0):
    """Jalankan PowerShell, kembalikan stdout atau None (khusus Windows)."""
    if not IS_WINDOWS:
        return None
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive",
             "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0 and r.stdout and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return None


def ps_json(cmd, timeout=4.0):
    """Jalankan PowerShell dengan keluaran JSON, kembalikan list/None."""
    out = ps_run(cmd + " | ConvertTo-Json -Compress", timeout)
    if not out:
        return None
    try:
        data = json.loads(out)
    except Exception:
        return None
    if isinstance(data, dict):
        data = [data]
    return data or None


# ==================================================================
#  TELEGRAM - kirim alamat PC ke bot Telegram Anda
# ==================================================================

def tag_nama():
    """v1.14.2: nama PC ini untuk disebut di setiap pesan Telegram.

    Bila beberapa PC memakai bot yang sama, tiap pesan harus jelas
    PC mana yang berkabar - dulu sebagian pesan hanya menulis "PC".
    """
    return (platform.node() or "PC").strip()[:30] or "PC"


TEMPLATE_TELEGRAM = """\
# CekPC - pengaturan notifikasi Telegram
# --------------------------------------
# token   : token bot Anda dari @BotFather
# chat_id : angka ID Anda (cara mencarinya ada di PANDUAN.txt)
# Isi keduanya lalu simpan file ini. Program mengirim alamat PC
# ke Telegram setiap dinyalakan dan setiap alamat berubah.
token=
chat_id=
"""


def _baca_config(path):
    """Baca file config "kunci=nilai" apa pun format simpanannya.

    v1.8: Notepad bisa menyimpan file sebagai "UTF-8 with BOM" atau
    "Unicode" (UTF-16). Dulu file begini dibaca sebagai sampah sehingga
    token & chat_id tidak ketemu - bot Telegram diam total tanpa pesan
    apa pun, tanpa jejak error. Sekarang BOM UTF-8/UTF-16/UTF-32
    dikenali dan isinya terbaca benar.
    """
    try:
        with open(path, "rb") as f:
            mentah = f.read()
    except OSError:
        return {}
    if mentah.startswith(b"\xef\xbb\xbf"):          # UTF-8 with BOM
        teks = mentah[3:].decode("utf-8", "replace")
    elif mentah.startswith(b"\xff\xfe\xff\xfe") or mentah.startswith(b"\xff\xfe\x00\x00"):
        teks = mentah[4:].decode("utf-16-le", "replace")   # UTF-32 LE (jarang)
    elif mentah.startswith(b"\xff\xfe"):            # UTF-16 LE ("Unicode")
        teks = mentah[2:].decode("utf-16-le", "replace")
    elif mentah.startswith(b"\xfe\xff"):            # UTF-16 BE
        teks = mentah[2:].decode("utf-16-be", "replace")
    elif mentah.startswith(b"\x00\x00\xfe\xff"):
        teks = mentah[4:].decode("utf-32-be", "replace")
    else:
        try:
            teks = mentah.decode("utf-8")
        except UnicodeDecodeError:
            teks = mentah.decode("latin-1", "replace")     # ANSI
    hasil = {}
    for line in teks.splitlines():
        line = line.strip().lstrip("\ufeff")
        if not line or line.startswith("#") or "=" not in line:
            continue
        kunci, _, nilai = line.partition("=")
        hasil[kunci.strip().lower()] = nilai.strip()
    return hasil


def baca_config_telegram():
    """Baca config_telegram.txt; buatkan contoh bila belum ada."""
    if not os.path.isfile(TELEGRAM_FILE):
        try:
            with open(TELEGRAM_FILE, "w", encoding="utf-8") as f:
                f.write(TEMPLATE_TELEGRAM)
        except OSError:
            pass
        return {}
    return _baca_config(TELEGRAM_FILE)


def gabung_telegram(args=None):
    """Pengaturan Telegram: argumen baris perintah menimpa config file."""
    cfg = baca_config_telegram()
    token = (getattr(args, "telegram_token", None) or "").strip() or cfg.get("token", "")
    chat = (getattr(args, "telegram_chat_id", None) or "").strip() or cfg.get("chat_id", "")
    return token, chat


TEMPLATE_GITHUB = """\
# CekPC - pengaturan pembaruan dari repo GitHub privat
# ----------------------------------------------------
# Repo utama program (gall54p-web/Qw) bersifat privat. Supaya
# pembaruan otomatis bisa membacanya, isi token di bawah ini.
#
# Cara membuat token (gratis, sekali saja):
#   1. Masuk GitHub -> klik foto profil -> Settings
#   2. Paling bawah: Developer settings -> Personal access tokens
#      -> Fine-grained tokens -> Generate new token
#   3. Repository access : Only select repositories -> gall54p-web/Qw
#      Permissions       : Contents -> Read-only
#   4. Salin token (berawalan ghp_) ke barisan di bawah, lalu simpan.
#
# Token hanya dikirim ke github.com, tidak ke pihak lain, dan tidak
# pernah ikut terunggah ke repo. Bila dikosongkan, pembaruan otomatis
# memakai repo cadangan publik gall54p-web/CPU.
token=
"""


def baca_config_github():
    """Baca config_github.txt; buatkan contoh bila belum ada (v1.5)."""
    if not os.path.isfile(GITHUB_FILE):
        try:
            with open(GITHUB_FILE, "w", encoding="utf-8") as f:
                f.write(TEMPLATE_GITHUB)
        except OSError:
            pass
        return {}
    hasil = {}
    token = _baca_config(GITHUB_FILE).get("token", "")
    if token:
        hasil["token"] = token
    return hasil


def kirim_telegram(teks):
    """Kirim pesan ke chat Telegram yang terdaftar. True bila berhasil.

    v1.8: bila masih ada pengiriman yang sedang berjalan, percobaan ini
    langsung dilewati (False) - tidak pernah menumpuk dan tidak pernah
    membuat pemanggilnya menunggu lama.
    """
    ok = False
    if TG["on"]:
        if not TG["kunci"].acquire(blocking=False):
            return False            # masih ada yang sedang dikirim
        try:
            ok = _kirim_telegram(teks)
        finally:
            TG["kunci"].release()
    return ok


def _kirim_telegram(teks):
    """Pengiriman yang sebenarnya (dipanggil kirim_telegram, sudah terkunci).

    v1.9: jaringan yang menyisipkan sertifikat SSL sendiri (kantor,
    antivirus, hotspot) dulu membuat pengiriman kandas di pesan Python
    "CERTIFICATE_VERIFY_FAILED" - kini otomatis dicoba ulang tanpa
    pemeriksaan sertifikat supaya pesan tetap sampai.
    """
    data = urlencode({"chat_id": TG["chat"], "text": teks[:4000]}).encode("utf-8")
    err = ""
    for ulang in (False, True):     # ulang=True: tanpa pemeriksaan sertifikat
        langsung = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        sistem = urllib.request.build_opener()      # ikut proxy Windows bila ada
        daftar = ([sistem, langsung] if TG["pakai_proxy"] else [langsung, sistem])
        for buka in daftar:
            try:
                req = urllib.request.Request(TELEGRAM_API % (TG["token"], "sendMessage"),
                                             data=data)
                with buka.open(req, timeout=12) as r:
                    hasil = json.loads(r.read().decode("utf-8"))
                if hasil.get("ok"):
                    # v1.8: ingat jalur yang berhasil (proxy atau langsung)
                    TG["pakai_proxy"] = (buka is sistem)
                    TG["err"] = ""
                    TG["ok_time"] = time.time()
                    return True
                err = str(hasil.get("description") or "pesan ditolak Telegram")
            except Exception as e:
                err = str(e)
        if ulang or not _ssl_gagal_sertifikat(err):
            break                    # bukan soal sertifikat: ulang tak akan menolong
        _ssl_pakai_santai()          # jaringan paksa sertifikat sendiri: coba lagi
    TG["err"] = err[:160]
    if time.time() - TG["err_time"] > 300:   # catat error paling sering tiap 5 menit
        TG["err_time"] = time.time()
        log("[!] Gagal mengirim ke Telegram: %s" % err)
    return False


def pesan_alamat(ip):
    """Susun pesan alamat PC untuk Telegram."""
    baris = ["[CekPC] " + tag_nama()]
    baris.append("IP lokal      : " + ip)
    if ip != "127.0.0.1":
        baris.append("Satu Wi-Fi    : http://%s:%d" % (ip, PORT))
    baris.append("Dari internet : " + (TUNNEL_URL or "belum tersedia"))
    return "\n".join(baris)


def pesan_mulai(st, ip):
    """Pesan pertama saat program dinyalakan.

    v1.4: dikirim SEBELUM tunnel siap supaya sampai cepat - alamat
    internet dikirim lagi lewat telegram_alamat begitu tunnel siap.
    """
    baris = ["[CekPC] v%s aktif" % __version__]
    # v1.14.2: nama PC selalu tertulis - data monitor bisa saja masih
    # kosong saat pesan pertama ini dikirim (sebelum tick pertama)
    baris.append("PC            : %s" % (st.get("hostname") or tag_nama()))
    if st.get("os"):
        baris.append("Sistem        : %s" % st["os"])
    baris.append("IP lokal      : " + ip)
    if ip != "127.0.0.1":
        baris.append("Satu Wi-Fi    : http://%s:%d" % (ip, PORT))
    if TUNNEL_URL:
        baris.append("Dari internet : " + TUNNEL_URL)
    else:
        baris.append("Dari internet : menyusul - dikirim lagi begitu siap")
    return "\n".join(baris)


def telegram_alamat(ip):
    """Catat alamat yang harus sampai ke Telegram (dikirim telegram_loop)."""
    TG["kirim_ip"], TG["kirim_key"] = ip, (ip, TUNNEL_URL)


def muat_ulang_telegram():
    """v1.8: baca ulang config_telegram.txt begitu isinya berubah.

    Dulu token/chat_id hanya dibaca sekali saat program menyala - bila
    diisi setelah program jalan, bot tetap diam sampai program di-
    restart. Sekarang perubahan langsung aktif tanpa restart.
    """
    global TG_MTIME
    if TG["dari_cli"]:
        return                      # token dari baris perintah menang selamanya
    try:
        m = os.stat(TELEGRAM_FILE).st_mtime
    except OSError:
        return
    if m == TG_MTIME:
        return
    TG_MTIME = m
    cfg = baca_config_telegram()
    token, chat = cfg.get("token", ""), cfg.get("chat_id", "")
    if not (token and chat):
        if TG["on"]:
            TG["on"] = False
            log("[i] Notifikasi Telegram dimatikan (config_telegram.txt dikosongkan).")
        return
    if TG["on"] and (token, chat) == (TG["token"], TG["chat"]):
        return                      # isinya tidak berubah
    if not TG["on"]:
        log("[ok] config_telegram.txt terbaca - notifikasi Telegram aktif (chat %s)." % chat)
    else:
        log("[ok] Pengaturan Telegram diperbarui (chat %s)." % chat)
    TG.update(token=token, chat=chat, on=True, siap=True, last_key=None,
              mulai_terkirim=False, last_time=0.0, err="", ok_time=0.0)


def telegram_kirim_pesanan():
    """Kirim pesan Telegram yang belum sampai (dipanggil tiap 15 detik).

    v1.7.1: pesan yang gagal (internet belum siap) dicoba lagi tiap 30
    detik sampai terkirim. v1.8: berjalan di thread sendiri sehingga
    tidak pernah menghalangi dashboard/statistik.
    """
    if not (TG["on"] and TG["siap"]):
        return
    ip = TG["kirim_ip"] or local_ip()
    kunci = TG["kirim_key"] or (ip, TUNNEL_URL)
    if not TG["mulai_terkirim"]:
        # pesan pertama "program aktif" (alamat lokal sudah termasuk)
        if time.time() - TG["last_time"] < 30:
            return
        if kirim_telegram(pesan_mulai((MONITOR and MONITOR.state) or {}, ip)):
            TG["mulai_terkirim"] = True
            TG["last_key"] = kunci      # alamat di pesan itu sudah cukup
        TG["last_time"] = time.time()
        return
    if kunci != TG["last_key"]:         # alamat berubah -> kabari lagi
        if time.time() - TG["last_time"] < 30:
            return
        # v1.14.4: bila yang baru hanyalah alamat internet (tunnel baru
        # saja siap / berganti), kirim kabar SINGKAT saja - IP lokal &
        # Wi-Fi sudah dibawa pesan sebelumnya, tidak ditulis dua kali.
        lama = TG["last_key"]
        if lama and lama[0] == ip and TUNNEL_URL and lama[1] != TUNNEL_URL:
            pesan = "[CekPC] %s - alamat internet siap:\n%s" \
                % (tag_nama(), TUNNEL_URL)
        else:
            pesan = pesan_alamat(ip)
        if kirim_telegram(pesan):
            TG["last_key"] = kunci      # terkirim: tidak perlu dikirim lagi
        TG["last_time"] = time.time()


def telegram_siaga_kesehatan():
    """v1.12: kabari bot bila ada komponen PC yang KRITIS.

    Untuk PC yang menyala 24 jam: disk yang mulai rusak, suhu yang
    menahun, atau jaringan yang putus langsung dikirim ke Telegram.
    Selama masih kritis, pengingat diulang paling cepat 1 jam sekali
    (tidak membanjiri chat); saat semua komponen pulih, kabar
    "kembali sehat" dikirim sekali.
    """
    if MONITOR is None:
        return
    kh = MONITOR.kesehatan or {}
    if not kh.get("komponen"):
        return
    kritis = [k for k in kh["komponen"] if k["status"] == "crit"]
    if kritis:
        if time.time() - TG["sehat_t"] < SEHAT_SEMBUH_JEDA:
            return
        baris = ["[CekPC] KESEHATAN %s: KRITIS" % tag_nama()]
        for k in kritis[:6]:
            teks_k = k["teks"]
            if k["nama"] == "Suhu":   # v1.12.1: suhu diberi tanda merah
                teks_k = SUHU_EMOJI["crit"] + " " + teks_k
            baris.append("  - %s: %s (%s)" % (k["nama"], teks_k,
                                              k["catatan"] or "-"))
        baris.append("Segera periksa PC ini.")
        if kirim_telegram("\n".join(baris)):
            TG["sehat_t"] = time.time()
            TG["sehat_pulih"] = False
    elif (kh.get("status") == "ok" and TG["sehat_t"]
          and not TG["sehat_pulih"]):
        if kirim_telegram("[CekPC] Kesehatan %s kembali SEHAT." % tag_nama()):
            TG["sehat_pulih"] = True


def telegram_loop():
    """Thread pengirim Telegram: muat ulang config + kirim sampai terkirim."""
    while True:
        try:
            muat_ulang_telegram()
            telegram_kirim_pesanan()
            telegram_siaga_kesehatan()          # v1.12: siaga komponen kritis
            if MONITOR is not None:
                MONITOR.laporan_harian()
                MONITOR.setuju_poll()   # v1.14.3: jawaban YA/TIDAK izin menutup
        except Exception:
            pass
        time.sleep(15)


def telegram_status():
    """Ringkasan keadaan Telegram untuk dashboard & alamat_ip.txt (v1.8)."""
    if not TG["on"]:
        return "nonaktif - isi token & chat_id di config_telegram.txt"
    if TG["err"]:
        return "aktif - gagal kirim: " + TG["err"]
    if TG["ok_time"]:
        return "aktif - terkirim (chat %s)" % TG["chat"]
    return "aktif - pesan pertama sedang dicoba..."


def telegram_test():
    """Kirim pesan percobaan; untuk memeriksa token dan chat_id."""
    if not TG["on"]:
        log("[X] Token / chat_id Telegram belum terisi.")
        log("    Isi file berikut ini: " + TELEGRAM_FILE)
        log("    Cara lengkap ada di PANDUAN.txt, bagian TELEGRAM.")
        return 1
    log("[i] Mengirim pesan percobaan ke chat %s ..." % TG["chat"])
    if kirim_telegram("[CekPC] Percobaan kirim dari %s berhasil.\n"
                      "Program siap mengirim alamat PC ke sini."
                      % tag_nama()):
        log("[ok] Terkirim. Cek aplikasi Telegram Anda.")
        return 0
    log("[X] Gagal terkirim." + (" Sebab: %s." % TG["err"] if TG["err"] else ""))
    log("    Periksa token, chat_id, dan koneksi internet, lalu jalankan lagi:")
    log("    python cek_pc.py --telegram-test")
    return 1


def telegram_dengar(token):
    """Tunggu pesan masuk ke bot lalu tampilkan chat_id pengirimnya.

    v1.9: jaringan yang menyisipkan sertifikat SSL sendiri tidak lagi
    menghentikan pendengaran ini (dicoba lagi tanpa pemeriksaan
    sertifikat).
    """
    log("[i] Sekarang kirim pesan apa saja ke bot Anda dari Telegram,")
    log("    misal tulis: halo")
    log("    (tekan Ctrl+C untuk berhenti)")
    offset = 0
    while True:
        try:
            data = urlencode({"offset": offset, "timeout": 25}).encode("utf-8")
            req = urllib.request.Request(TELEGRAM_API % (token, "getUpdates"), data=data)
            # dibangun tiap putaran: context SSL ikut mode terbaru (v1.9)
            buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
            with buka(req, timeout=35) as r:
                hasil = json.loads(r.read().decode("utf-8"))
            for u in hasil.get("result") or []:
                offset = max(offset, u["update_id"] + 1)
                m = u.get("message") or u.get("channel_post") or {}
                chat = m.get("chat") or {}
                if chat.get("id"):
                    log("")
                    log("[ok] Pesan diterima dari %s" % (
                        chat.get("first_name") or chat.get("title")
                        or chat.get("username") or "-"))
                    log("    chat_id Anda : %s" % chat["id"])
                    log("    Tulis angka itu pada baris chat_id di config_telegram.txt")
                    return 0
        except KeyboardInterrupt:
            log("")
            log("[i] Dihentikan.")
            return 0
        except Exception as e:
            if _ssl_gagal_sertifikat(str(e)):
                _ssl_pakai_santai()      # coba lagi dengan context SSL terbaru
            elif getattr(e, "code", None) == 409:
                # bot yang sama sedang didengarkan proses lain (mis. perintah
                # --telegram-dengar yang masih berjalan di PC lain/layar lain)
                log("")
                log("[X] Bot ini sedang didengarkan proses lain (mis. perintah")
                log("    --telegram-dengar yang masih berjalan). Hentikan proses")
                log("    itu dulu, lalu jalankan perintah ini lagi.")
                return 1
            else:
                log("[!] %s (mencoba lagi)" % e)
                time.sleep(5)


# ==================================================================
#  PEMBARUAN OTOMATIS DARI GITHUB
# ==================================================================

def url_file(nama, segarkan=False):
    """Alamat file: repo utama (privat) dulu, lalu repo cadangan (publik).

    v1.12.2: segarkan=True menambah penanda unik pada alamat CDN -
    cache CDN per berkas bisa basi (satu berkas segar, berkas lain
    masih versi lama), itulah asal pasangan berkas tidak seumur.
    v1.14.1: ditambah sumber CDN jsdelivr untuk repo UTAMA - PC yang
    jaringannya hanya bisa mencapai jsdelivr (raw GitHub diblokir
    kantor/ISP) tetap melihat versi terbaru. Sumber repo cadangan
    diletakkan paling akhir karena isi repo itu bisa tertinggal
    versinya, jadi hanya dipakai bila semua di atasnya gagal.
    """
    alamat = [
        "https://raw.githubusercontent.com/%s/%s/%s/%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://raw.githubusercontent.com/%s/%s/%s/%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama),
        ]
    alamat += [
        "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"
        % (REPO_OWNER, REPO_NAME, REPO_BRANCH, nama,
           "?segarkan=%d" % int(time.time()) if segarkan else ""),
    ]
    if REPO_CADANGAN:
        alamat += [
            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s%s"
            % (REPO_OWNER, REPO_CADANGAN, REPO_BRANCH, nama,
               "?segarkan=%d" % int(time.time()) if segarkan else ""),
        ]
    return alamat


def ambil_teks(url, timeout=15.0):
    headers = {"User-Agent": "CekPC/" + __version__}
    # v1.5: token hanya untuk github.com - tidak dikirim ke layanan lain
    if GH["token"] and "githubusercontent.com" in url:
        headers["Authorization"] = "Bearer " + GH["token"]
    for ulang in (False, True):    # ulang=True: tanpa pemeriksaan sertifikat
        req = urllib.request.Request(url, headers=headers)
        try:
            buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
            with buka(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            if isinstance(e, urllib.error.HTTPError) or ulang \
                    or not _ssl_gagal_sertifikat(str(e)):
                raise               # 401/404/bukan soal sertifikat: memang gagal
            _ssl_pakai_santai()     # jaringan paksa sertifikat sendiri: ulang


# alamat terakhir yang berhasil dibaca (dipakai --cek-github sebagai info)
_sumber_terakhir = None
_hint_privat_sudah = False


def _hint_repo_privat():
    """Ingatkan sekali bahwa repo utama privat dan belum ada token (v1.5)."""
    global _hint_privat_sudah
    if _hint_privat_sudah:
        return
    _hint_privat_sudah = True
    log("[i] Repo utama github.com/%s/%s tidak terbaca (privat, token belum diisi)."
        % (REPO_OWNER, REPO_NAME))
    log("    Isi token di config_github.txt agar pembaruan diambil dari repo")
    log("    privat itu - langkahnya ada di PANDUAN.txt bagian REPO PRIVAT.")
    log("    Sementara ini pembaruan memakai repo cadangan github.com/%s/%s."
        % (REPO_OWNER, REPO_CADANGAN))


def ambil_dari_repo(nama, timeout=15.0, segarkan=False):
    """Baca file dari repo utama; bila gagal, dari repo cadangan.

    v1.14.1: segarkan=True kini juga membebaskan alamat raw GitHub dari
    singgahan CDN-nya (raw juga menyimpan salinan +-5 menit, dan di
    sebagian jaringan bisa jauh lebih lama) - dipakai khusus untuk
    PEMERIKSAAN VERSI supaya version.txt yang baru terbit langsung
    terlihat, bukan menunggu singgahan basi.
    """
    global _sumber_terakhir
    for url in url_file(nama, segarkan):
        if segarkan and "?" not in url:
            url += "?segarkan=%d" % int(time.time())
        try:
            isi = ambil_teks(url, timeout)
        except urllib.error.HTTPError as e:
            if (e.code in (401, 403, 404) and not GH["token"]
                    and ("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in url):
                _hint_repo_privat()     # kemungkinan besar privat tanpa token
            continue
        except Exception:
            continue
        _sumber_terakhir = url.split("?")[0]
        return isi
    return None


def versi_tuple(v):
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
    return m.group(1).strip() if m else ""


def cek_versi_baru():
    """Baca version.txt di repo; kembalikan nomor versi baru (teks) atau None.

    v1.14.1: selalu minta salinan SEGAR (penanda unik pada alamat).
    Singgahan CDN pernah membuat versi baru yang sudah terbit di repo
    tidak terlihat oleh PC berjam-jam - inilah penyebab "pembaruan
    tidak terdeteksi padahal sudah ada versi baru".
    """
    isi = ambil_dari_repo("version.txt", segarkan=True)
    if not isi:
        return None
    v = isi.strip()
    return v if versi_tuple(v) > versi_tuple(__version__) else None


def terapkan_pembaruan(v_baru):
    """Unduh cek_pc.py & cek_pc_b.py terbaru dari repo lalu ganti berkas ini.

    v1.10: isi program dibagi dua berkas agar unduhan pembaruan tetap
    kecil dan andal. Keduanya diunduh dan diperiksa lebih dulu; tidak
    ada yang dipasang bila salah satu gagal, supaya pasangan berkas
    tidak pernah tidak cocok.
    """
    # v1.14.1: salinan segar juga untuk berkas programnya - version.txt
    # yang segar bisa lebih baru daripada cek_pc.py yang masih tersimpan
    # di singgahan CDN (5 menit), dan itu membuat pembaruan dibatalkan
    # dengan pesan "bukan versi lebih baru" padahal versinya sudah ada.
    kode = ambil_dari_repo("cek_pc.py", timeout=60.0, segarkan=True)
    if not kode:
        log("[X] Gagal mengunduh cek_pc.py dari GitHub.")
        return False
    kode_b = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=True)
    if not kode_b:
        log("[X] Gagal mengunduh cek_pc_b.py dari GitHub.")
        return False
    if _sumber_terakhir:
        log("[i] Sumber unduhan: " + _sumber_terakhir)
    try:
        compile(kode, "cek_pc.py", "exec")        # pastikan tidak rusak
        compile(kode_b, "cek_pc_b.py", "exec")
    except SyntaxError as e:
        log("[X] File di repo tidak valid (%s). Pembaruan dibatalkan." % e)
        return False
    m = re.search(r'^__version__\s*=\s*["\']([^"\']+)', kode, re.M)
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
    skrip = os.path.abspath(__file__)
    skrip_b = os.path.join(BASE_DIR, "cek_pc_b.py")
    try:
        shutil.copy2(skrip, skrip + ".lama")          # cadangan versi lama
        if os.path.isfile(skrip_b):
            shutil.copy2(skrip_b, skrip_b + ".lama")
    except OSError:
        pass
    try:
        with open(skrip + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode)
        with open(skrip_b + ".baru", "w", encoding="utf-8", newline="") as f:
            f.write(kode_b)
        os.replace(skrip + ".baru", skrip)
        os.replace(skrip_b + ".baru", skrip_b)
    except OSError as e:
        log("[X] Gagal menulis file baru: %s" % e)
        return False
    log("[ok] cek_pc.py & cek_pc_b.py diperbarui: v%s -> v%s (cadangan: *.lama)"
        % (__version__, v_baru))
    return True


def mulai_ulang_otomatis():
    """Jalankan instance baru (file sudah diperbarui), lalu matikan yang ini."""
    global TUNNEL_PROC
    log("[i] Menjalankan ulang program dengan versi baru...")
    try:
        if TUNNEL_PROC:
            TUNNEL_PROC.kill()         # instance baru membuat tunnel sendiri
    except Exception:
        pass
    argumen = [a for a in sys.argv[1:] if a != "--menunggu-restart"]
    cmd = [sys.executable, os.path.abspath(__file__)] + argumen + ["--menunggu-restart"]
    opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
            else {"start_new_session": True})
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, **opsi)
    except OSError as e:
        log("[!] Gagal menjalankan ulang: %s" % e)
        log("    Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
        return
    os._exit(0)


def simpan_args(port_berlaku=None):
    """Ingat argumen awal agar instance latar belakang bisa dinyalakan ulang.

    v1.6: bila port dipindah otomatis karena sibuk, yang disimpan adalah
    port yang benar-benar dipakai - supaya nyalakan ulang tetap konsisten.
    """
    a = [x for x in sys.argv[1:] if x != "--menunggu-restart"]
    if port_berlaku is not None:
        for i, x in enumerate(a):
            if x == "--port" and i + 1 < len(a):
                a[i + 1] = str(port_berlaku)
            elif x.startswith("--port="):
                a[i] = "--port=" + str(port_berlaku)
        if "--port" not in a and not any(x.startswith("--port=") for x in a):
            a += ["--port", str(port_berlaku)]
    try:
        with open(ARGS_FILE, "w", encoding="utf-8") as f:
            json.dump(a, f)
    except OSError:
        pass


def baca_args_tersimpan():
    try:
        with open(ARGS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else None
    except (OSError, ValueError):
        return None


def nyalakan_latar_belakang(argumen):
    """Nyalakan instance server tanpa jendela dengan argumen yang diberikan."""
    cmd = [sys.executable, os.path.abspath(__file__)] + list(argumen) + ["--menunggu-restart"]
    opsi = ({"creationflags": subprocess.CREATE_NO_WINDOW} if IS_WINDOWS
            else {"start_new_session": True})
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        subprocess.Popen(cmd, cwd=BASE_DIR, stdin=subprocess.DEVNULL,
                         stdout=f, stderr=subprocess.STDOUT, **opsi)


_sudah_dipasang = None


def update_loop():
    """Cek pembaruan secara berkala; pasang dan jalankan ulang bila ada."""
    global _sudah_dipasang
    time.sleep(UPDATE_DELAY)
    while True:
        try:
            v = cek_versi_baru()
            if v and v != _sudah_dipasang:
                log("[i] Versi baru di GitHub: v%s. Memasang..." % v)
                kirim_telegram("[CekPC] %s: memasang pembaruan v%s dari GitHub..."
                               % (tag_nama(), v))
                if terapkan_pembaruan(v):
                    _sudah_dipasang = v
                    if LATAR:
                        mulai_ulang_otomatis()
                        return
                    log("[i] Versi baru sudah terpasang. Jalankan ulang program")
                    log("    (atau MULAI_CEK_PC.bat) untuk memakainya.")
        except Exception as e:
            log("[!] Pemeriksaan pembaruan gagal: %s" % e)
        time.sleep(UPDATE_INTERVAL)


def cek_github():
    """python cek_pc.py --cek-github : periksa hubungan ke repo pembaruan (v1.5)."""
    log("[i] Memeriksa hubungan ke GitHub...")
    log("[i] Repo utama    : github.com/%s/%s (%s)"
        % (REPO_OWNER, REPO_NAME,
           "token terpasang" if GH["token"] else "TANPA token"))
    log("[i] Repo cadangan : github.com/%s/%s (publik)"
        % (REPO_OWNER, REPO_CADANGAN))
    isi = ambil_dari_repo("version.txt", segarkan=True)   # v1.14.1: segar
    if not isi:
        log("[X] Belum ada repo yang terbaca. Periksa koneksi internet PC.")
        log("    Bila repo utama privat, isi token di config_github.txt")
        log("    (langkahnya ada di PANDUAN.txt bagian REPO PRIVAT).")
        return 1
    v = isi.strip() or "?"
    # v1.14.1: kenali juga sumber CDN jsdelivr repo utama ("Qw@") sebagai
    # "utama" - dulu hanya alamat raw ("Qw/") yang dihitung.
    utama = bool(_sumber_terakhir
                 and (("/%s/%s/" % (REPO_OWNER, REPO_NAME)) in _sumber_terakhir
                      or ("/%s@%s/" % (REPO_OWNER, REPO_NAME)) in _sumber_terakhir))
    log("[ok] Terbaca dari repo %s: versi terbaru v%s (di PC ini v%s)."
        % ("utama" if utama else "cadangan", v, __version__))
    if not utama and not GH["token"]:
        log("[i] Repo utama tidak terbaca karena privat dan token belum diisi.")
        log("    Agar pembaruan diambil dari repo privat, isi token di")
        log("    config_github.txt lalu jalankan lagi perintah ini.")
    if versi_tuple(v) > versi_tuple(__version__):
        log("[i] Ada versi baru. Pasang sekarang:  python cek_pc.py --update")
    else:
        log("[ok] Program sudah versi terbaru.")
    return 0


def jalankan_update_manual():
    """python cek_pc.py --update : periksa dan pasang pembaruan sekarang."""
    log("[i] Memeriksa pembaruan dari github.com/%s/%s (utama) ..."
        % (REPO_OWNER, REPO_NAME))
    v = cek_versi_baru()
    if v:
        log("[i] Versi baru ditemukan: v%s" % v)
        if not terapkan_pembaruan(v):
            return 1
    else:
        log("[ok] Program sudah versi terbaru (v%s)." % __version__)
        return 0
    if cari_instance():
        log("[i] Menyalakan ulang program yang berjalan di latar belakang...")
        stop_background()
        argumen = baca_args_tersimpan()
        if argumen:
            nyalakan_latar_belakang(argumen)
            log("[ok] Selesai. Versi baru sudah berjalan.")
        else:
            log("[i] Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
    else:
        log("[i] Jalankan MULAI_CEK_PC.bat untuk memakai versi baru.")
    return 0


# ==================================================================
#  SUHU - LibreHardwareMonitor (web server lokal)
# ==================================================================

def suhu_dari_lhm(data):
    """Ambil sensor suhu dari isi data.json milik LibreHardwareMonitor."""
    hasil = []

    def telusuri(node, hw, urutan):
        if "HardwareId" in node:
            hw = node.get("Text") or ""
            hid = node["HardwareId"]
            urutan = 0 if "cpu" in hid else (1 if "gpu" in hid else 2)
        nama = node.get("Text") or "Suhu"
        # batas/ambang suhu bukan suhu yang sedang terukur
        bukan_suhu = ("Limit", "Resolution", "Warning", "Critical", "Distance")
        if node.get("Type") == "Temperature" and not any(k in nama for k in bukan_suhu):
            # RawValue selalu Celsius; desimalnya bisa koma (Windows bahasa Indonesia)
            m = re.search(r"-?\d+(?:[.,]\d+)?", node.get("RawValue") or node.get("Value") or "")
            v = float(m.group(0).replace(",", ".")) if m else 0.0
            if 0 < v < 125:     # sensor yang tidak tersambung melapor 0 / 127 / minus
                if nama.startswith(("Temperature", "Composite")):   # nama terlalu umum
                    nama = "%s %s" % (hw[:20], nama.replace("Temperature", "").strip())
                hasil.append((urutan, {"label": nama.strip()[:24], "value": round(v, 1)}))
        for anak in node.get("Children") or []:
            telusuri(anak, hw, urutan)

    telusuri(data, "", 2)
    hasil.sort(key=lambda x: x[0])      # CPU dulu, lalu GPU, lalu lainnya
    return [item for _, item in hasil]


def baca_suhu_lhm():
    """Baca suhu dari LibreHardwareMonitor; kembalikan (daftar, alasan).

    v1.7: alasan menjelaskan mengapa daftar bisa kosong, supaya kotak
    Suhu di dashboard bisa menampilkan masalah yang sebenarnya:
      "mati"  - LibreHardwareMonitor / web servernya tidak merespons
      "sandi" - kata sandi tidak cocok (LHM perlu dinyalakan ulang)
      "kosong" - terbaca tapi belum ada satu pun sensor suhu
    """
    try:
        atur = {e.get("key"): e.get("value") for e in ET.parse(LHM_CONFIG).getroot().iter("add")}
    except (OSError, ET.ParseError):
        atur = {}
    req = urllib.request.Request(
        "http://127.0.0.1:%s/data.json" % (atur.get("listenerPort") or LHM_PORT))
    if atur.get("authenticationEnabled") == "true":
        # LHM 0.9.6 menyimpan hash sandi di config dan membandingkannya
        # dengan hash sandi yang dikirim - jadi "sandi"-nya memang persis
        # nilai yang sedang tertulis di file config itu.
        kunci = "%s:%s" % (atur.get("authenticationUserName", ""),
                           atur.get("authenticationPassword", ""))
        req.add_header("Authorization",
                       "Basic " + base64.b64encode(kunci.encode("utf-8")).decode("ascii"))
    try:
        buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        with buka(req, timeout=5) as r:
            data = json.loads(r.read().decode("utf-8-sig"))
    except urllib.error.HTTPError as e:
        return [], ("sandi" if e.code == 401 else "mati")
    except (OSError, ValueError):
        return [], "mati"
    hasil = suhu_dari_lhm(data)
    return (hasil, "") if hasil else ([], "kosong")


def port_lhm():
    """Port web server LHM: LHM_PORT bila bebas (atau dipakai LHM sendiri).

    v1.8: bila port 8085 dipakai program lain, web server sensor tidak
    bisa menyala dan suhu mati diam-diam. Kini otomatis memakai port
    bebas berikutnya (8086, 8087, ...) - baca_suhu_lhm membaca port
    yang tertulis di config, jadi keduanya selalu cocok.
    """
    for port in range(LHM_PORT, LHM_PORT + 20):
        pemegang = pemegang_port(port)
        if pemegang is not None:
            milik = False
            try:
                if (pemegang.name() or "").lower() == "librehardwaremonitor.exe":
                    # v1.10: "LHM sendiri" hanya yang berjalan dari folder
                    # program ini. LHM dari folder lain (salinan lama / punya
                    # sendiri) tetap menahan portnya - instance baru kita
                    # harus memakai port lain, bukan menabraknya.
                    try:
                        milik = os.path.normcase(os.path.abspath(pemegang.exe())) == \
                            os.path.normcase(os.path.abspath(LHM_EXE))
                    except (psutil.Error, OSError, ValueError):
                        milik = False   # jalurnya tak bisa diperiksa: anggap punya orang
            except psutil.Error:
                pass
            if milik:
                return port            # dipakai LHM kita sendiri: bukan masalah
            continue                   # dipakai program/LHM lain: cari port lain
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", port))
            return port                # benar-benar bebas
        except OSError:
            pass                       # tertahan bekas koneksi lama
        finally:
            s.close()
    return LHM_PORT


def atur_lhm():
    """Nyalakan web server LHM (berkata sandi) dan mulai diam di system tray."""
    try:
        akar = ET.parse(LHM_CONFIG).getroot()
    except (OSError, ET.ParseError):
        akar = ET.Element("configuration")
    bagian = akar.find("appSettings")
    if bagian is None:
        bagian = ET.SubElement(akar, "appSettings")
    ada = {e.get("key"): e for e in bagian.findall("add")}
    lama = {kunci: e.get("value") for kunci, e in ada.items()}
    sandi = lama.get("authenticationPassword") if lama.get("authenticationUserName") == "cekpc" else ""
    for kunci, nilai in (
            ("runWebServerMenuItem", "true"),
            ("listenerPort", str(port_lhm())),
            ("authenticationEnabled", "true"),
            ("authenticationUserName", "cekpc"),
            ("authenticationPassword", sandi or secrets.token_hex(16)),
            ("startMinMenuItem", "true"),
            ("minTrayMenuItem", "true"),
            ("minCloseMenuItem", "true")):
        if kunci not in ada:
            ada[kunci] = ET.SubElement(bagian, "add", key=kunci)
        ada[kunci].set("value", nilai)
    # v1.10: folder config bisa belum ada (LHM yang berjalan berasal dari
    # folder lain; file sensor di folder ini belum diunduh) - dulu di sini
    # langsung crash FileNotFoundError.
    os.makedirs(os.path.dirname(LHM_CONFIG) or ".", exist_ok=True)
    ET.ElementTree(akar).write(LHM_CONFIG, encoding="utf-8", xml_declaration=True)


def unduh_lhm(hening=False):
    """Unduh LibreHardwareMonitor; hening=True tanpa mencetak kegagalan
    (dipakai untuk mencoba lagi diam-diam saat internet belum siap)."""
    if not hening:
        log("[i] Mengunduh LibreHardwareMonitor (gratis, sekali saja)...")
    arsip = LHM_DIR + ".zip"
    try:
        unduh_url(LHM_URL, arsip)          # v1.9: tahan sertifikat tak dikenal
        with open(arsip, "rb") as f:
            # file ini nanti dijalankan sebagai administrator: pastikan asli
            if hashlib.sha256(f.read()).hexdigest() != LHM_SHA256:
                raise ValueError("sidik jari (SHA-256) file tidak cocok")
        with zipfile.ZipFile(arsip) as z:
            z.extractall(LHM_DIR)
        return True
    except Exception as e:
        if not hening:
            log("[X] Gagal menyiapkan sensor suhu: %s" % e)
        return False
    finally:
        if os.path.isfile(arsip):
            os.remove(arsip)


def lhm_proses():
    """Proses LibreHardwareMonitor yang sedang berjalan (atau None)."""
    for p in psutil.process_iter(["name"]):
        try:
            if (p.info.get("name") or "").lower() == "librehardwaremonitor.exe":
                return p
        except Exception:
            continue
    return None


def lhm_berjalan():
    return lhm_proses() is not None


def dotnet_release():
    """Angka "Release" .NET Framework 4.x dari registry Windows, atau None.

    Dipakai untuk mengetahui lebih dulu apakah LibreHardwareMonitor 0.9.6
    (butuh .NET 4.7.2) bisa berjalan. Di Windows 10 lama yang belum pernah
    di-update, .NET yang terpasang masih lebih tua sehingga LHM gagal
    menyala diam-diam - inilah penyebab suhu mati yang paling umum.
    None berarti tidak terbaca: jangan menghalangi, biarkan LHM mencoba.

    v1.7.1: dibaca langsung dari registry lewat modul winreg - instan
    dan pasti terbaca. (v1.7 memakai PowerShell; pada Windows 10 yang
    baru menyala PowerShell sering sekali lambat, lebih dari batas
    waktu 4 detik, sehingga pemeriksaan ini sering tidak memberi
    jawaban dan penyebab suhu mati tidak ketahuan.)
    """
    if not IS_WINDOWS:
        return None
    try:
        import winreg
        k = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full",
            0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
        try:
            nilai, _ = winreg.QueryValueEx(k, "Release")
            return int(nilai)
        finally:
            k.Close()
    except (ImportError, OSError, ValueError, TypeError):
        pass
    # cadangan: cara lama lewat PowerShell (PC tanpa modul winreg)
    out = ps_run("(Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\NET Framework"
                 " Setup\\NDP\\v4\\Full' -Name Release -ErrorAction SilentlyContinue)"
                 ".Release", 4.0)
    try:
        return int(out.strip())
    except (AttributeError, ValueError, TypeError):
        return None


def _restart_lhm(proses):
    """Hentikan LibreHardwareMonitor yang salah atur, lalu nyalakan ulang.

    v1.8: LHM yang dinyalakan lewat jendela izin Windows berjalan sebagai
    administrator sehingga TIDAK BISA dihentikan dari program ini. Dulu
    begitu itu terjadi suhu mati sampai program di-restart. Sekarang
    pengaturan tetap diperbaiki dan LHM tetap dijalankan ulang (instance
    baru memakai pengaturan yang benar); bila perlu menutup yang lama,
    catatannya ada di kotak Suhu dashboard.
    """
    log("[i] Menyalakan ulang LibreHardwareMonitor dengan pengaturan yang benar...")
    berhenti = False
    try:
        proses.terminate()
        proses.wait(timeout=8)
        berhenti = True
    except Exception:
        try:
            proses.kill()
            proses.wait(timeout=8)
            berhenti = True
        except Exception:
            berhenti = False
    atur_lhm()
    if not berhenti:
        log("[!] LibreHardwareMonitor yang lama tidak bisa dihentikan otomatis")
        log("    (ia berjalan sebagai administrator). Bila suhu belum juga")
        log("    terbaca: klik panah di pojok kanan bawah layar, klik kanan")
        log("    ikon LibreHardwareMonitor, pilih Exit, lalu jalankan")
        log("    MULAI_CEK_PC.bat lagi.")
    log("[i] Klik YES pada jendela izin Windows bila muncul.")
    try:
        os.startfile(LHM_EXE)       # Windows akan meminta izin administrator
        return True
    except OSError as e:
        log("[!] Sensor suhu tidak dijalankan: %s" % e)
        return False


def _siapkan_berkas_lhm(otomatis):
    """v1.10: pastikan .NET cukup & file sensor sudah ada di folder program.

    Dipakai dua jalur setup_suhu: sebelum menyalakan sensor yang baru,
    maupun sebelum menjalankan ulang LHM yang sedang berjalan. (Dulu
    jalur kedua tidak memeriksa file sama sekali - bila LHM yang berjalan
    berasal dari folder lain, atur_lhm lalu menulis config ke folder yang
    belum ada dan program mati dengan FileNotFoundError.)
    """
    global SUHU_SEBAB, _DOTNET_SUDAH
    rel = dotnet_release()
    if rel is not None and rel < DOTNET_MIN:
        SUHU_SEBAB = "dotnet"
        if not _DOTNET_SUDAH:    # v1.8: pesan & halaman unduh cukup sekali
            _DOTNET_SUDAH = True
            log("[X] Sensor suhu butuh .NET Framework 4.7.2 atau lebih baru;")
            log("    yang terpasang di Windows ini lebih lama (Release=%s)." % rel)
            log("    Pasang gratis dari:")
            log("    " + DOTNET_HALAMAN)
            if not otomatis:     # jalankan manual: buka halamannya sekalian
                try:
                    os.startfile(DOTNET_HALAMAN)
                except OSError:
                    pass
            log("    (pilih \"Runtime\" lalu jalankan filenya), setelah itu")
            log("    jalankan MULAI_CEK_PC.bat lagi.")
        return False
    if not os.path.isfile(LHM_EXE) and not unduh_lhm(hening=otomatis):
        SUHU_SEBAB = "unduh"
        return False
    return True


def setup_suhu(otomatis=False, hanya_siapkan=False):
    """Pasang (sekali) dan jalankan LibreHardwareMonitor.

    v1.7: kini memeriksa dulu .NET Framework, dan bila LibreHardwareMonitor
    memang sudah berjalan ia tidak langsung menyerah - web servernya
    diperiksa dan bila perlu LHM dinyalakan ulang dengan pengaturan benar.
    v1.7.1: hanya_siapkan=True hanya memastikan file sensor siap
    (terunduh + teratur) TANPA menjalankannya - dipakai untuk mencoba
    unduhan berkali-kali saat internet PC baru menyala lama, tanpa
    memunculkan jendela izin Windows.
    v1.10: LHM yang berjalan bisa berasal dari folder lain (program
    dipindah / salinan sendiri) - filenya di folder ini disiapkan dulu
    sebelum restart, dan mode hanya_siapkan tidak lagi menganggap file
    "sudah ada" hanya karena ada LHM yang sedang berjalan.
    Kembalikan True bila sensor suhu berpeluang terbaca.
    """
    global SUHU_SEBAB
    if otomatis and not hanya_siapkan:
        log("[i] Suhu masih kosong - mencoba menyalakan sensor otomatis...")
    if not IS_WINDOWS:
        if not hanya_siapkan:
            log("[i] Langkah ini hanya untuk Windows.")
        return False
    proses = lhm_proses()
    if proses:
        hasil, alasan = baca_suhu_lhm()
        if hasil or alasan == "kosong":
            if not hanya_siapkan:
                log("[i] LibreHardwareMonitor sudah berjalan.")
            SUHU_SEBAB = "" if hasil else alasan
            return True
        if hanya_siapkan:
            # v1.10: LHM yang berjalan bisa berasal dari folder lain -
            # jangan anggap file di folder ini sudah ada (dulu mode ini
            # menganggap "sudah terpasang" sehingga unduhan ulang di
            # temp_loop tidak pernah berjalan).
            if os.path.isfile(LHM_EXE):
                return True
            if not _siapkan_berkas_lhm(otomatis):
                return False
            atur_lhm()
            SUHU_SEBAB = ""    # file siap; menyalakannya menyusul
            return True
        log("[i] LibreHardwareMonitor berjalan tapi suhu tidak terbaca (%s)." % alasan)
        if not _siapkan_berkas_lhm(otomatis):   # v1.10: siapkan file dulu
            return False
        if _restart_lhm(proses):
            SUHU_SEBAB = ""
            return True
        SUHU_SEBAB = "restart"  # v1.8: gagal total dijalankan ulang
        return False
    if not _siapkan_berkas_lhm(otomatis):
        return False
    atur_lhm()
    if hanya_siapkan:
        SUHU_SEBAB = ""     # file siap; menjalankannya menyusul (jendela izin)
        return True
    log("[i] Klik YES pada jendela izin Windows.")
    log("    Jika ditanya memasang PawnIO, klik OK (driver gratis pembaca suhu CPU).")
    try:
        os.startfile(LHM_EXE)       # Windows akan meminta izin administrator
        SUHU_SEBAB = ""
        return True
    except OSError as e:
        log("[!] Sensor suhu tidak dijalankan: %s" % e)
        SUHU_SEBAB = "start"
        return False


# ==================================================================
#  ANALISA 24 JAM - aplikasi apa yang paling memberatkan PC
# ==================================================================

def fmt_size(b):
    """Ukuran byte menjadi teks ringkas, mis. 1.5 KB / 2.0 GB."""
    b = float(b or 0)
    for satuan in ("B", "KB", "MB", "GB"):
        if b < 1024 or satuan == "GB":
            return ("%.0f %s" % (b, satuan)) if satuan == "B" \
                else ("%.1f %s" % (b, satuan))
        b /= 1024.0


def analisa_baru():
    """Struktur data analisa yang kosong."""
    return {"diperbarui": 0.0, "lapor_hari": "", "bucket": {}}


def analisa_buka():
    """Muat analisa_proses.json; mulai dari kosong bila rusak / tidak ada."""
    try:
        with open(ANALISA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("bucket"), dict):
            data.setdefault("diperbarui", 0.0)
            data.setdefault("lapor_hari", "")
            return data
    except (OSError, ValueError):
        pass
    return analisa_baru()


def analisa_catat(data, agregat, now):
    """Tambah satu sampel pemakaian (agregat per nama aplikasi)."""
    jam = int(now // 3600)                    # satu bucket per jam
    bucket = data["bucket"].setdefault(str(jam), {})
    for nama, d in agregat.items():
        cpu, mem = d["cpu"], d["mem"]
        b = bucket.get(nama)
        if b is None:
            bucket[nama] = [cpu, cpu, mem, mem, 1]     # jumlah, puncak, n
        else:
            b[0] += cpu
            b[1] = max(b[1], cpu)
            b[2] += mem
            b[3] = max(b[3], mem)
            b[4] += 1
    data["diperbarui"] = now


def analisa_bersihkan(data, now):
    """Buang bucket yang lebih tua dari jendela 24 jam."""
    batas = int((now - ANALISA_JENDELA) // 3600)
    for k in [k for k in data["bucket"] if int(k) < batas]:
        del data["bucket"][k]


def analisa_ringkas(data, now):
    """Ringkasan 24 jam: aplikasi terberat menurut CPU dan RAM."""
    jumlah = {}      # nama -> [cpu_jumlah, cpu_puncak, n_sampel]
    memori = {}      # nama -> [mem_jumlah, mem_puncak]
    aktif = {}       # nama -> berapa jam tercatat
    for bucket in data["bucket"].values():
        for nama, b in bucket.items():
            t = jumlah.setdefault(nama, [0.0, 0.0, 0])
            t[0] += b[0]; t[1] = max(t[1], b[1]); t[2] += b[4]
            m = memori.setdefault(nama, [0.0, 0])
            m[0] += b[2]; m[1] = max(m[1], b[3])
            aktif[nama] = aktif.get(nama, 0) + 1

    def rata_cpu(nama):
        t = jumlah[nama]
        return t[0] / t[2] if t[2] else 0.0

    def rata_mem(nama):
        n = jumlah[nama][2]
        return memori[nama][0] / n if n else 0.0

    cpu_top = sorted(jumlah, key=rata_cpu, reverse=True)[:10]
    mem_top = sorted(memori, key=rata_mem, reverse=True)[:10]
    return {
        "jam": len(data["bucket"]),
        "cpu": [{"name": n, "avg": round(rata_cpu(n), 1),
                 "puncak": round(jumlah[n][1], 1), "aktif": aktif[n]}
                for n in cpu_top],
        "ram": [{"name": n, "avg": round(rata_mem(n)),
                 "puncak": memori[n][1], "aktif": aktif[n]}
                for n in mem_top],
    }


def analisa_teks(ringkas, hostname, singkat=False):
    """Susun teks laporan 24 jam (untuk Telegram dan laporan_24jam.txt).

    v1.14.4: singkat=True dipakai laporan harian Telegram - hanya 3
    teratas per daftar tanpa rincian panjang, supaya pesan di HP tetap
    ringkas tapi jelas. Laporan di laporan_24jam.txt tetap lengkap.
    """
    if singkat:
        judul = "[CekPC] Laporan 24 jam - %s" % (hostname or "PC")
        if 0 < ringkas.get("jam", 0) < 24:
            judul += " (baru %d jam data)" % ringkas["jam"]
        baris = [judul, "", "Terberat CPU:"]
        if ringkas["cpu"]:
            for i, r in enumerate(ringkas["cpu"][:3], 1):
                baris.append("  %d. %s - rata %s%%, puncak %s%%"
                             % (i, r["name"], r["avg"], r["puncak"]))
        else:
            baris.append("  (data belum cukup)")
        baris.append("Terbanyak RAM:")
        if ringkas["ram"]:
            for i, r in enumerate(ringkas["ram"][:3], 1):
                baris.append("  %d. %s - rata %s, puncak %s"
                             % (i, r["name"], fmt_size(r["avg"]),
                                fmt_size(r["puncak"])))
        else:
            baris.append("  (data belum cukup)")
        return "\n".join(baris)
    baris = ["[CekPC] Laporan 24 jam - %s" % (hostname or "PC"),
             "data %d jam terakhir" % ringkas.get("jam", 0), "",
             "Paling memberatkan CPU:"]
    if ringkas["cpu"]:
        for i, r in enumerate(ringkas["cpu"][:5], 1):
            baris.append("  %d. %s - rata %s%%, puncak %s%% (%d jam aktif)"
                         % (i, r["name"], r["avg"], r["puncak"], r["aktif"]))
    else:
        baris.append("  (data belum cukup)")
    baris += ["", "Paling banyak memakai RAM:"]
    if ringkas["ram"]:
        for i, r in enumerate(ringkas["ram"][:5], 1):
            baris.append("  %d. %s - rata %s, puncak %s"
                         % (i, r["name"], fmt_size(r["avg"]),
                            fmt_size(r["puncak"])))
    else:
        baris.append("  (data belum cukup)")
    return "\n".join(baris)


# ==================================================================
#  AGEN ANALISIS - kenapa program terberat jadi seberat itu (v1.13)
# ==================================================================
# Dari data 24 jam yang sudah terkumpul, agen ini mengambil SATU
# program terberat CPU dan SATU program terbanyak RAM, lalu membaca
# pola pemakaiannya jam demi jam untuk menjawab: apa yang membuat
# program itu begitu berat? Bekerja tanpa henti? Datang terjadwal?
# Ledakan sesaat? Kebocoran memori? Banyak proses sekaligus?
# Hasilnya: kartu "Agen Analisis" di dashboard + bagian laporan
# harian Telegram + laporan_24jam.txt, lengkap dengan saran
# penanganannya - supaya yang berat tahu harus berbuat apa.

def analisa_rinci(data):
    """Agregat 24 jam per nama program, lengkap dengan deret per jam.

    Mengembalikan kamus: nama -> {"cpu_jum","cpu_puncak","n",
    "mem_jum","mem_puncak","jam":{jam_epoch:[cpu_jum,mem_jum,n]},
    "aktif_jam"} - bahan mentah bagi diagnosis sebab keberatan.
    """
    hasil = {}
    for jam_str, bucket in data["bucket"].items():
        try:
            jam = int(jam_str)
        except ValueError:
            continue
        for nama, b in bucket.items():
            d = hasil.setdefault(nama, {"cpu_jum": 0.0, "cpu_puncak": 0.0,
                                        "n": 0, "mem_jum": 0, "mem_puncak": 0,
                                        "jam": {}, "aktif_jam": 0})
            d["cpu_jum"] += b[0]
            d["cpu_puncak"] = max(d["cpu_puncak"], b[1])
            d["n"] += b[4]
            d["mem_jum"] += b[2]
            d["mem_puncak"] = max(d["mem_puncak"], b[3])
            jj = d["jam"].setdefault(jam, [0.0, 0, 0])
            jj[0] += b[0]
            jj[1] += b[2]
            jj[2] += b[4]
    for d in hasil.values():
        d["aktif_jam"] = len(d["jam"])
    return hasil


def _deret_jam(d, kunci):
    """Deret per jam dari satu program: [(jam_epoch, rata_nilai), ...]."""
    return sorted((j, v[kunci] / max(1, v[2])) for j, v in d["jam"].items())


def _jam_lokal(ep):
    """'14:00' dari epoch jam (dipakai untuk menyebut jam sibuk)."""
    try:
        return time.strftime("%H:00", time.localtime(ep * 3600))
    except Exception:
        return "?"


def hitung_proses_hidup(nama):
    """Berapa proses bernama sama yang sedang berjalan sekarang."""
    target = (nama or "").lower()
    if not target:
        return 0
    n = 0
    try:
        for p in psutil.process_iter(["name"]):
            try:
                if (p.info.get("name") or "").lower() == target:
                    n += 1
            except Exception:
                continue
    except Exception:
        pass
    return n


def _kenapa_cpu(nama, d, total_cpu, n_proses):
    """Diagnosis sebab program ini menjadi beban CPU terberat."""
    alasan = []
    rata = d["cpu_jum"] / d["n"] if d["n"] else 0.0
    puncak = d["cpu_puncak"]
    deret = _deret_jam(d, 0)
    nilai = [v for _, v in deret]
    jam_data = len(nilai)

    if jam_data:
        nilai_urut = sorted(nilai)
        median = nilai_urut[len(nilai_urut) // 2]
        # 1) nyaris tanpa henti: aktif di hampir semua jam + nilainya stabil
        if jam_data >= 20 and median > 0 and max(nilai) <= 2.5 * max(median, 0.1):
            alasan.append("bekerja nyaris tanpa henti - tercatat aktif di "
                          "%d dari %d jam tanpa jeda berarti, beban datang "
                          "dari programnya sendiri (bukan sekadar sesaat)"
                          % (jam_data, jam_data))
        # 2) meledak sesaat: puncak jauh di atas kebiasaannya
        if puncak >= 3.0 * max(rata, 0.1) and puncak >= 30:
            alasan.append("ada ledakan sesaat (puncak %.0f%%, jauh di atas "
                          "rata-rata %.0f%%) lalu tenya kembali - khas "
                          "pekerjaan sesekali seperti membuka/memuat berkas "
                          "besar, render, atau kompilasi" % (puncak, rata))
        # 3) terkonsentrasi pada jam tertentu: beban terjadwal
        if 2 <= jam_data < 20:
            top3 = sorted(nilai, reverse=True)[:3]
            if sum(top3) >= 0.7 * max(sum(nilai), 0.001):
                jam_top = [j for j, v in deret if v in top3[:1]][:1]
                sebut = _jam_lokal(jam_top[0]) if jam_top else "jam tertentu"
                alasan.append("beban terkonsentrasi pada jam-jam tertentu "
                              "(puncak sekitar %s) - khas tugas terjadwal: "
                              "pembaruan otomatis, pemindaian antivirus, "
                              "atau backup yang berjalan sendiri pada jam "
                              "itu" % sebut)
        if not alasan:
            alasan.append("beban menahun sedang-sedang saja sepanjang hari "
                          "(rata-rata %.0f%%) - bukan anomali; program ini "
                          "memang yang paling rajin memakai CPU di PC ini"
                          % rata)

    # 4) banyak proses sekaligus
    if n_proses >= 4:
        alasan.append("saat diperiksa berjalan dalam %d proses sekaligus - "
                      "program begini (mis. peramban) membuka satu proses "
                      "per tab/pekerjaan; makin banyak tab, makin berat"
                      % n_proses)
    # 5) sumbangan terhadap seluruh beban program di PC
    if total_cpu > 0:
        porsi = 100.0 * rata / total_cpu
        if porsi >= 5:
            alasan.append("menyumbang +-%.0f%% dari seluruh beban CPU "
                          "semua program di PC ini - program terberat "
                          "sejauh ini" % porsi)
    return alasan


def _kenapa_ram(nama, d, total_ram, n_proses):
    """Diagnosis sebab program ini menjadi pemakai RAM terbesar."""
    alasan = []
    rata = d["mem_jum"] / d["n"] if d["n"] else 0
    puncak = d["mem_puncak"]
    deret = _deret_jam(d, 1)          # rata memori per jam (byte)
    nilai = [v for _, v in deret]
    jam_data = len(nilai)

    if jam_data >= 6:
        sepertiga = max(1, jam_data // 3)
        awal = sum(nilai[:sepertiga]) / sepertiga
        akhir = sum(nilai[-sepertiga:]) / sepertiga
        naik = (akhir - awal) / max(awal, 1)
        # 1) bocor: naik terus dan tidak kembali
        if naik >= 0.25:
            alasan.append("pemakaian RAM naik terus-menerus dari %s ke %s "
                          "sepanjang hari dan tidak kembali turun - pola "
                          "khas kebocoran memori (memory leak). Menutup "
                          "lalu membuka ulang programnya biasanya "
                          "memulihkannya untuk sementara"
                          % (fmt_size(awal), fmt_size(akhir)))
        elif naik <= -0.25:
            alasan.append("pemakaian RAM justru menurun dari %s ke %s - "
                          "beban sesaat tadi sudah dilepas sendiri, program "
                          "ini sehat" % (fmt_size(awal), fmt_size(akhir)))
        else:
            rata2 = sum(nilai) / jam_data
            sorot = max(nilai)
            if sorot <= 1.3 * max(rata2, 1):
                alasan.append("pemakaian stabil di sekitar %s sepanjang "
                              "hari - program memang menampung banyak data "
                              "(tab, dokumen, riwayat); ini kebiasaannya, "
                              "bukan kebocoran" % fmt_size(rata2))
            else:
                alasan.append("pemakaian naik-turun antara %s dan %s - "
                              "normal; memori dibebaskan berkala setelah "
                              "pekerjaannya selesai"
                              % (fmt_size(min(nilai)), fmt_size(sorot)))
    elif jam_data:
        alasan.append("baru tercatat %d jam - pola pemakaiannya belum "
                      "cukup data untuk dipastikan; cek lagi besok" % jam_data)

    # 2) porsi dari total RAM PC
    if total_ram:
        porsi = 100.0 * puncak / total_ram
        if porsi >= 15:
            alasan.append("puncaknya memakai +-%.0f%% dari total RAM PC - "
                          "menambah RAM atau membatasi tab/plugin program "
                          "ini akan paling terasa efeknya" % porsi)
    # 3) banyak proses sekaligus
    if n_proses >= 4:
        alasan.append("berjalan dalam %d proses sekaligus - setiap proses "
                      "memegang memorinya sendiri; menutup sebagian tab/"
                      "jendela yang tidak dipakai akan langsung memperingan"
                      % n_proses)
    if not alasan:
        alasan.append("pemakaian RAM terbesar di PC ini dengan puncak %s "
                      "- tidak terlihat pola abnormal pada data 24 jam"
                      % fmt_size(puncak))
    return alasan


def analisa_kenapa(data, now, total_ram=None):
    """v1.13: AGEN ANALISIS - diagnosis program terberat CPU & RAM.

    Mengembalikan struktur untuk kartu dashboard "Agen Analisis" dan
    laporan harian: satu program terberat CPU dan satu terbanyak RAM
    beserta daftar sebab keberatannya (kenapa) - atau catatan bila
    data 24 jam belum cukup.
    """
    kosong = {"dibuat": now, "cpu": None, "ram": None,
              "catatan": "mengumpulkan data 24 jam..."}
    try:
        rinci = analisa_rinci(data)
        if not rinci:
            kosong["catatan"] = ("mengumpulkan data 24 jam... "
                                 "(agen mulai bekerja setelah +-1 jam data)")
            return kosong
        jam_data = max((d["aktif_jam"] for d in rinci.values()), default=0)
        if jam_data < 2:
            kosong["catatan"] = ("baru %d jam data - diagnosis sebab "
                                 "menyusul setelah data cukup" % jam_data)
            return kosong

        def rata_cpu(d):
            return d["cpu_jum"] / d["n"] if d["n"] else 0.0

        def rata_mem(d):
            return d["mem_jum"] / d["n"] if d["n"] else 0

        total_cpu = sum(rata_cpu(d) for d in rinci.values())
        top_cpu = max(rinci, key=lambda n: rata_cpu(rinci[n]))
        top_ram = max(rinci, key=lambda n: rata_mem(rinci[n]))
        if total_ram is None:
            try:
                total_ram = psutil.virtual_memory().total
            except Exception:
                total_ram = 0

        d_cpu, d_ram = rinci[top_cpu], rinci[top_ram]
        hasil = {"dibuat": now, "catatan": "",
                 "cpu": {"name": top_cpu, "avg": round(rata_cpu(d_cpu), 1),
                         "puncak": round(d_cpu["cpu_puncak"], 1),
                         "aktif": d_cpu["aktif_jam"], "proses": 0,
                         "kenapa": []},
                 "ram": {"name": top_ram, "avg": int(rata_mem(d_ram)),
                         "puncak": d_ram["mem_puncak"], "aktif": d_ram["aktif_jam"],
                         "proses": 0, "kenapa": []}}
        try:
            hasil["cpu"]["proses"] = hitung_proses_hidup(top_cpu)
            hasil["ram"]["proses"] = hitung_proses_hidup(top_ram)
        except Exception:
            pass
        hasil["cpu"]["kenapa"] = _kenapa_cpu(top_cpu, d_cpu, total_cpu,
                                             hasil["cpu"]["proses"])
        hasil["ram"]["kenapa"] = _kenapa_ram(top_ram, d_ram, total_ram,
                                             hasil["ram"]["proses"])
        return hasil
    except Exception as e:
        kosong["catatan"] = "analisa gagal: %r" % (e,)
        return kosong


def _kenapa_inti(daftar):
    """Bagian inti satu alasan (potongan sebelum ' - ') - dipakai laporan
    singkat Telegram (v1.14.4): satu baris per program, cukup intinya."""
    if not daftar:
        return "-"
    return daftar[0].split(" - ")[0].strip()


def analisa_kenapa_teks(k, singkat=False):
    """Teks 'kenapa berat' untuk laporan Telegram & laporan_24jam.txt.

    v1.14.4: singkat=True (laporan harian Telegram) menghasilkan satu
    baris per program dengan sebab utamanya saja.
    """
    if singkat:
        c, r = (k or {}).get("cpu"), (k or {}).get("ram")
        if not c and not r:
            return ""
        baris = [""]
        if c:
            baris.append("CPU terberat: %s - %s"
                         % (c["name"], _kenapa_inti(c["kenapa"])))
        if r:
            baris.append("RAM terbesar: %s - %s"
                         % (r["name"], _kenapa_inti(r["kenapa"])))
        return "\n".join(baris)
    baris = ["", "ANALISA AGEN - program terberat & sebabnya:"]
    if not k or (not k.get("cpu") and not k.get("ram")):
        baris.append("  " + ((k or {}).get("catatan") or "data belum cukup"))
        return "\n".join(baris)
    c, r = k.get("cpu"), k.get("ram")
    if c:
        baris.append("[CPU] %s - rata %s%%, puncak %s%% (%d jam aktif)"
                     % (c["name"], c["avg"], c["puncak"], c["aktif"]))
        for a in c["kenapa"][:3]:
            baris.append("   - " + a)
    if r:
        baris.append("[RAM] %s - rata %s, puncak %s (%d jam aktif)"
                     % (r["name"], fmt_size(r["avg"]), fmt_size(r["puncak"]),
                        r["aktif"]))
        for a in r["kenapa"][:3]:
            baris.append("   - " + a)
    return "\n".join(baris)


# ==================================================================
#  KESEHATAN PC - satu kesimpulan untuk semua komponen (v1.12)
# ==================================================================
# PC yang menyala 24 jam perlu dipantau KOMPONENnya, bukan hanya beban
# CPU/RAM: disk yang mulai rusak (SMART), suhu yang menahun tinggi,
# baterai yang sekarat, GPU bermasalah, sampai jaringan yang putus
# tanpa terasa. Bagian ini merangkum status tiap komponen menjadi
# SEHAT / WASPADA / KRITIS (titik hijau / kuning / merah di kartu
# "Kesehatan Komponen" dashboard), plus siaga Telegram bila ada yang
# kritis. Pembacaan yang lambat (disk fisik, GPU, internet) berjalan
# di thread kesehatan_loop, bukan di jalur statistik, sehingga
# dashboard tetap segar tiap 2 detik seperti biasa.


# v1.12.1: ambang warna suhu untuk tampilan - hijau (normal) di bawah
# 70 derajat, oranye (mulai panas) 70-85, merah (kepanasan) di atas 85.
SUHU_NORMAL = 70.0
SUHU_PANAS = 85.0
SUHU_EMOJI = {"ok": "\U0001F7E2",     # bulatan hijau
              "warn": "\U0001F7E0",   # bulatan oranye
              "crit": "\U0001F534",   # bulatan merah
              "na": "\u26aa"}         # bulatan putih

# v1.14.4: sensor suhu "macet" (nilai tidak pernah berubah sedikit pun)
# disembunyikan setelah terbukti beberapa pembacaan berturut-turut -
# pin suhu motherboard yang tidak tersambung apa pun (paling sering
# "Temperature #3" dst. dari chip Nuvoton/NCT) melapor angka tetap
# 90-an derajat padahal bukan pengukuran sungguhan.
SUHU_MACET_BACA = 12          # x pembacaan berturut-turut bernilai sama persis
SUHU_MACET_MIN = 70.0         # ... dan nilainya minimal sebesar ini


def suhu_level(v):
    """Level warna suhu (v1.12.1): ok hijau / warn oranye / crit merah."""
    if v is None:
        return "na"
    if v >= SUHU_PANAS:
        return "crit"
    if v >= SUHU_NORMAL:
        return "warn"
    return "ok"


def suhu_baris(temps, maks=4):
    """Deretan suhu ringkas + berwarna untuk Telegram (v1.12.1).

    Tiap sensor ditulis "penanda-warna nama suhu", dipisah koma -
    sesingkat mungkin tapi tetap detail: sekali baca langsung ketahuan
    sensor mana yang panas. Kosong bila belum ada sensor terbaca.
    """
    if not temps:
        return ""
    potongan = []
    for t in temps[:maks]:
        v = t.get("value")
        if v is None:
            continue
        potongan.append("%s %s %.0f\u00b0C"
                        % (SUHU_EMOJI[suhu_level(v)],
                           (t.get("label") or "suhu")[:16], v))
    return ", ".join(potongan)


def kesehatan_kosong():
    """Struktur kesehatan sebelum data pertama terkumpul."""
    return {"ts": 0.0, "status": "na", "ringkas": "",
            "komponen": [], "catatan": "mengumpulkan data kesehatan..."}


def _ambang(nilai, waspada, kritis):
    """Status ok/warn/crit dari sebuah angka; na bila tak terbaca."""
    if nilai is None:
        return "na"
    if nilai >= kritis:
        return "crit"
    if nilai >= waspada:
        return "warn"
    return "ok"


def _status_terburuk(daftar):
    """Status terburuk dari daftar status (na tidak ikut menurunkan)."""
    if "crit" in daftar:
        return "crit"
    if "warn" in daftar:
        return "warn"
    if "ok" in daftar:
        return "ok"
    return "na"


def internet_ada(timeout=3.0):
    """Cek sambungan internet: buka TCP ke DNS Google tanpa mengirim
    data (tanpa SSL, jadi jaringan kantor yang mengganti sertifikat
    pun tidak menghalangi)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect(("8.8.8.8", 53))
        s.close()
        return True
    except Exception:
        return False


def sehat_disk_fisik():
    """Kesehatan disk fisik (SMART) lewat PowerShell - Windows saja.

    Get-PhysicalDisk memberi status Healthy / Warning / Unhealthy per
    disk. PC lama yang tidak punya cmdlet ini (atau bukan Windows)
    menghasilkan None sehingga komponennya tampil "tidak terbaca",
    bukan salah lapor.
    """
    if not IS_WINDOWS:
        return None
    data = ps_json("Get-PhysicalDisk | Select-Object FriendlyName, MediaType, HealthStatus", 6.0)
    if not data:
        return None
    hasil = []
    for d in data:
        raw = str(d.get("HealthStatus") or "").lower()
        if "unhealthy" in raw or "error" in raw or "fail" in raw:
            status, teks = "crit", "rusak"
        elif "warning" in raw or "pred" in raw:
            status, teks = "warn", "waspada"
        elif "healthy" in raw or raw == "ok":
            status, teks = "ok", "sehat"
        else:
            status, teks = "na", str(d.get("HealthStatus") or "?")
        hasil.append({"nama": str(d.get("FriendlyName") or "disk")[:28],
                      "media": str(d.get("MediaType") or "-")[:8],
                      "status": status, "teks": teks})
    return hasil or None


def sehat_gpu():
    """Status GPU lewat PowerShell (Windows saja)."""
    if not IS_WINDOWS:
        return None
    data = ps_json("Get-CimInstance Win32_VideoController | Select-Object Name, Status", 5.0)
    if not data:
        return None
    hasil = []
    for d in data:
        raw = str(d.get("Status") or "").lower()
        if raw == "ok":
            status = "ok"
        elif "error" in raw:
            status = "crit"
        elif "degraded" in raw:
            status = "warn"
        else:
            status = "na"
        hasil.append({"nama": str(d.get("Name") or "GPU")[:40], "status": status})
    return hasil or None


def baca_gpu_proses():
    """v1.14.3: pemakaian GPU per APLIKASI yang sedang jalan (live).

    Sumbernya performance counter bawaan Windows "GPU Engine",
    dibaca lewat PowerShell Get-Counter. Counter itu baru ada di
    Windows 10 versi 1709 (Fall Creators Update) ke atas, jadi di
    Windows lebih lama kartu "Terberat GPU" dashboard menjelaskan
    penyebabnya sendiri - bukan salah lapor. Nama instance
    counternya seperti "pid_1234_luid_..._engtype_3D"; angka PID
    itu diterjemahkan jadi nama aplikasi lewat daftar proses yang
    sedang jalan, lalu dijumlah per aplikasi (semua mesin GPU:
    3D, VideoDecode, Copy, dsb).

    Pembacaannya lambat (1-3 detik), karena itu dipanggil dari
    thread sendiri (Monitor.gpu_loop) tiap GPU_INTERVAL detik,
    BUKAN tiap tick 2 detik - dashboard tetap kencang.

    Mengembalikan {"t": waktu_baca, "apl": {kunci: [nama, gpu, n]},
    "catatan": ""}. "apl" kosong dengan "catatan" terisi berarti GPU
    tidak terbaca / sedang tidak dipakai aplikasi apa pun.
    """
    hasil = {"t": time.time(), "apl": {}, "catatan": ""}
    if not IS_WINDOWS:
        hasil["catatan"] = ("pemakaian GPU per aplikasi hanya bisa "
                            "dibaca di Windows 10 versi 1709+")
        return hasil
    data = ps_json("(Get-Counter '\\GPU Engine(*)\\Utilization Percentage' "
                   "-SampleInterval 1 -MaxSamples 1 -ErrorAction "
                   "SilentlyContinue).CounterSamples "
                   "| Select-Object InstanceName, CookedValue", 30.0)
    if not data:
        hasil["catatan"] = ("tidak terbaca - butuh Windows 10 versi 1709+ "
                            "dan GPU berdriver standar Windows")
        return hasil
    # PID -> nama proses (dibaca sekali; PID yang sudah mati dilewati)
    nama_pid = {}
    try:
        for p in psutil.process_iter(["pid", "name"]):
            nama_pid[p.pid] = p.info.get("name") or ""
    except Exception:
        pass
    pid_apl = {}     # kunci aplikasi -> set PID (jumlah PROSES, bukan
    for d in data:   # jumlah mesin GPU: 1 game 2 mesin tetap "game (1)")
        m = re.search(r"pid_(\d+)_", str(d.get("InstanceName") or ""))
        if not m:
            continue
        pid = int(m.group(1))
        if pid == 0:
            continue                      # bukan aplikasi sungguhan
        nama = nama_pid.get(pid, "")
        if not nama:
            continue
        try:
            v = float(d.get("CookedValue") or 0.0)
        except (TypeError, ValueError):
            continue
        if v <= 0.05:
            continue                      # terlalu kecil untuk ditampilkan
        tampil = nama.rsplit(".", 1)[0].strip()[:28] or "?"
        k2 = tampil.lower()
        r = hasil["apl"].setdefault(k2, [tampil, 0.0, 0])
        r[1] += v
        pid_apl.setdefault(k2, set()).add(pid)
    for k2, r in hasil["apl"].items():
        r[1] = round(min(r[1], 100.0), 1)   # maksimal 100% per aplikasi
        r[2] = len(pid_apl.get(k2, ()))     # jumlah proses sungguhan
    if not hasil["apl"]:
        hasil["catatan"] = "GPU sedang tidak dipakai aplikasi apa pun"
    return hasil


def sehat_baterai():
    """Keadaan baterai lewat psutil; None bila PC tidak punya baterai."""
    fn = getattr(psutil, "sensors_battery", None)
    if not fn:
        return None
    try:
        b = fn()
    except Exception:
        return None
    if b is None or b.percent is None:
        return None
    return {"percent": float(b.percent), "plugged": bool(b.power_plugged)}


def susun_kesehatan(st):
    """Satu putaran pemeriksaan seluruh komponen PC (v1.12).

    Data ringan (CPU/RAM/suhu/disk/uptime) diambil dari snapshot
    Monitor; data yang lambat (kesehatan disk fisik, GPU, internet)
    dibaca langsung di sini. Dipanggil kesehatan_loop di thread
    sendiri, jadi dashboard tidak pernah tersendat.
    """
    komponen = []

    def tambah(nama, status, teks, catatan=""):
        komponen.append({"nama": nama, "status": status, "teks": teks,
                         "catatan": (catatan or "")[:140]})

    # CPU - beban saat ini
    cpu = st.get("cpu") or {}
    cpu_pct = cpu.get("percent")
    fr = cpu.get("freq_mhz")
    tambah("CPU", _ambang(cpu_pct, 85, 95),
           "-" if cpu_pct is None else "%.0f%%" % cpu_pct,
           (st.get("cpu_name") or "")
           + ("" if not fr else " - %.2f GHz" % (fr / 1000.0)))

    # RAM - kepenuhan memori
    ram = st.get("ram") or {}
    tambah("RAM", _ambang(ram.get("percent"), 80, 92),
           "-" if ram.get("percent") is None else "%.0f%%" % ram["percent"],
           "%s / %s - swap %.0f%%" % (fmt_size(ram.get("used")),
                                      fmt_size(ram.get("total")),
                                      ram.get("swap_percent") or 0.0))

    # Penyimpanan - partisi yang paling penuh
    disks = st.get("disks") or []
    if disks:
        penuh = max(disks, key=lambda d: d.get("percent") or 0)
        rincian = ", ".join("%s %.0f%%" % (d.get("device", "?"),
                                           d.get("percent") or 0)
                            for d in disks[:4])
        tambah("Penyimpanan", _ambang(penuh.get("percent"), 85, 95),
               "%.0f%%" % (penuh.get("percent") or 0), rincian)
    else:
        tambah("Penyimpanan", "na", "-", "belum terbaca")

    # Disk fisik - kesehatan SMART dari Windows
    fisik = sehat_disk_fisik()
    if fisik:
        worst = _status_terburuk([f["status"] for f in fisik])
        tambah("Disk Fisik", worst,
               {"ok": "sehat", "warn": "perhatian",
                "crit": "rusak"}.get(worst, "-"),
               "; ".join("%s (%s): %s" % (f["nama"], f["media"], f["teks"])
                         for f in fisik[:3]))
    else:
        tambah("Disk Fisik", "na", "-", "status SMART tidak terbaca")

    # Suhu - sensor terpanas
    temps = st.get("temps") or []
    if temps:
        panas = max(temps, key=lambda t: t.get("value") or 0)
        v = panas.get("value")
        tambah("Suhu", _ambang(v, SUHU_NORMAL, SUHU_PANAS),
               "-" if v is None else "%.0f\u00b0C" % v,
               "terpanas: %s" % (panas.get("label") or "-"))
    else:
        tambah("Suhu", "na", "-",
               (st.get("temps_note") or "sensor belum terbaca")[:140])

    # GPU
    gpu = sehat_gpu()
    if gpu:
        worst = _status_terburuk([g["status"] for g in gpu])
        tambah("GPU", worst,
               {"ok": "sehat", "warn": "perhatian",
                "crit": "masalah"}.get(worst, "-"),
               "; ".join(g["nama"] for g in gpu[:2]))
    else:
        tambah("GPU", "na", "-", "tidak terbaca")

    # Baterai
    bat = sehat_baterai()
    if bat:
        if bat["plugged"] or bat["percent"] >= 30:
            status = "ok"
        elif bat["percent"] >= 15:
            status = "warn"
        else:
            status = "crit"
        tambah("Baterai", status,
               "%.0f%%%s" % (bat["percent"],
                             " (diisi)" if bat["plugged"] else ""),
               "cadangan bila listrik padam")
    else:
        tambah("Baterai", "na", "-", "PC desktop - tanpa baterai")

    # Jaringan - IP lokal + sambungan internet
    ip = (st.get("net") or {}).get("ip")
    if ip and ip != "127.0.0.1":
        if internet_ada():
            tambah("Jaringan", "ok", "tersambung",
                   "IP %s - internet OK" % ip)
        else:
            tambah("Jaringan", "warn", "lokal saja",
                   "IP %s - internet tidak terjangkau (notif tertunda)" % ip)
    else:
        tambah("Jaringan", "crit", "putus", "tidak ada IP lokal")

    # Sistem - lama menyala tanpa henti
    up = st.get("uptime")
    if up:
        hari, jam = int(up // 86400), int(up % 86400 // 3600)
        catatan = "menyala %d hari %d jam tanpa henti" % (hari, jam)
        if up >= 30 * 86400:
            catatan += " - sudah lama; restart berkala menyegarkan Windows"
        tambah("Sistem", "ok",
               ("%d hari" % hari) if hari else ("%d jam" % jam), catatan)
    else:
        tambah("Sistem", "na", "-", "lama menyala tidak terbaca")

    kritis = [k["nama"] for k in komponen if k["status"] == "crit"]
    waspada = [k["nama"] for k in komponen if k["status"] == "warn"]
    if kritis:
        ringkas = "kritis: " + ", ".join(kritis)
    elif waspada:
        ringkas = "waspada: " + ", ".join(waspada)
    else:
        ringkas = "semua komponen sehat"
    return {"ts": time.time(), "status": _status_terburuk(
                [k["status"] for k in komponen]),
            "ringkas": ringkas[:160], "komponen": komponen, "catatan": ""}


# ==================================================================
#  AGEN PERBAIKAN - memperbaiki PC sendiri saat kritis (v1.13)
# ==================================================================
# Agen ini membaca kesimpulan kesehatan (kesehatan_loop) tiap menit.
# Begitu ada komponen KRITIS yang bisa diperbaiki dari dalam (RAM,
# CPU, suhu, disk nyaris penuh), ia bertindak BERTAHAP dan HEMAT:
#   RAM    : 1) pangkas memori proses terberat TANPA menutup program
#               (EmptyWorkingSet - Windows); 2) turunkan prioritasnya;
#               3) baru setelah kritis bertahan 3 pemeriksaan dan
#               diizinkan config: tutup program penyebabnya.
#   CPU /  : 1) turunkan prioritas program penyebab beban; 2) bila
#   Suhu      tetap kritis: tutup programnya (bila diizinkan).
#   Disk   : bersihkan file sementara berumur > 7 hari (sehari
#            sekali saja), laporkan berapa byte yang dibebaskan.
# Proses sistem Windows, program pemantau ini sendiri, sensor suhu
# (LibreHardwareMonitor), tunnel internet (cloudflared), dan
# antivirus TIDAK PERNAH disentuh - begitu juga program tambahan
# yang Anda daftarkan sendiri di config_perbaikan.txt. Setiap
# tindakan dicatat di kartu "Agen Perbaikan" dashboard dan
# dikabarkan ke Telegram.

TEMPLATE_PERBAIKAN = """\
# CekPC - pengaturan Agen Perbaikan (v1.13)
# ------------------------------------------
# Saat PC kritis (RAM/CPU/suhu/disk), agen ini memperbaikinya
# sendiri: memangkas memori, menurunkan prioritas, membersihkan
# file sementara, dan bila perlu menutup program penyebabnya.
#
# aktif       : on / off  - matikan seluruh agen (default: on)
# tutup_program: on / off - izinkan agen MENUTUP program penyebab
#               kritis (tahap terakhir saja; default: on). Bila off,
#               agen tetap memangkas memori, menurunkan prioritas,
#               dan membersihkan file sementara - tapi tidak pernah
#               menutup program apa pun.
# jeda_menit  : jeda minimal antar tindakan dalam menit (default: 5)
# lindungi    : daftar program tambahan yang TIDAK BOLEH disentuh,
#               pisahkan dengan koma. Contoh:
#               lindungi=excel.exe, myapp.exe
# (Proses sistem Windows, program ini, sensor suhu, cloudflared,
#  dan antivirus sudah dilindungi otomatis.)
aktif=on
tutup_program=on
jeda_menit=5
lindungi=
"""

# Proses yang TIDAK PERNAH disentuh agen perbaikan: inti Windows,
# program pemantau ini (python), sensor suhu, tunnel, antivirus,
# dan komponen shell yang membuat layar tetap hidup.
DILINDUNGI = frozenset((
    "system", "system idle process", "registry", "memcompression",
    "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe",
    "services.exe", "lsass.exe", "svchost.exe", "explorer.exe",
    "dwm.exe", "sihost.exe", "taskhostw.exe", "conhost.exe",
    "dllhost.exe", "runtimebroker.exe", "ctfmon.exe",
    "fontdrvhost.exe", "audiodg.exe", "spoolsv.exe",
    "searchindexer.exe", "searchapp.exe", "textinputhost.exe",
    "startmenuexperiencehost.exe", "shellexperiencehost.exe",
    "msmpeng.exe", "nissrv.exe", "securityhealthservice.exe",
    "antispyware.exe", "mcshield.exe", "python.exe", "pythonw.exe",
    "py.exe", "cmd.exe", "powershell.exe", "pwsh.exe",
    "librehardwaremonitor.exe", "openhardwaremonitor.exe",
    "cloudflared.exe", "wudfhost.exe", "ntoskrnl.exe",
))


def baca_config_perbaikan():
    """Baca config_perbaikan.txt; buatkan contoh bila belum ada."""
    if not os.path.isfile(PERBAIKAN_FILE):
        try:
            with open(PERBAIKAN_FILE, "w", encoding="utf-8") as f:
                f.write(TEMPLATE_PERBAIKAN)
        except OSError:
            pass
        return {"aktif": "on", "tutup_program": "on",
                "jeda_menit": "5", "lindungi": ""}
    cfg = _baca_config(PERBAIKAN_FILE)
    cfg.setdefault("aktif", "on")
    cfg.setdefault("tutup_program", "on")
    cfg.setdefault("jeda_menit", "5")
    cfg.setdefault("lindungi", "")
    return cfg


def _lindungi_ekstra(cfg):
    """Nama program tambahan dari config -> himpunan kecil huruf."""
    out = set()
    for nama in re.split(r"[;,]", cfg.get("lindungi", "") or ""):
        nama = nama.strip().lower()
        if nama:
            out.add(nama)
    return out


def proses_dilindungi(nama, ekstra=()):
    """True bila proses ini tidak boleh disentuh agen perbaikan."""
    k = (nama or "").strip().lower()
    return (not k) or k in DILINDUNGI or k in ekstra


def cari_proses_sasaran(mode, ekstra=()):
    """Cari proses tunggal penyebab beban terberat yang boleh disentuh.

    mode 'ram'  -> proses pemakai memori terbesar.
    mode 'cpu'  -> proses pemakai CPU terbesar.
    Kembalikan (nama, pid, nilai) atau (None, None, 0). Proses
    dilindungi dilewati; proses sendiri tidak pernah dipilih.
    """
    hasil = (None, None, 0.0)
    try:
        for p in psutil.process_iter(["pid", "name"]):
            try:
                if p.pid == 0 or p.pid == os.getpid():
                    continue
                nama = (p.info.get("name") or "").strip()
                if proses_dilindungi(nama, ekstra):
                    continue
                if "system idle process" in nama.lower():
                    continue
                if mode == "ram":
                    try:
                        v = float(p.memory_info().rss)
                    except Exception:
                        continue
                else:
                    v = float(p.cpu_percent(interval=None))
                if v > hasil[2]:
                    hasil = (nama, p.pid, v)
            except (psutil.NoSuchProcess, psutil.AccessDenied,
                    psutil.ZombieProcess):
                continue
            except Exception:
                continue
    except Exception:
        pass
    return hasil


def pangkas_ram_proses(pid):
    """Windows: kosongkan working set proses - RAM kembali tanpa menutup.

    EmptyWorkingSet memaksa Windows melepas memori fisik yang dijaga
    proses (dishuffle ke pagefile saat benar-benar diperlukan lagi).
    Aman: program tetap berjalan, tidak kehilangan data.
    """
    if not IS_WINDOWS:
        return False
    try:
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x0100 | 0x0400, False, int(pid))
        if not h:
            return False
        try:
            return bool(ctypes.windll.psapi.EmptyWorkingSet(h))
        finally:
            ctypes.windll.kernel32.CloseHandle(h)
    except Exception:
        return False


def turunkan_prioritas(pid):
    """Turunkan prioritas proses ke below-normal (Windows) / nice +5.

    Program tetap jalan, tapi kalau ada yang lebih penting (mis.
    program Anda yang sedang dipakai) mendapat jalan duluan -
    cara paling halus meredam program rakus CPU tanpa menutupnya.
    Kembalikan True (baru diturunkan), "sudah" (sudah rendah dari
    awal - tidak perlu apa-apa), atau False (gagal).
    """
    try:
        p = psutil.Process(int(pid))
        kelas = getattr(psutil, "BELOW_NORMAL_PRIORITY_CLASS", None)
        if kelas is not None:
            normal = getattr(psutil, "NORMAL_PRIORITY_CLASS", None)
            try:
                if normal is not None and p.nice() != normal:
                    return "sudah"     # sudah rendah/berbeda: biarkan
            except Exception:
                pass
            p.nice(kelas)
        else:
            try:
                if p.nice() >= 10:
                    return "sudah"
            except Exception:
                pass
            p.nice(p.nice() + 5)       # Linux/Mac: nice naik = lebih rendah
        return True
    except Exception:
        return False


def tutup_proses(pid):
    """Tutup proses: terminate dulu, kill bila bandel dalam 5 detik."""
    try:
        p = psutil.Process(int(pid))
        p.terminate()
        try:
            p.wait(timeout=5)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        return True
    except Exception:
        return False


def bersihkan_temp():
    """Hapus file sementara berumur > 7 hari; kembalikan (byte, jumlah).

    Sasaran: folder TEMP/TMP pengguna dan C:\\Windows\\Temp. Hanya
    BERKAS (folder tidak disentuh) yang sudah berumur lebih dari
    7 hari - apa pun yang sedang dipakai tidak tersentuh karena
    Windows mengunci berkas aktif.
    """
    bebaskan, jumlah = 0, 0
    kandidat = []
    for var in ("TEMP", "TMP"):
        d = os.environ.get(var)
        if d and d not in kandidat:
            kandidat.append(d)
    if IS_WINDOWS:
        kandidat.append(os.path.join(os.environ.get("SystemRoot", "C:\\Windows"),
                                     "Temp"))
    batas = time.time() - PERBAIKAN_TEMP_UMUR
    for folder in kandidat:
        try:
            for nama in os.listdir(folder):
                jalur = os.path.join(folder, nama)
                try:
                    if not os.path.isfile(jalur):
                        continue
                    st = os.stat(jalur)
                    if st.st_mtime > batas:
                        continue
                    ukuran = st.st_size
                    os.remove(jalur)
                    bebaskan += ukuran
                    jumlah += 1
                except OSError:
                    continue         # terkunci / tanpa izin: lewati
        except OSError:
            continue
    return bebaskan, jumlah


# ==================================================================
#  PEMAKAIAN APLIKASI - program mana yang sedang dipakai (v1.14.3)
# ==================================================================
# Agen Perbaikan butuh tahu mana program yang "masih dipakai" dan mana
# yang "rutin dipakai" supaya tidak pernah menutup pekerjaan yang
# sedang berjalan:
#   - tiap +-20 detik dibaca JENDELA yang sedang aktif (cepat, langsung
#     dari Windows - bukan PowerShell), lama memakainya diakumulasi;
#   - hasilnya disimpan ke pemakaian_aplikasi.json: per program ada
#     menit pemakaian per hari + waktu terakhir dipakai;
#   - dari situ: "baru dipakai" = dipakai < 3,5 jam lalu (atau sedang
#     aktif sekarang); "rutin" = >= 30 menit total atau >= 2 hari
#     berbeda. Program rutin hanya boleh ditutup setelah disetujui
#     lewat Telegram; yang masih dipakai tidak pernah ditutup.

def pemakaian_baru():
    """Struktur catatan pemakaian yang kosong."""
    return {}


def pemakaian_buka():
    """Muat pemakaian_aplikasi.json; mulai kosong bila rusak/tidak ada."""
    try:
        with open(PEMAKAIAN_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return pemakaian_baru()


def pemakaian_simpan(data):
    """Simpan catatan pemakaian; buang hari yang lebih tua dari 14 hari."""
    try:
        batas = time.strftime("%Y-%m-%d",
                              time.localtime(time.time() - PEMAKAIAN_HARI * 86400))
        for d in data.values():
            if isinstance(d, dict) and isinstance(d.get("menit"), dict):
                for hari in [h for h in d["menit"] if h < batas]:
                    del d["menit"][hari]
        with open(PEMAKAIAN_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except (OSError, ValueError):
        pass


def pemakaian_catat(data, nama, now, menit=1):
    """Catat pemakaian program: menit fokus hari ini + terakhir dipakai.

    menit=0 berarti hanya menyentuh "terakhir dipakai" (program sedang
    aktif tapi belum genap satu menit sejak catatan menit terakhir).
    """
    if not nama:
        return
    d = data.setdefault(nama.lower(), {"menit": {}, "terakhir": 0.0})
    if menit:
        hari = time.strftime("%Y-%m-%d", time.localtime(now))
        d["menit"][hari] = d["menit"].get(hari, 0) + menit
    d["terakhir"] = now


def proses_fokus():
    """Nama proses jendela yang sedang aktif dipakai (Windows saja).

    Dibaca langsung lewat Windows API (GetForegroundWindow) - instan,
    tanpa menjalankan PowerShell. Mengembalikan nama kecil mis.
    "chrome.exe", atau None bila tidak terbaca / bukan Windows.
    """
    if not IS_WINDOWS:
        return None
    try:
        import ctypes
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return None
        pid = ctypes.c_ulong(0)
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return None
        return (psutil.Process(int(pid.value)).name() or "").lower()
    except Exception:
        return None


def cari_semua_pid(nama):
    """Semua PID proses bernama tertentu (program bisa banyak proses)."""
    target = (nama or "").lower()
    hasil = []
    if not target:
        return hasil
    try:
        for p in psutil.process_iter(["pid", "name"]):
            try:
                if (p.info.get("name") or "").lower() == target:
                    hasil.append(p.pid)
            except Exception:
                continue
    except Exception:
        pass
    return hasil


def telegram_getupdates(token, offset=0, timeout=0):
    """Satu kali getUpdates (dipakai membalas permintaan persetujuan)."""
    data = urlencode({"offset": offset, "timeout": timeout}).encode("utf-8")
    req = urllib.request.Request(TELEGRAM_API % (token, "getUpdates"), data=data)
    buka = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
    with buka(req, timeout=timeout + 8) as r:
        return json.loads(r.read().decode("utf-8"))


# ==================================================================
#  MONITOR - thread pengumpul data PC
# ==================================================================

class Monitor(threading.Thread):

    def __init__(self):
        super().__init__(daemon=True)
        self.lock = threading.Lock()
        self.state = {}
        self.kesehatan = kesehatan_kosong()   # v1.12: status seluruh komponen
        self.hostname = tag_nama()   # v1.14.2: seragam dengan pesan Telegram
        self.os_name = "%s %s (%s)" % (platform.system(), platform.release(), platform.machine())
        self.cpu_name = ""
        self.ip = local_ip()
        self._addr_key = None
        # v1.5: ukuran penampung riwayat. Dulu hist_cpu/hist_ram memakai
        # len(self.hist_t) yang saat itu masih 0, sehingga maxlen-nya 0 dan
        # SEMUA data CPU/RAM terbuang - itulah sebabnya grafik tidak pernah
        # menggambar. Sekarang ketiganya memakai ukuran yang sama dan benar.
        _maks_titik = int(HISTORY_SECONDS / HISTORY_INTERVAL) + 2
        self.hist_t = deque(maxlen=_maks_titik)
        self.hist_cpu = deque(maxlen=_maks_titik)
        self.hist_ram = deque(maxlen=_maks_titik)
        # v1.7: grafik 24 jam - titik per menit (rata-rata sampel 5 detik)
        _maks_menit = HISTORY24_MINUTES + 2
        self.hist_t24 = deque(maxlen=_maks_menit)
        self.hist_cpu24 = deque(maxlen=_maks_menit)
        self.hist_ram24 = deque(maxlen=_maks_menit)
        self._m_id = None          # menit (epoch // 60) yang sedang diakumulasi
        self._m_sum_cpu = 0.0
        self._m_sum_ram = 0.0
        self._m_cnt = 0
        self._last_disk = 0.0
        self._last_hist = 0.0
        self._net_prev = psutil.net_io_counters()
        self._net_t = time.time()
        self._disks = []
        self._temps = []
        self._temps_note = ""
        self._temps_macet = {}    # v1.14.4: label -> keadaan sensor macet
        # v1.3: data analisa 24 jam (dimuat dari file agar tak hilang saat restart)
        self.analisa = analisa_buka()
        analisa_bersihkan(self.analisa, time.time())
        self._analisa_simpan_t = time.time()
        self._agregat_proses = {}
        # v1.14.3: bahan daftar live "Terbanyak RAM" (diisi read_processes)
        # dan hasil pembacaan GPU per aplikasi terakhir (diisi gpu_loop)
        self._live_apl = {}
        self._gpu = {"t": 0.0, "apl": {}, "catatan": "membaca pemakaian GPU..."}
        # v1.14: jumlah inti CPU - untuk mengubah % aplikasi jadi persen
        # dari total PC (sama seperti Task Manager)
        try:
            self._ncpu = psutil.cpu_count() or 1
        except Exception:
            self._ncpu = 1
        # v1.13: AGEN ANALISIS - diagnosis "kenapa berat" (diperbarui tiap
        # 5 menit bersama simpan_analisa; dibaca /api/analisa & laporan)
        self.agen_analisis = {"dibuat": 0.0, "cpu": None, "ram": None,
                              "catatan": "mengumpulkan data 24 jam..."}
        # v1.13: AGEN PERBAIKAN - status untuk kartu dashboard & /api/perbaikan
        self.perbaikan = {"aktif": True, "tutup_program": True,
                          "status": "siaga", "terakhir": None,
                          "hari": time.strftime("%Y-%m-%d"),
                          "jumlah": 0, "ditutup": 0, "riwayat": []}
        self._pb_kritis = {}         # komponen -> hitungan kritis berturut-turut
        self._pb_aksi_t = 0.0        # waktu tindakan terakhir
        self._pb_tutup_nama = {}     # nama proses -> waktu terakhir ditutup
        self._pb_bersih_hari = ""    # hari terakhir bersih-bersih file sementara
        # v1.14.3: pemakaian aplikasi + persetujuan penutupan lewat Telegram
        self.pemakaian = pemakaian_buka()
        self._fokus_nama = ""        # proses jendela yang sedang aktif
        self._fokus_acc_nama = ""    # proses yang sedang diakumulasi menitnya
        self._fokus_acc = 0          # detik fokus yang belum jadi menit penuh
        self._pb_setuju = None       # permintaan izin yang sedang menunggu jawaban
        self._pb_setuju_offset = 0   # penanda getUpdates (agar pesan lama terlewati)
        self._pb_ditolak = {}        # nama -> waktu ditolak lewat Telegram
        self.detect_hardware()
        # priming cpu_percent agar nilai pertama tidak 0
        try:
            psutil.cpu_percent(interval=None)
        except Exception:
            pass
        try:
            psutil.cpu_percent(interval=None, percpu=True)
        except Exception:
            pass

    # ---------------------------------------------------------- info awal
    def detect_hardware(self):
        name = None
        if IS_WINDOWS:
            out = ps_run("(Get-CimInstance Win32_Processor | Select-Object -First 1).Name", 4.0)
            if out and ("GHz" in out or "CPU" in out):
                name = " ".join(out.split())
        if not name:
            try:
                with open("/proc/cpuinfo", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if line.startswith("model name"):
                            name = line.split(":", 1)[1].strip()
                            break
            except Exception:
                pass
        if not name:
            p = platform.processor()
            if p:
                name = p
        self.cpu_name = (name or "").strip()[:52]

    # ---------------------------------------------------------- suhu
    def read_temperatures(self):
        hasil = []
        fn = getattr(psutil, "sensors_temperatures", None)
        if fn:
            try:
                groups = fn() or {}
                for grp, entries in groups.items():
                    for e in entries:
                        if e.current is not None:
                            hasil.append({"label": e.label or grp, "value": round(e.current, 1)})
            except Exception:
                pass
        if hasil:
            self._temps_note = ""
            return hasil
        if not IS_WINDOWS:
            self._temps_note = "Sensor suhu tidak terdeteksi pada sistem ini."
            return []
        # 0) LibreHardwareMonitor versi baru: hanya lewat web server lokalnya
        lhm, alasan = baca_suhu_lhm()
        if lhm:
            self._temps_note = ""
            return lhm
        # 1) LibreHardwareMonitor lama / OpenHardwareMonitor jika sedang berjalan
        for ns in ("root/LibreHardwareMonitor", "root/OpenHardwareMonitor"):
            data = ps_json(
                "Get-CimInstance -Namespace %s -ClassName Sensor -Filter \"SensorType='Temperature'\"" % ns, 3.0)
            if data:
                for d in data:
                    try:
                        v = float(d.get("Value"))
                    except Exception:
                        continue
                    if -20 < v < 150:
                        nm = str(d.get("Name") or "Suhu").split("/")[-1]
                        hasil.append({"label": nm[:24], "value": round(v, 1)})
            if hasil:
                self._temps_note = ""
                return hasil
        # 2) Thermal zone ACPI (butuh hak admin, tidak selalu tersedia)
        data = ps_json("Get-CimInstance -Namespace root/WMI -ClassName MSAcpi_ThermalZoneTemperature", 3.0)
        if data:
            for d in data:
                try:
                    v = float(d.get("CurrentTemperature"))
                except Exception:
                    continue
                c = v / 10.0 - 273.15
                if 0 < c < 120:
                    nm = str(d.get("InstanceName") or "ThermalZone").split("\\")[-1]
                    hasil.append({"label": nm[:24], "value": round(c, 1)})
        if hasil:
            self._temps_note = ""
            return hasil
        # v1.7: pesan sesuai penyebab yang sebenarnya, bukan tebak-tebakan
        sebab = SUHU_SEBAB or alasan
        if sebab == "dotnet":
            self._temps_note = ("Sensor suhu butuh .NET Framework 4.7.2 - unduh & "
                                "pasang gratis dari dotnet.microsoft.com (cari "
                                ".NET Framework 4.7.2, pilih Runtime), lalu "
                                "jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "unduh":
            self._temps_note = ("File sensor suhu belum bisa diunduh - internet "
                                "di PC ini belum siap. Akan dicoba lagi otomatis "
                                "tiap beberapa menit; suhu menyusul begitu "
                                "internet siap.")
        elif sebab == "kosong":
            self._temps_note = ("LibreHardwareMonitor aktif tapi belum ada sensor "
                                "yang terbaca. Bila diminta memasang PawnIO klik "
                                "OK lalu tunggu 1-2 menit; bila tetap kosong, "
                                "periksa antivirus dan Isolasi Inti / Core "
                                "Isolation di Windows Security (kadang memblokir "
                                "driver pembaca suhu) lalu jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "sandi":
            self._temps_note = ("LibreHardwareMonitor aktif tapi pengaturannya tidak "
                                "cocok - sedang diperbaiki otomatis. Bila lebih "
                                "dari 10 menit masih begini: klik panah di pojok "
                                "kanan bawah, klik kanan ikon LibreHardwareMonitor, "
                                "pilih Exit, lalu jalankan MULAI_CEK_PC.bat lagi.")
        elif sebab == "restart":
            self._temps_note = ("Sensor suhu macet: LibreHardwareMonitor tidak "
                                "bisa dinyalakan ulang otomatis. Klik panah di "
                                "pojok kanan bawah layar, klik kanan ikon "
                                "LibreHardwareMonitor, pilih Exit, lalu jalankan "
                                "MULAI_CEK_PC.bat lagi.")
        elif alasan == "mati":
            self._temps_note = ("Sensor suhu sedang dinyalakan - klik YES pada "
                                "jendela izin Windows bila muncul; suhu menyusul "
                                "1-2 menit setelah itu. Bila pesan ini terus "
                                "muncul: tutup ikon LibreHardwareMonitor di "
                                "system tray (klik kanan, Exit) lalu jalankan "
                                "MULAI_CEK_PC.bat lagi.")
        else:
            self._temps_note = ("Sensor suhu belum terbaca. Jalankan MULAI_CEK_PC.bat "
                                "di PC, klik Yes pada izin Windows, dan OK jika "
                                "diminta memasang PawnIO.")
        return hasil

    def _saring_suhu_macet(self, temps):
        """v1.14.4: buang sensor suhu yang "macet" dari daftar tampilan.

        Pin suhu motherboard yang tidak tersambung apa pun (paling
        sering "Temperature #3" dst. dari chip Nuvoton/NCT) melapor
        angka tetap - biasanya 90-an derajat - padahal tidak mengukur
        kenyataan. Sensor yang selama SUHU_MACET_BACA pembacaan
        berturut-turut bernilai sama persis DAN nilainya >=
        SUHU_MACET_MIN dianggap macet dan disembunyikan dari kartu
        Suhu, laporan, dan siaga kesehatan. Begitu nilainya benar-benar
        berubah, sensor dianggap hidup lagi dan langsung dimunculkan -
        suhu sungguhan tidak pernah hilang lama.
        """
        hasil = []
        for t in temps:
            d = self._temps_macet.setdefault(
                t["label"], {"nilai": None, "sama": 0, "macet": False})
            if d["nilai"] == t["value"]:
                d["sama"] += 1
            else:
                if d["macet"]:
                    d["macet"] = False
                    log("[i] Sensor suhu %s kembali hidup (nilainya berubah) "
                        "- dimunculkan lagi." % t["label"])
                d["nilai"] = t["value"]
                d["sama"] = 1
            if d["macet"]:
                continue                      # sudah terbukti macet: lewati
            if d["sama"] >= SUHU_MACET_BACA and t["value"] >= SUHU_MACET_MIN:
                d["macet"] = True
                log("[i] Sensor suhu %s disembunyikan: selalu %s derajat "
                    "tanpa pernah berubah - kemungkinan besar pin yang "
                    "tidak tersambung, bukan suhu sungguhan."
                    % (t["label"], t["value"]))
                continue
            hasil.append(t)
        if not hasil and temps:
            self._temps_note = ("sensor terbaca tapi nilainya tidak pernah "
                                "berubah (macet) - disembunyikan; menunggu "
                                "sensor yang benar-benar hidup")
        return hasil

    def saat_coba_suhu(self, kosong):
        """v1.8: jadwal percobaan menyalakan sensor - tidak berhenti di 3x.

        Percobaan pada pembacaan ke-2 (+-1 menit), ke-22 dan ke-42, lalu
        setiap 120 pembacaan (+-1 jam) - bila jendela izin Windows tadi
        terlewat, sensor tetap dicoba lagi tanpa harus me-restart program.
        """
        return kosong in (2, 22, 42) or (kosong > 42 and (kosong - 42) % 120 == 0)

    def temp_loop(self):
        kosong = 0        # jumlah pembacaan suhu kosong berturut-turut (v1.7)
        while True:
            try:
                mentah = self.read_temperatures()
            except Exception:
                mentah = []
            # v1.14.4: sensor "macet" (nilai tak pernah berubah) disembunyikan
            # dari tampilan/laporan/siaga. Keberadaannya tetap dihitung
            # sebagai "sensor terbaca" (LHM hidup), jadi tidak memicu usaha
            # menyalakan ulang sensor.
            self._temps = self._saring_suhu_macet(mentah)
            # v1.7: suhu kosong di Windows dipulihkan sendiri: +-1 menit
            # setelah menyala, lalu tiap +-10 menit, maksimal 3 kali per
            # sesi (setiap percobaan bisa memunculkan jendela izin Windows
            # - memang harus diklik YES supaya sensor boleh dibaca).
            # v1.7.1: bila file sensor belum terunduh (penyebab paling
            # sering: internet PC belum siap saat program menyala),
            # unduhan dicoba lagi tiap +-2,5 menit TANPA batas dan
            # tanpa jendela izin; begitu file jadi, jadwal menyalakan
            # sensor dimulai dari baru.
            if IS_WINDOWS and not mentah:
                kosong += 1
                try:
                    if not os.path.isfile(LHM_EXE):
                        if kosong % 5 == 2 and setup_suhu(otomatis=True,
                                                         hanya_siapkan=True):
                            log("[ok] File sensor suhu selesai disiapkan - "
                                "menyalakannya otomatis...")
                            kosong = 0   # file siap: jadwal nyalakan mulai baru
                    elif self.saat_coba_suhu(kosong):
                        setup_suhu(otomatis=True)
                except Exception:
                    pass
            else:
                kosong = 0
            time.sleep(TEMP_INTERVAL)

    # ---------------------------------------------------------- kesehatan
    def kesehatan_loop(self):
        """v1.12: kumpulkan status kesehatan seluruh komponen tiap menit.

        Berjalan di thread sendiri karena pembacaan kesehatan disk
        fisik / GPU / internet bisa memakan beberapa detik - statistik
        dan dashboard tidak pernah ikut menunggu.
        """
        time.sleep(4.0)          # tunggu data dasar (CPU/RAM) terkumpul
        while True:
            try:
                self.kesehatan = susun_kesehatan(self.snapshot())
            except Exception as e:
                try:
                    log("[!] pemeriksaan kesehatan gagal: %r" % (e,))
                except Exception:
                    pass
            time.sleep(SEHAT_INTERVAL)

    # ------------------------------------------------ agen perbaikan
    def perbaikan_loop(self):
        """v1.13: AGEN PERBAIKAN - memperbaiki PC saat kritis (thread).

        Memeriksa kesimpulan kesehatan tiap 1 menit. Komponen yang
        kritis dan BISA diperbaiki dari dalam (RAM, CPU, suhu, disk
        nyaris penuh) ditangani bertahap - selalu yang paling halus
        dulu. Komponen yang tidak bisa diperbaiki program (disk fisik
        rusak, GPU bermasalah, baterai tua, jaringan) tetap dikawal
        oleh siaga Telegram seperti v1.12, tidak dipaksa.
        """
        time.sleep(15.0)         # tunggu kesehatan pertama terkumpul
        while True:
            try:
                self._perbaikan_putaran()
            except Exception as e:
                try:
                    log("[!] agen perbaikan: %r" % (e,))
                except Exception:
                    pass
            time.sleep(PERBAIKAN_INTERVAL)

    def _pb_status_semua(self, cfg):
        """Perbarui self.perbaikan dari config (untuk dashboard)."""
        hari = time.strftime("%Y-%m-%d")
        if self.perbaikan.get("hari") != hari:
            self.perbaikan.update({"hari": hari, "jumlah": 0, "ditutup": 0,
                                   "riwayat": []})
            self._pb_tutup_nama = {}
        self.perbaikan["aktif"] = cfg.get("aktif", "on").strip().lower() != "off"
        self.perbaikan["tutup_program"] = (cfg.get("tutup_program", "on")
                                           .strip().lower() != "off")
        self.perbaikan["status"] = ("siaga" if self.perbaikan["aktif"]
                                    else "nonaktif")

    def _pb_catat(self, tindakan, detail, ke_telegram=True):
        """Catat satu tindakan agen: log + dashboard + Telegram."""
        now = time.time()
        info = {"ts": now, "tindakan": tindakan, "detail": detail[:300]}
        self.perbaikan["terakhir"] = info
        self.perbaikan["jumlah"] = int(self.perbaikan.get("jumlah", 0)) + 1
        riwayat = list(self.perbaikan.get("riwayat") or [])
        riwayat.insert(0, info)
        self.perbaikan["riwayat"] = riwayat[:6]
        self._pb_aksi_t = now
        jam = time.strftime("%H:%M")
        log("[A] Agen Perbaikan %s - %s" % (jam, detail))
        if ke_telegram:
            kirim_telegram("[CekPC] AGEN PERBAIKAN %s bertindak (%s)\n%s: %s"
                           % (tag_nama(), jam, tindakan, detail))

    def _pb_izin_tutup(self, nama, cfg):
        """Pagar pengaman dasar sebelum menutup program (config & jeda)."""
        if not self.perbaikan["tutup_program"]:
            return False, "mode tutup program dimatikan di config_perbaikan.txt"
        if int(self.perbaikan.get("ditutup", 0)) >= PERBAIKAN_TUTUP_MAKS:
            return False, "batas harian menutup program sudah tercapai"
        terakhir = self._pb_tutup_nama.get(nama.lower(), 0.0)
        if time.time() - terakhir < PERBAIKAN_TUTUP_JEDA:
            return False, ("program %s baru saja ditutup agen "
                           "(jeda 1 jam per program)" % nama)
        return True, ""

    # ------------------------- v1.14.3: pintar memilih korban
    def app_baru_dipakai(self, nama):
        """True bila program ini MASIH DIPAKAI: jendelanya sedang aktif,
        atau terakhir dipakai kurang dari 3,5 jam lalu. Program begini
        TIDAK PERNAH ditutup agen - paling jauh memorinya dipangkas dan
        prioritasnya diturunkan."""
        k = (nama or "").lower()
        fokus = (getattr(self, "_fokus_nama", "") or "").lower()
        if fokus and fokus == k:
            return True                     # sedang dipakai SEKARANG
        d = (getattr(self, "pemakaian", None) or {}).get(k)
        if not d:
            return False        # belum pernah tercatat dipakai sejak program jalan
        return time.time() - d.get("terakhir", 0.0) < DIPAKAI_JENDELA

    def app_rutin(self, nama):
        """True bila program ini rutin dipakai: total >= 30 menit, atau
        aktif >= 5 menit di >= 2 hari berbeda. Menutup program begini
        butuh persetujuan lewat Telegram (v1.14.3). Belum ada data
        pemakaian juga dianggap rutin - lebih aman bertanya dulu."""
        d = (getattr(self, "pemakaian", None) or {}).get((nama or "").lower())
        if not d:
            return True
        menit = d.get("menit") or {}
        total = sum(menit.values())
        hari = sum(1 for v in menit.values() if v >= 5)
        return total >= RUTIN_MENIT_MIN or hari >= RUTIN_HARI_MIN

    def _pb_boleh_tutup(self, nama, cfg):
        """(izin, sebab, minta_setuju) - gerbang pintar v1.14.3.

        izin=True        : boleh ditutup langsung (jarang dipakai).
        minta_setuju=True: program rutin - minta persetujuan Telegram
                           dulu (pemanggil mengirim permintaannya).
        keduanya False   : tidak boleh ditutup (masih dipakai / ditolak /
                           sedang menunggu jawaban / pagar pengaman).
        """
        izin, sebab = self._pb_izin_tutup(nama, cfg)
        if not izin:
            return False, sebab, False
        # 1) masih dipakai (< 3,5 jam / jendela aktif): tidak pernah ditutup
        if self.app_baru_dipakai(nama):
            return False, ("program %s masih dipakai (dipakai baru-baru ini, "
                           "kurang dari 3,5 jam) - tidak akan ditutup, "
                           "cukup dipangkas/diturunkan prioritasnya" % nama), False
        # 2) rutin dipakai: minta persetujuan Telegram dulu
        if self.app_rutin(nama):
            if time.time() - self._pb_ditolak.get(nama.lower(), 0.0) \
                    < SETUJU_DITOLAK_JEDA:
                return False, ("penutupan %s sudah ditolak lewat Telegram "
                               "(diingat 6 jam)" % nama), False
            tunggu = self._pb_setuju
            if tunggu and not tunggu.get("selesai"):
                return False, ("masih menunggu jawaban persetujuan untuk "
                               "program %s" % tunggu.get("nama", "-")), False
            return False, "program %s rutin dipakai" % nama, True
        # 3) jarang dipakai / bukan rutinitas: boleh ditutup sendiri
        return True, "", False

    def _pb_minta_setuju(self, nama, alasan):
        """v1.14.3: kirim permintaan izin menutup program rutin ke Telegram."""
        d = (self.pemakaian or {}).get(nama.lower()) or {}
        lama = ""
        if d.get("terakhir"):
            jam = int((time.time() - d["terakhir"]) // 3600)
            lama = " (terakhir dipakai %d jam lalu)" % jam
        self._pb_setuju = {"nama": nama, "ts": time.time(),
                           "alasan": alasan, "selesai": False}
        pesan = ("[CekPC] AGEN PERBAIKAN %s meminta izin MENUTUP program.\n"
                 "Keadaan PC : %s\n"
                 "Program    : %s%s - rutin dipakai, jadi tidak ditutup "
                 "tanpa izin Anda.\n"
                 "Balas YA untuk mengizinkan ditutup, atau TIDAK untuk "
                 "membiarkannya jalan.\n"
                 "(tanpa jawaban dalam 30 menit: tidak ditutup)"
                 % (tag_nama(), alasan, nama, lama))
        if kirim_telegram(pesan):
            log("[A] Menunggu persetujuan Telegram untuk menutup %s..." % nama)
        else:
            # pesan izin tidak terkirim: jangan menutup apa pun (paling aman)
            self._pb_setuju = None
            log("[A] Permintaan izin menutup %s gagal terkirim - tidak "
                "ditutup." % nama)

    def _pb_jawab_setuju(self, setuju):
        """Terima jawaban YA/TIDAK dari Telegram lalu bertindak."""
        s = self._pb_setuju
        if not s or s.get("selesai"):
            return
        s["selesai"] = True
        nama = s["nama"]
        if setuju:
            pids = cari_semua_pid(nama)
            if not pids:
                log("[A] %s sudah tidak berjalan - tidak perlu ditutup." % nama)
                return
            for pid in pids:
                tutup_proses(pid)
            self._pb_tutup_nama[nama.lower()] = time.time()
            self.perbaikan["ditutup"] = int(self.perbaikan.get("ditutup", 0)) + 1
            self._pb_catat("menutup program (disetujui lewat Telegram)",
                           "%s - disetujui lewat Telegram; %d prosesnya "
                           "ditutup. Sebab: %s"
                           % (nama, len(pids), s.get("alasan") or "-"))
        else:
            self._pb_ditolak[nama.lower()] = time.time()
            log("[A] Penutupan %s DITOLAK lewat Telegram - dibiarkan jalan "
                "(tidak ditanya lagi selama 6 jam)." % nama)
            kirim_telegram("[CekPC] Baik - %s dibiarkan tetap berjalan."
                           % nama)

    def setuju_poll(self):
        """Cek balasan YA/TIDAK untuk permintaan izin (dipanggil
        telegram_loop tiap 15 detik - bukan thread sendiri, supaya tidak
        pernah bentrok dengan pendengar lain)."""
        s = self._pb_setuju
        if not s or s.get("selesai"):
            return
        if time.time() - s["ts"] > SETUJU_TIMEOUT:
            s["selesai"] = True
            log("[A] Izin menutup %s hangus tanpa jawaban (30 menit) - "
                "tidak ditutup." % s["nama"])
            return
        if not (TG["on"] and TG["token"]):
            return
        try:
            hasil = telegram_getupdates(TG["token"], self._pb_setuju_offset, 0)
        except Exception:
            return
        for u in hasil.get("result") or []:
            self._pb_setuju_offset = max(self._pb_setuju_offset,
                                         u.get("update_id", 0) + 1)
            m = u.get("message") or u.get("channel_post") or {}
            chat = (m.get("chat") or {}).get("id")
            if chat is None or str(chat) != str(TG["chat"] or ""):
                continue                    # bukan dari chat kita
            if m.get("date", 0) < s["ts"] - 5:
                continue                    # pesan lama (sebelum diminta)
            teks = (m.get("text") or "").strip().upper()
            if teks in ("YA", "Y", "YES", "1"):
                self._pb_jawab_setuju(True)
                return
            if teks in ("TIDAK", "T", "N", "NO", "0"):
                self._pb_jawab_setuju(False)
                return

    # ------------------------------------------------ fokus pemakaian
    def fokus_loop(self):
        """v1.14.3: catat program mana yang sedang dipakai (jendela aktif).

        Tiap +-20 detik dibaca jendela yang sedang aktif (cepat, langsung
        dari Windows). Menit pemakaiannya diakumulasi per program dan
        disimpan ke pemakaian_aplikasi.json - bahan Agen Perbaikan untuk
        membedakan program yang masih dipakai / rutin / jarang dipakai.
        """
        simpan_t = time.time()
        while True:
            try:
                nama = proses_fokus()
                now = time.time()
                if nama:
                    self._fokus_nama = nama
                    if nama != self._fokus_acc_nama:
                        self._fokus_acc_nama = nama
                        self._fokus_acc = 0
                    self._fokus_acc += FOKUS_INTERVAL
                    menit = 0
                    if self._fokus_acc >= 60:
                        menit = int(self._fokus_acc // 60)
                        self._fokus_acc -= menit * 60
                    pemakaian_catat(self.pemakaian, nama, now, menit=menit)
                else:
                    self._fokus_nama = ""
                if now - simpan_t >= PEMAKAIAN_SIMPAN:
                    simpan_t = now
                    pemakaian_simpan(self.pemakaian)
            except Exception:
                pass
            time.sleep(FOKUS_INTERVAL)

    def _pb_konteks_analisa(self, nama):
        """Sedikit data 24 jam untuk menyertai pesan tindakan."""
        try:
            rinci = analisa_rinci(self.analisa)
            d = rinci.get(nama)
            if d and d["n"]:
                return (" (data 24 jam: rata CPU %.0f%%, RAM %s, aktif %d jam)"
                        % (d["cpu_jum"] / d["n"],
                           fmt_size(d["mem_jum"] / d["n"]), d["aktif_jam"]))
        except Exception:
            pass
        return ""

    def _perbaikan_putaran(self):
        """Satu putaran pemeriksaan agen perbaikan (dipanggil tiap menit)."""
        cfg = baca_config_perbaikan()
        self._pb_status_semua(cfg)
        if not self.perbaikan["aktif"]:
            return                          # agen dimatikan lewat config
        kh = self.kesehatan or {}
        if not kh.get("komponen"):
            return                          # data kesehatan belum ada
        ekstra = _lindungi_ekstra(cfg)
        status = {k["nama"]: k["status"] for k in kh["komponen"]}

        # hitung berapa lama tiap komponen kritis berturut-turut
        for nama in status:
            if status[nama] == "crit":
                self._pb_kritis[nama] = self._pb_kritis.get(nama, 0) + 1
            else:
                self._pb_kritis[nama] = 0

        try:
            jeda_menit = float(cfg.get("jeda_menit") or 5)
        except ValueError:
            jeda_menit = 5.0            # salah tulis di config: pakai bawaan
        jeda = max(60.0, jeda_menit * 60.0)
        bisa_aksi = (time.time() - self._pb_aksi_t) >= jeda
        teks = {k["nama"]: k["teks"] for k in kh["komponen"]}

        def sasaran(mode):
            return cari_proses_sasaran(mode, ekstra)

        # ---- 1) RAM kritis: pangkas -> prioritas -> tutup
        if status.get("RAM") == "crit":
            bukti = self._pb_kritis.get("RAM", 0)
            nama, pid, nilai = sasaran("ram")
            if nama and bisa_aksi:
                if bukti >= PERBAIKAN_BUKTI:
                    izin, sebab, minta = self._pb_boleh_tutup(nama, cfg)
                    if minta:
                        self._pb_minta_setuju(
                            nama, "RAM %s tetap kritis %d menit terakhir, "
                            "penyebabnya %s (memakai %s)"
                            % (teks.get("RAM", "-"), bukti, nama,
                               fmt_size(nilai)))
                        return
                    if izin:
                        if tutup_proses(pid):
                            self._pb_tutup_nama[nama.lower()] = time.time()
                            self.perbaikan["ditutup"] = \
                                int(self.perbaikan.get("ditutup", 0)) + 1
                            self._pb_catat(
                                "menutup program",
                                "RAM %s tetap kritis %d menit terakhir - "
                                "menutup %s (PID %d, memakai %s, jarang "
                                "dipakai)%s"
                                % (teks.get("RAM", "-"), bukti, nama, pid,
                                   fmt_size(nilai),
                                   self._pb_konteks_analisa(nama)))
                            return
                        else:
                            self._pb_catat(
                                "gagal menutup",
                                "RAM kritis - %s (PID %d) tidak bisa "
                                "ditutup (tanpa izin); dicoba lagi nanti"
                                % (nama, pid), ke_telegram=False)
                    else:
                        log("[A] Menutup %s ditahan: %s" % (nama, sebab))
                # tahap awal: pangkas working set (tanpa menutup)
                try:
                    vm_awal = psutil.virtual_memory().percent
                except Exception:
                    vm_awal = None
                sukses = pangkas_ram_proses(pid)
                if sukses:
                    time.sleep(2.0)
                    try:
                        vm_akhir = psutil.virtual_memory().percent
                    except Exception:
                        vm_akhir = None
                    turun = (vm_awal is not None and vm_akhir is not None
                             and vm_awal - vm_akhir >= 1.0)
                    self._pb_catat(
                        "memangkas memori",
                        "RAM %s - memangkas memori %s (PID %d, %s) "
                        "tanpa menutupnya%s"
                        % (teks.get("RAM", "-"), nama, pid, fmt_size(nilai),
                           (" - RAM %.0f%% -> %.0f%%" % (vm_awal, vm_akhir))
                           if turun else ""),
                        ke_telegram=turun)   # kabar Telegram hanya bila memang membantu
                    return
                if bukti >= 2:
                    if turunkan_prioritas(pid) is True:
                        self._pb_catat(
                            "menurunkan prioritas",
                            "RAM %s tetap tinggi - prioritas %s "
                            "(PID %d) diturunkan supaya tidak "
                            "mengganggu program lain"
                            % (teks.get("RAM", "-"), nama, pid))
                        return

        # ---- 2) Suhu kritis: redakan sumber panas (CPU terberat)
        if status.get("Suhu") == "crit":
            bukti = self._pb_kritis.get("Suhu", 0)
            nama, pid, nilai = sasaran("cpu")
            if nama and bisa_aksi:
                if bukti >= PERBAIKAN_BUKTI and nilai >= 5.0:
                    izin, sebab, minta = self._pb_boleh_tutup(nama, cfg)
                    if minta:
                        self._pb_minta_setuju(
                            nama, "Suhu %s tak kunjung turun %d menit, "
                            "sumber panas terbesar %s (CPU %.0f%%)"
                            % (teks.get("Suhu", "-"), bukti, nama, nilai))
                        return
                    if izin and tutup_proses(pid):
                        self._pb_tutup_nama[nama.lower()] = time.time()
                        self.perbaikan["ditutup"] = \
                            int(self.perbaikan.get("ditutup", 0)) + 1
                        self._pb_catat(
                            "menutup program",
                            "Suhu %s tak kunjung turun %d menit - menutup "
                            "%s (PID %d, CPU %s%%, jarang dipakai) selaku "
                            "sumber panas terbesar%s"
                            % (teks.get("Suhu", "-"), bukti, nama, pid,
                               "%.0f" % nilai,
                               self._pb_konteks_analisa(nama)))
                        return
                    if not izin:
                        log("[A] Menutup %s ditahan: %s" % (nama, sebab))
                if turunkan_prioritas(pid) is True:
                    self._pb_catat(
                        "menurunkan prioritas",
                        "Suhu %s - prioritas %s (PID %d, CPU %s%%) "
                        "diturunkan supaya PC mendingin"
                        % (teks.get("Suhu", "-"), nama, pid,
                           "%.0f" % nilai))
                    return

        # ---- 3) CPU kritis: prioritas -> tutup
        if status.get("CPU") == "crit":
            bukti = self._pb_kritis.get("CPU", 0)
            nama, pid, nilai = sasaran("cpu")
            if nama and bisa_aksi and nilai >= 5.0:
                if bukti >= PERBAIKAN_BUKTI:
                    izin, sebab, minta = self._pb_boleh_tutup(nama, cfg)
                    if minta:
                        self._pb_minta_setuju(
                            nama, "CPU %s tetap kritis %d menit, penyebabnya "
                            "%s (CPU %.0f%%)"
                            % (teks.get("CPU", "-"), bukti, nama, nilai))
                        return
                    if izin:
                        if tutup_proses(pid):
                            self._pb_tutup_nama[nama.lower()] = time.time()
                            self.perbaikan["ditutup"] = \
                                int(self.perbaikan.get("ditutup", 0)) + 1
                            self._pb_catat(
                                "menutup program",
                                "CPU %s tetap kritis %d menit - menutup "
                                "%s (PID %d, CPU %s%%, jarang dipakai)%s"
                                % (teks.get("CPU", "-"), bukti, nama, pid,
                                   "%.0f" % nilai,
                                   self._pb_konteks_analisa(nama)))
                            return
                    else:
                        log("[A] Menutup %s ditahan: %s" % (nama, sebab))
                if turunkan_prioritas(pid) is True:
                    self._pb_catat(
                        "menurunkan prioritas",
                        "CPU %s - prioritas %s (PID %d, CPU %s%%) "
                        "diturunkan; program lain tetap lancar"
                        % (teks.get("CPU", "-"), nama, pid,
                           "%.0f" % nilai))
                    return

        # ---- 4) Penyimpanan kritis: bersihkan file sementara
        if status.get("Penyimpanan") == "crit":
            hari = time.strftime("%Y-%m-%d")
            if self._pb_bersih_hari != hari and bisa_aksi:
                self._pb_bersih_hari = hari
                bebaskan, jumlah = bersihkan_temp()
                if jumlah:
                    self._pb_catat(
                        "membersihkan file sementara",
                        "Disk %s - %d file sementara berumur > 7 hari "
                        "dihapus, %s dibebaskan"
                        % (teks.get("Penyimpanan", "-"), jumlah,
                           fmt_size(bebaskan)))
                else:
                    self._pb_catat(
                        "membersihkan file sementara",
                        "Disk %s - tidak ada file sementara tua yang bisa "
                        "dihapus; perlu Anda yang memindah/menghapus "
                        "isi disk secara manual"
                        % teks.get("Penyimpanan", "-"), ke_telegram=False)
                return

    # ---------------------------------------------------------- disk
    def read_disks(self):
        out = []
        seen = set()
        try:
            parts = psutil.disk_partitions(all=False)
            if not parts:
                parts = psutil.disk_partitions(all=True)
        except Exception:
            return out
        for part in parts:
            if "cdrom" in part.opts or not (part.device or part.mountpoint):
                continue
            if part.mountpoint in seen:
                continue
            try:
                u = psutil.disk_usage(part.mountpoint)
            except Exception:
                continue
            if u.total <= 0:
                continue
            seen.add(part.mountpoint)
            label = part.device.rstrip("\\/") if IS_WINDOWS else (part.mountpoint or part.device)
            out.append({"device": label, "total": u.total, "used": u.used,
                        "percent": u.percent})
        return out

    # ---------------------------------------------------------- proses
    def read_processes(self):
        """Aplikasi terberat yang sedang jalan SEKARANG (live) + agregat
        per nama proses untuk analisa 24 jam.

        v1.14: dulu daftar ini disusun per PROSES (chrome.exe bisa
        muncul 5-6 baris dengan angka kecil-kecil sehingga tampak
        seperti riwayat yang tidak berubah). Sekarang satu baris per
        APLIKASI: semua proses bernama sama dijumlah, jumlah prosesnya
        tertulis ("chrome (5)"), dan angka CPU-nya dibagi jumlah inti
        CPU jadi persen dari total PC - persis seperti Task Manager.
        Agregat analisa 24 jam tetap per nama proses utuh (dengan
        .exe) supaya data lama dan Agen Analisis tidak terganggu.

        v1.14.3: tabel aplikasinya disimpan (self._live_apl) supaya
        daftar live "Terbanyak RAM" bisa disusun dari bahan yang sama
        tanpa membaca proses dua kali."""
        aplikasi = {}    # nama kecil -> [nama tampil, cpu, mem, proses]
        agregat = {}
        try:
            it = psutil.process_iter(["pid", "name"])
        except Exception:
            return []
        for p in it:
            try:
                if p.pid == 0:
                    continue
                nama = p.info.get("name") or "?"
                cpu = p.cpu_percent(interval=None)   # 0.0 pada pemanggilan pertama
                mem = p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied,
                    psutil.ZombieProcess):
                continue
            except Exception:
                continue
            kunci = nama.lower()
            if "system idle process" in kunci or kunci == "idle":
                continue                      # bukan beban nyata
            a = agregat.setdefault(kunci, {"cpu": 0.0, "mem": 0})
            a["cpu"] += cpu
            a["mem"] += mem
            # v1.14: satu baris per APLIKASI - "Chrome.EXE" & "chrome.exe"
            # jadi satu baris "chrome"
            tampil = nama.rsplit(".", 1)[0].strip()[:28] or "?"
            k2 = tampil.lower()
            r = aplikasi.get(k2)
            if r is None:
                aplikasi[k2] = r = [tampil, 0.0, 0, 0]
            r[1] += cpu
            r[2] += mem
            r[3] += 1
        self._agregat_proses = agregat
        self._live_apl = aplikasi          # v1.14.3: bahan live_ram()
        baris = sorted(aplikasi.values(),
                       key=lambda r: (r[1], r[2]), reverse=True)[:10]
        ncpu = max(1, getattr(self, "_ncpu", 1) or 1)
        return [{"name": r[0], "cpu": round(r[1] / ncpu, 1),
                 "mem": r[2], "n": r[3]} for r in baris]

    def live_ram(self):
        """v1.14.3: aplikasi TERBANYAK RAM yang sedang jalan (live).

        Bahan mentahnya sama dengan read_processes (satu baris per
        aplikasi, semua proses bernama sama dijumlah); bedanya hanya
        urutan: daftar ini diurut menurut pemakaian RAM, jadi yang
        terlihat adalah aplikasi pemakan memori terbesar SAAT INI.
        v1.14.3: memuat 5 teratas saja (permintaan pengguna) - daftar
        CPU tetap 10.
        """
        apl = getattr(self, "_live_apl", None) or {}
        baris = sorted(apl.values(), key=lambda r: r[2], reverse=True)[:5]
        ncpu = max(1, getattr(self, "_ncpu", 1) or 1)
        return [{"name": r[0], "cpu": round(r[1] / ncpu, 1),
                 "mem": r[2], "n": r[3]} for r in baris]

    def live_gpu(self):
        """v1.14.3: aplikasi TERBERAT GPU yang sedang jalan (live).

        Sumbernya pembacaan counter "GPU Engine" TERAKHIR oleh
        gpu_loop (tiap +-GPU_INTERVAL detik) - bukan tiap tick 2
        detik, karena pembacaannya lewat PowerShell yang lambat.
        Jam pembacaannya ikut dikirim (gpu_ts) supaya kartu bisa
        menuliskannya - tetap terlihat hidup dan jujur.
        v1.14.3: memuat 5 teratas saja (permintaan pengguna).
        """
        g = getattr(self, "_gpu", None) or {}
        apl = g.get("apl") or {}
        baris = sorted(apl.values(), key=lambda r: r[1], reverse=True)[:5]
        return [{"name": r[0], "gpu": r[1], "n": r[2]} for r in baris]

    def gpu_loop(self):
        """v1.14.3: baca pemakaian GPU per aplikasi di thread sendiri.

        Pembacaan lewat PowerShell butuh 1-3 detik; kalau dilakukan
        di tick 2 detik, dashboard bisa tersendat. Thread ini membaca
        tiap GPU_INTERVAL detik dan menyimpan hasil TERAKHIR untuk
        dipakai semua tick. Bila pembacaan gagal, data lama tetap
        dipakai selama masih segar (< 90 detik) supaya kartu tidak
        berkedip; setelah itu catatan kegagalannya yang ditampilkan.
        """
        while True:
            try:
                h = baca_gpu_proses()
            except Exception as e:
                log("[!] baca GPU per aplikasi gagal: %r" % (e,))
                h = None
            if h is not None:
                if h.get("apl") or \
                        time.time() - self._gpu.get("t", 0.0) > 90.0:
                    self._gpu = h
            time.sleep(GPU_INTERVAL)

    # ---------------------------------------------------------- alamat
    def update_address(self):
        """Tulis ulang alamat_ip.txt + QR bila IP atau alamat internet berubah."""
        ip = local_ip()
        key = (ip, TUNNEL_URL)
        # v1.8: alamat yang harus sampai ke Telegram dicatat di sini;
        # pengirimannya dikerjakan telegram_loop di thread terpisah,
        # jadi jaringan yang lambat tidak pernah menahan statistik.
        telegram_alamat(ip)
        terkirim = (not TG["on"]) or (TG["last_key"] == key)
        if key == self._addr_key and os.path.isfile(ADDR_FILE) and terkirim:
            return
        if ip != self.ip:
            log("[i] Alamat IP berubah: %s -> %s" % (self.ip, ip))
            self.ip = ip
        write_address_file(ip)
        save_qr(TUNNEL_URL or "http://%s:%d" % (ip, PORT))
        self._addr_key = key

    # ---------------------------------------------------------- tick
    def _tick(self):
        now = time.time()
        cpu = psutil.cpu_percent(interval=None)
        per = psutil.cpu_percent(interval=None, percpu=True)
        try:
            fr = psutil.cpu_freq()
            f_cur = fr.current if fr else None
        except Exception:
            f_cur = None
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()

        nio = psutil.net_io_counters()
        dt = max(0.1, now - self._net_t)
        down = max(0.0, (nio.bytes_recv - self._net_prev.bytes_recv) / dt)
        up = max(0.0, (nio.bytes_sent - self._net_prev.bytes_sent) / dt)
        self._net_prev, self._net_t = nio, now

        if now - self._last_disk >= DISK_INTERVAL:
            self._disks = self.read_disks()
            self._last_disk = now

        try:
            uptime = now - psutil.boot_time()
        except Exception:
            uptime = 0

        proses = self.read_processes()
        # v1.14.3: hasil pembacaan GPU per aplikasi terakhir (thread
        # gpu_loop) ikut dikirim untuk kartu "Terberat GPU" live
        gpu = getattr(self, "_gpu", None) or {}
        self.state = {
            "ts": now,
            "versi": __version__,     # v1.12.1: tampil di kaki dashboard
            "hostname": self.hostname,
            "os": self.os_name,
            "cpu_name": self.cpu_name,
            "cpu": {"percent": cpu, "per_core": per, "freq_mhz": f_cur},
            "ram": {"total": vm.total, "used": vm.total - vm.available,
                    "percent": vm.percent, "swap_percent": sw.percent},
            "disks": self._disks,
            "temps": self._temps,
            "temps_note": self._temps_note,
            "net": {"ip": self.ip, "down": down, "up": up},
            "uptime": uptime,
            "processes": proses,
            "proses_ram": self.live_ram(),   # v1.14.3: terbanyak RAM live
            "proses_gpu": self.live_gpu(),   # v1.14.3: terberat GPU live
            "gpu_catatan": gpu.get("catatan", ""),
            "gpu_ts": gpu.get("t", 0.0),
            "telegram": telegram_status(),   # v1.8: terlihat di dashboard
        }
        # v1.3: catat sampel ini untuk analisa 24 jam
        analisa_catat(self.analisa, self._agregat_proses, now)
        if now - self._analisa_simpan_t >= ANALISA_SIMPAN:
            self._analisa_simpan_t = now
            self.simpan_analisa()
        if now - self._last_hist >= HISTORY_INTERVAL:
            self.hist_t.append(int(now))
            self.hist_cpu.append(cpu)
            self.hist_ram.append(vm.percent)
            self._last_hist = now
            self.catat_menit(now, cpu, vm.percent)   # v1.7: grafik 24 jam

    def run(self):
        threading.Thread(target=self.temp_loop, daemon=True).start()
        threading.Thread(target=self.kesehatan_loop, daemon=True).start()
        # v1.13: AGEN PERBAIKAN - memperbaiki PC sendiri saat kritis
        threading.Thread(target=self.perbaikan_loop, daemon=True).start()
        # v1.14.3: pemakaian GPU per aplikasi (dibaca lambat -> thread
        # sendiri; hasil terakhirnya yang ditampilkan kartu live)
        threading.Thread(target=self.gpu_loop, daemon=True).start()
        # v1.14.3: catat program yang sedang dipakai (bahan agen perbaikan
        # memilih program mana yang boleh ditutup)
        threading.Thread(target=self.fokus_loop, daemon=True).start()
        while True:
            t0 = time.time()
            try:
                self.update_address()
            except OSError as e:
                log("[!] gagal menulis alamat_ip.txt: %s" % e)
            try:
                with self.lock:
                    self._tick()
                # v1.8: laporan harian Telegram dikirim telegram_loop
                # (thread khusus), bukan lagi dari sini
            except Exception as e:
                try:
                    log("[!] sampling error: %r" % (e,))
                except Exception:
                    pass
            time.sleep(max(0.2, SAMPLE_INTERVAL - (time.time() - t0)))

    def snapshot(self):
        with self.lock:
            return dict(self.state)

    def catat_menit(self, now, cpu, ram):
        """v1.7: akumulasi titik 5-detik ke ember menit untuk grafik 24 jam."""
        mid = int(now // HISTORY24_INTERVAL)
        if mid != self._m_id:
            self._tutup_menit()
            self._m_id = mid
            self._m_sum_cpu, self._m_sum_ram, self._m_cnt = cpu, ram, 1
        else:
            self._m_sum_cpu += cpu
            self._m_sum_ram += ram
            self._m_cnt += 1

    def _tutup_menit(self):
        """Simpan rata-rata menit yang sudah selesai ke penampung 24 jam."""
        if self._m_id is not None and self._m_cnt:
            self.hist_t24.append(int(self._m_id * HISTORY24_INTERVAL))
            self.hist_cpu24.append(self._m_sum_cpu / self._m_cnt)
            self.hist_ram24.append(self._m_sum_ram / self._m_cnt)

    def history(self):
        with self.lock:
            # v1.5: "now" = waktu PC saat ini, dipakai halaman web sebagai
            # patokan sumbu waktu agar grafik tetap benar walau jam HP
            # dan jam PC berbeda.
            # v1.7: dua rentang - "t/cpu/ram" (60 mnt, titik 5 detik) dan
            # "t24/cpu24/ram24" (24 jam, titik rata-rata per menit).
            hasil = {"now": int(time.time()),
                     "t": list(self.hist_t),
                     "cpu": [round(x, 1) for x in self.hist_cpu],
                     "ram": [round(x, 1) for x in self.hist_ram],
                     "t24": list(self.hist_t24),
                     "cpu24": [round(x, 1) for x in self.hist_cpu24],
                     "ram24": [round(x, 1) for x in self.hist_ram24]}
            # menit yang sedang berjalan ikut ditampilkan (sementara)
            # supaya ujung kanan grafik 24 jam tetap hidup
            if self._m_id is not None and self._m_cnt:
                hasil["t24"].append(int(self._m_id * HISTORY24_INTERVAL))
                hasil["cpu24"].append(round(self._m_sum_cpu / self._m_cnt, 1))
                hasil["ram24"].append(round(self._m_sum_ram / self._m_cnt, 1))
            return hasil

    def simpan_analisa(self):
        """Simpan data analisa ke file dan perbarui laporan_24jam.txt."""
        analisa_bersihkan(self.analisa, time.time())
        try:
            with open(ANALISA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.analisa, f)
        except OSError:
            pass
        # v1.13: AGEN ANALISIS - diagnosis "kenapa berat" diperbarui
        # bersamaan (diambil /api/analisa oleh dashboard)
        try:
            self.agen_analisis = analisa_kenapa(self.analisa, time.time())
        except Exception:
            pass
        try:
            teks = analisa_teks(analisa_ringkas(self.analisa, time.time()),
                                self.hostname)
            teks += analisa_kenapa_teks(self.agen_analisis)
            with open(LAPORAN_FILE, "w", encoding="utf-8") as f:
                f.write("Diperbarui : %s\n\n%s\n"
                        % (time.strftime("%Y-%m-%d %H:%M"), teks))
        except OSError:
            pass

    def laporan_harian(self):
        """Kirim laporan 24 jam ke Telegram sekali sehari (setelah jam 20)."""
        if not (TG["on"] and TG["siap"]):
            return
        kini = time.localtime()
        hari = time.strftime("%Y-%m-%d", kini)
        if kini.tm_hour < LAPOR_JAM or self.analisa.get("lapor_hari") == hari:
            return
        # v1.14.4: laporan Telegram kini singkat (3 teratas + sebab utamanya);
        # laporan lengkap tetap tersimpan di laporan_24jam.txt.
        teks = analisa_teks(analisa_ringkas(self.analisa, time.time()),
                            self.hostname, singkat=True)
        # v1.13: AGEN ANALISIS - kenapa program terberat jadi seberat itu
        teks += analisa_kenapa_teks(analisa_kenapa(self.analisa, time.time()),
                                    singkat=True)
        # v1.12: laporan harian membawa kesimpulan kesehatan komponen
        kh = self.kesehatan or {}
        if kh.get("komponen"):
            teks += "\n\nKesehatan PC : %s (%s)" % (
                {"ok": "SEHAT", "warn": "WASPADA", "crit": "KRITIS",
                 "na": "-"}.get(kh.get("status"), "-"),
                kh.get("ringkas") or "-")
        # v1.12.1: suhu tiap sensor + penanda warnanya (hijau/oranye/merah)
        baris_suhu = suhu_baris(self.snapshot().get("temps"))
        if baris_suhu:
            teks += "\nSuhu         : " + baris_suhu
        if kirim_telegram(teks):
            self.analisa["lapor_hari"] = hari
            self.simpan_analisa()


# ==================================================================
#  LANJUTAN PROGRAM: cek_pc_b.py (v1.10)
# ==================================================================
# Isi program yang panjang dibagi dua berkas supaya unduhan pembaruan
# tetap kecil dan andal: bagian inti ada di cek_pc.py (berkas ini) dan
# lanjutannya di cek_pc_b.py. Keduanya selalu diperbarui BERSAMA oleh
# sistem pembaruan; bagian kedua dimuat ke dalam namespace berkas ini,
# jadi perilaku programnya persis seperti berkas tunggal.
def pastikan_cek_pc_b(berkas_b=None, paksa=False):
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
        # v1.14.1: SELALU segar, bukan hanya mode paksa.
        kode = ambil_dari_repo("cek_pc_b.py", timeout=60.0, segarkan=True)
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
    return True


_berkas_b = os.path.join(BASE_DIR, "cek_pc_b.py")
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
        exec(compile(_f.read(), _berkas_b, "exec"))
except OSError as _e:
    sys.stderr.write("[X] Berkas cek_pc_b.py tidak ada di folder program (%s).\n"
                     "    Pasang ulang paket CekPC atau jalankan MULAI_CEK_PC.bat.\n"
                     % _e)
    sys.exit(1)
