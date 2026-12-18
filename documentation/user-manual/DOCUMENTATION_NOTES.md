# Catatan Dokumentasi — User Manual ALMEGA IT Ticketing System

Tanggal penyusunan: 18 Desember 2026
Versi dokumen: 1.0 (draf untuk ditinjau Divisi IT)
Versi aplikasi yang didokumentasikan: 1.1.1 (kode sumber di repo). Versi yang terpasang di Production **belum terverifikasi**.

## 1. Berkas yang dihasilkan

| Berkas | Isi |
|---|---|
| `USER_MANUAL_ALMEGA_IT_TICKETING_SYSTEM.docx` | Manual yang dapat diedit (daftar isi sudah terisi; di Word klik kanan daftar isi → *Update Field* setelah mengedit) |
| `USER_MANUAL_ALMEGA_IT_TICKETING_SYSTEM.pdf` | Manual siap bagikan, 68 halaman, A4 potret, Lampiran A lanskap |
| `SCREENSHOTS/production/P01–P03_*.png` | Screenshot Production (read-only, sudah disamarkan) |
| `SCREENSHOTS/lingkungan-uji/L01–L51_*.png` | Screenshot dari salinan lokal versi 1.1.1 dengan data demo |
| `DOCUMENTATION_ASSETS/D01_arsitektur-sistem.png`, `D02_alur-kerja-tiket.png` | Diagram arsitektur dan alur kerja tiket (Graphviz) |
| `DOCUMENTATION_ASSETS/logo-almega-it.png` | Logo dari `public/icons/icon-512.png` |
| `tools/build_manual.py`, `tools/finalize.py` | Skrip penyusun DOCX (python-docx) dan pengisi daftar isi + ekspor PDF (LibreOffice UNO) |

## 2. Metode

1. **Audit repositori.** Menu per role diambil dari `app/Support/Navigation.php`. Akses diperiksa di `routes/web.php` (middleware `role:`), di `app/Policies/*`, dan di service status/SLA/pengaturan. Batas unggah, rate limit, dan format ekspor dibaca dari kode.
2. **Inspeksi Production (read-only).** Inspeksi memakai Playwright/Chromium headless dan pengaman di browser:
   - Semua request selain `GET`/`HEAD` diblokir, kecuali `POST /login`.
   - `GET` yang punya efek samping juga diblokir: ekspor tiket, unduh laporan, PDF/PNG/cetak QR, lampiran, buka notifikasi, detail artikel KB (menambah jumlah dilihat), dan logout.
   - Tidak ada formulir yang disimpan.
   - Kredensial hanya diberikan lewat variabel lingkungan; tidak ada yang ditulis ke berkas.
   - Jeda ≥ 45 detik per halaman.
   - Setiap screenshot divalidasi: CSS termuat, sidebar berwarna, dan bukan halaman verifikasi.
3. **Penyamaran sebelum screenshot.**
   - Nama orang menjadi "Pengguna A/B/…".
   - Email, telepon, IP (v4/v6), token, dan koordinat ditutup.
   - Avatar diganti huruf "P", dan foto di area konten diburamkan.
   - Nama unit dan divisi **tidak** disamarkan karena bukan data pribadi.
4. **Lingkungan uji.** Kondisi yang memerlukan perubahan data diambil dari salinan lokal versi 1.1.1 dengan data demo (150+ tiket, 18 user), bukan database Production. Contohnya login gagal, wajib ganti password, laporan terkirim, konfirmasi penyelesaian, catatan internal, dan Lapor Cepat terkirim. Halaman yang tidak dapat diambil dari Production (lihat 3) juga diambil dari sini.
5. **Penyusunan dan QA.**
   - DOCX disusun dengan python-docx; daftar isi diisi dan PDF diekspor lewat LibreOffice.
   - Semua halaman PDF dirender ke gambar dan diperiksa: tidak ada gambar terpotong atau gepeng, tidak ada halaman kosong, nomor halaman "Halaman X dari Y" benar, dan daftar isi terisi.
   - Teks PDF/DOCX diperiksa untuk email, telepon, IP, token, dan kredensial: hasilnya nihil.

## 3. Kondisi Production saat inspeksi

**Pemeriksaan berhenti karena proteksi bot hosting.** Halaman ke-4 (`/it/tiket?status=NEW`) dijawab hosting dengan halaman verifikasi **"One moment, please..."** (HTTP 200, tanpa CSS). Satu diagnosis ulang setelah jeda 46 detik mendapat halaman yang sama. Sesuai aturan, saya tidak mencoba mengakalinya dan akses dihentikan. Atas keputusan pemilik sistem, halaman sisanya didokumentasikan dari lingkungan uji.

Yang terverifikasi di Production:

| Aspek | Hasil |
|---|---|
| Halaman login | Tampil normal, branding ALMEGA IT, warna #1b5434 |
| Login role IT Admin | Berhasil → `/it/dashboard` |
| Menu IT Admin | 10 menu IT + 7 menu Administrasi (sama dengan kode 1.1.1) |
| Dashboard | 3 tiket (Closed 3, lainnya 0), Melewati SLA 0, **16 unit aktif**, **3 user aktif** |
| Semua Tiket | 3 tiket; tombol Export Excel, pencarian, urutan, filter tersedia |

Jumlah login ke Production selama dokumentasi: inspeksi awal dan uji validasi CSS (beberapa login IT Admin), inspeksi utama (1 login IT Admin), dan diagnosis (1 login IT Admin). Setiap login tercatat sebagai `auth.login` di Audit Log serta memperbarui `last_login_at`/`last_login_ip`. Efek ini tidak dapat dihindari. Akun IT dan User **tidak** sempat dipakai login.

## 4. Perbandingan Production vs kode

| Hal | Kode / lingkungan uji | Production | Catatan |
|---|---|---|---|
| Jumlah unit aktif | 15 (seeder) | 16 | Ada 1 unit tambahan di Production (nama belum terverifikasi) |
| Menu IT Admin | 17 item | 17 item, sama | — |
| Tampilan login, dashboard, antrean | — | Sama | — |
| Versi aplikasi | 1.1.1 | Belum terverifikasi | Halaman System Settings tidak terjangkau |

## 5. Fitur terverifikasi vs belum terverifikasi

**Terverifikasi langsung di Production:** login, Dashboard IT (IT Admin), antrean Semua Tiket, dan menu IT Admin.

**Terverifikasi di lingkungan uji (versi 1.1.1, kode sama):**
- Seluruh modul User (Dashboard, Buat Laporan, Tiket Saya, Riwayat, Bantuan, Profil) dan modul IT (antrean berfilter, detail tiket, KB, Tanya AI, Analytics, Reports, Notifikasi).
- Modul Administrasi.
- Halaman publik QR, Lapor Cepat, dan Cek Status.
- Halaman 403 untuk IT→/admin dan User→/it.

**Belum Terverifikasi (ditandai di dokumen):**
- Versi aplikasi yang terpasang di Production.
- Nilai System Settings di Production: kontak IT (email/telepon/alamat), status Pusat Bantuan, status Asisten AI, Lapor Cepat aktif/tidak, No. HP wajib/tidak, dan auto-close.
- Nilai SLA di Production.
- Daftar 16 unit Production, jumlah artikel KB, dan daftar divisi.
- Apakah cron tugas terjadwal sudah berjalan di hosting, dan jadwal backup database/file.
- Tampilan menu role IT dan User di Production.

## 6. Temuan dan rekomendasi

1. **Nonaktifkan akun pemeriksaan** (role IT Admin, IT, User) atau ganti password-nya. Ketiga akun memakai password yang sama dan pendek.
2. **Username IT Admin mudah ditebak.** Pertimbangkan username yang tidak umum untuk akun berhak tinggi.
3. **Proteksi bot hosting** ("One moment, please...") muncul pada navigasi berurutan dalam sesi login. Bila pengguna asli juga sering melihatnya, tinjau sensitivitasnya di panel hosting.
4. **Kontak Tim IT** di System Settings perlu diisi (pada versi bawaan kosong) agar BAB 10 dapat dilengkapi.
5. **Judul tiket dapat memuat nama orang** (terlihat pola "Req. Bapak …"). Sarankan staf menulis judul tanpa nama.
6. Pastikan **cron** `schedule:run` tiap menit aktif. Bila belum, tekan *Jalankan Tugas Terjadwal Sekarang* secara berkala.
7. Pastikan **backup** database dan folder `storage` berjalan di hosting.
8. Setelah ditinjau, isi kolom *Ditinjau/Disetujui* pada Pengendalian Dokumen dan BAB 10.2.

## 7. Cara memperbarui dokumen

```bash
python3 documentation/user-manual/tools/build_manual.py      # OUT_DOCX=/path/raw.docx
/usr/bin/python3 documentation/user-manual/tools/finalize.py raw.docx OUT.docx OUT.pdf
```
`finalize.py` membutuhkan LibreOffice (`soffice`) dan binding Python UNO.
