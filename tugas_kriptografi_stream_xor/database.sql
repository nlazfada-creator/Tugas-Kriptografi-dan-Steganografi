CREATE DATABASE IF NOT EXISTS db_kriptografi
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE db_kriptografi;

CREATE TABLE IF NOT EXISTS catatan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    nonce BINARY(16) NOT NULL,
    ciphertext LONGBLOB NOT NULL,
    tag BINARY(32) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Contoh data awal tidak disediakan karena isi harus masuk melalui aplikasi
-- agar proses enkripsi dilakukan sebelum data disimpan.
