# Tugas Sesi 6 – Implementasi Kriptografi Stream XOR

Aplikasi web sederhana berbasis Python Flask dan MySQL untuk simulasi CRUD
(Create, Read, Update, Delete). Kolom isi catatan **tidak disimpan sebagai
plaintext**; aplikasi menyimpan `nonce`, `ciphertext`, dan `tag`.

## 1. Cara kerja Stream XOR

1. Pengguna memasukkan teks.
2. Aplikasi membuat `nonce` acak 16 byte untuk setiap enkripsi.
3. Keystream dibuat per blok menggunakan HMAC-SHA256 dengan input
   `nonce || counter`.
4. Enkripsi dilakukan dengan operasi XOR byte demi byte:
   `ciphertext = plaintext XOR keystream`.
5. Tag HMAC-SHA256 dihitung dari `nonce || ciphertext` untuk mendeteksi
   perubahan data.
6. Database menyimpan nonce, ciphertext, dan tag. Saat dibaca, tag diverifikasi
   dahulu, kemudian ciphertext di-XOR dengan keystream untuk memperoleh teks asli.

Kunci utama 32 byte digunakan untuk menurunkan kunci enkripsi dan autentikasi
yang terpisah. Kunci tidak disimpan di database.

## 2. Persyaratan

- Python 3.10 atau lebih baru
- MySQL Server 8.x (atau versi kompatibel)
- pip

## 3. Instalasi dan menjalankan

### A. Siapkan database

Jalankan perintah berikut dari terminal:

```bash
mysql -u root -p < database.sql
```

Sesuaikan user/password MySQL dengan konfigurasi lokal.

### B. Siapkan virtual environment dan dependensi

```bash
python -m venv .venv
```

Aktifkan:
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- Linux/macOS: `source .venv/bin/activate`

Lalu:

```bash
pip install -r requirements.txt
```

### C. Atur environment variable

Buat kunci 32 byte (64 karakter hex):

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Atur nilai yang dihasilkan sebagai `STREAM_XOR_KEY`. Atur juga koneksi database.

Contoh Linux/macOS:

```bash
export STREAM_XOR_KEY="64-karakter-hex-dari-perintah-di-atas"
export DB_HOST="localhost"
export DB_USER="root"
export DB_PASSWORD="password_mysql"
export DB_NAME="db_kriptografi"
export FLASK_SECRET="ganti-dengan-secret-acak"
```

Contoh Windows PowerShell:

```powershell
$env:STREAM_XOR_KEY="64-karakter-hex-dari-perintah-di-atas"
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="password_mysql"
$env:DB_NAME="db_kriptografi"
$env:FLASK_SECRET="ganti-dengan-secret-acak"
```

### D. Jalankan aplikasi

```bash
python app.py
```

Buka `http://127.0.0.1:5000` pada browser.

## 4. Fitur CRUD

- **Create:** isi nama dan catatan, kemudian simpan. Isi dienkripsi sebelum INSERT.
- **Read:** daftar catatan ditampilkan setelah tag diverifikasi dan data didekripsi.
- **Update:** data lama didekripsi untuk formulir edit. Saat disimpan, data dienkripsi
  kembali menggunakan nonce baru.
- **Delete:** menghapus baris berdasarkan ID.

## 5. Dump database

File `database.sql` merupakan dump skema database dan tabel yang dibutuhkan.
Untuk membuat dump berisi struktur dan data aktual:

```bash
mysqldump -u root -p db_kriptografi > dump_db_kriptografi.sql
```

## 6. Mengunggah ke GitHub/GitLab

Buat repository kosong, lalu dari folder proyek:

```bash
git init
git add app.py crypto_stream.py database.sql requirements.txt README.md templates
git commit -m "Implementasi CRUD MySQL dengan Stream XOR"
git branch -M main
git remote add origin URL_REPOSITORY_ANDA
git push -u origin main
```
## 7. Catatan keamanan

Kode ini dibuat untuk **demonstrasi konsep tugas**, bukan untuk melindungi data
produksi. HMAC-based keystream dan XOR di sini adalah konstruksi edukasi, bukan
algoritma stream cipher standar yang telah diaudit. Untuk aplikasi nyata,
gunakan algoritma AEAD teruji seperti AES-GCM atau ChaCha20-Poly1305 melalui
pustaka kriptografi tepercaya. Jangan pernah menggunakan nonce yang sama
berulang kali dengan kunci yang sama. Simpan cadangan kunci dengan aman; data
tidak dapat didekripsi jika kunci hilang atau berubah.
