import os
import mysql.connector
from dotenv import load_dotenv

# Membaca konfigurasi dari file .env
load_dotenv()

from flask import Flask, render_template, request, redirect, url_for, flash
from crypto_stream import encrypt_text, decrypt_text

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "ganti-secret-flask-ini")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "db_kriptografi"),
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

@app.route("/")
def index():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, nama, nonce, ciphertext, tag, created_at FROM catatan ORDER BY id DESC")
        rows = cur.fetchall()
        # Data ditampilkan setelah didekripsi; jika autentikasi gagal, tampilkan pesan aman.
        for row in rows:
            try:
                row["isi"] = decrypt_text(row["nonce"], row["ciphertext"], row["tag"])
                row["status"] = "OK"
            except Exception:
                row["isi"] = "[Gagal mendekripsi: kunci salah atau data berubah]"
                row["status"] = "ERROR"
        return render_template("index.html", rows=rows)
    finally:
        cur.close()
        conn.close()

@app.route("/tambah", methods=["POST"])
def tambah():
    nama = request.form.get("nama", "").strip()
    isi = request.form.get("isi", "").strip()
    if not nama or not isi:
        flash("Nama dan isi catatan wajib diisi.", "error")
        return redirect(url_for("index"))
    nonce, ciphertext, tag = encrypt_text(isi)
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO catatan (nama, nonce, ciphertext, tag) VALUES (%s, %s, %s, %s)",
            (nama, nonce, ciphertext, tag),
        )
        conn.commit()
        flash("Data berhasil ditambahkan dan dienkripsi.", "success")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("index"))

@app.route("/edit/<int:record_id>", methods=["GET", "POST"])
def edit(record_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM catatan WHERE id = %s", (record_id,))
        row = cur.fetchone()
        if row is None:
            flash("Data tidak ditemukan.", "error")
            return redirect(url_for("index"))
        if request.method == "POST":
            nama = request.form.get("nama", "").strip()
            isi = request.form.get("isi", "").strip()
            if not nama or not isi:
                flash("Nama dan isi catatan wajib diisi.", "error")
                return render_template("edit.html", row={"id": record_id, "nama": nama, "isi": isi})
            nonce, ciphertext, tag = encrypt_text(isi)
            cur.execute(
                """UPDATE catatan
                   SET nama = %s, nonce = %s, ciphertext = %s, tag = %s
                   WHERE id = %s""",
                (nama, nonce, ciphertext, tag, record_id),
            )
            conn.commit()
            flash("Data berhasil diperbarui dan dienkripsi ulang.", "success")
            return redirect(url_for("index"))
        row["isi"] = decrypt_text(row["nonce"], row["ciphertext"], row["tag"])
        return render_template("edit.html", row=row)
    finally:
        cur.close()
        conn.close()

@app.route("/hapus/<int:record_id>", methods=["POST"])
def hapus(record_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM catatan WHERE id = %s", (record_id,))
        conn.commit()
        flash("Data berhasil dihapus.", "success")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
