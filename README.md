# Modern Creative Portfolio — UTS Pemrograman Web

Website Portfolio / CV Dinamis dengan backend Python Flask, frontend HTML/CSS/JavaScript, dan database SQLite.

## Fitur
- Halaman publik: profil, skill, proyek, pendidikan, dan kontak.
- Dashboard admin dengan login.
- CRUD: tambah, tampilkan, edit proyek, hapus proyek/skill/pendidikan.
- Validasi input dasar dan tampilan responsif.
- Upload foto profil.

## Instalasi lokal
1. Pastikan Python 3.10 atau lebih baru sudah terpasang.
2. Buka terminal pada folder proyek.
3. Buat virtual environment (opsional tetapi disarankan):
   - Windows: `python -m venv venv`
   - Windows: `venv\\Scripts\\activate`
4. Instal dependensi: `pip install -r requirements.txt`
5. Jalankan: `python app.py`
6. Buka `http://127.0.0.1:5000` di browser.

## Login admin demo
- Username: `admin`
- Password: `admin123`

Ganti kredensial demo, SECRET_KEY, dan tambahkan perlindungan keamanan yang sesuai sebelum deploy ke publik. Jangan gunakan debug mode di production.

## Struktur folder
- `app.py` — routing, model database, autentikasi, dan CRUD.
- `templates/` — halaman HTML.
- `static/css/style.css` — desain website.
- `static/js/main.js` — interaksi frontend.
- `static/uploads/` — foto profil yang diunggah.
- `requirements.txt` — daftar library Python.

## Catatan
Data awal adalah data contoh. Ubah melalui Dashboard Admin setelah menjalankan aplikasi.
Untuk hosting, gunakan layanan yang mendukung aplikasi Python/Flask dan konfigurasi database serta secret key sesuai panduan penyedia hosting.

## Identitas Pembuat

- Nama: Fatih Abu Dzar Praja Wibawa
- Program Studi: Informatika
- Mata Kuliah: Prakpemweb
- Tugas: Ujian Tengah Semester (UTS)

## Repository

Source code project ini tersedia di GitHub.
