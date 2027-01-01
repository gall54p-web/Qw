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
    jam tertentu (pembaruan/pemindaian), ledakan sesaat lalu tenang,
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
