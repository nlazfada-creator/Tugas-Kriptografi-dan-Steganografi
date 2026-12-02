"""Implementasi edukasi Stream XOR dengan keystream berbasis HMAC-SHA256.

Jangan gunakan konstruksi kriptografi buatan sendiri ini untuk aplikasi produksi.
Gunakan pustaka/protokol teruji seperti AES-GCM atau ChaCha20-Poly1305.
"""
import os
import hmac
import hashlib

MASTER_KEY_HEX = os.getenv("STREAM_XOR_KEY")
if not MASTER_KEY_HEX:
    raise RuntimeError(
        "STREAM_XOR_KEY belum diatur. Buat kunci 32 byte (64 karakter hex) "
        "dan atur sebagai environment variable."
    )
try:
    MASTER_KEY = bytes.fromhex(MASTER_KEY_HEX)
except ValueError as exc:
    raise RuntimeError("STREAM_XOR_KEY harus berupa 64 karakter hexadecimal.") from exc
if len(MASTER_KEY) != 32:
    raise RuntimeError("STREAM_XOR_KEY harus tepat 32 byte (64 karakter hexadecimal).")

def _derive_keys():
    enc_key = hmac.new(MASTER_KEY, b"stream-xor-encryption", hashlib.sha256).digest()
    mac_key = hmac.new(MASTER_KEY, b"stream-xor-authentication", hashlib.sha256).digest()
    return enc_key, mac_key

def _keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    """Bangkitkan byte keystream dari HMAC(key, nonce || counter)."""
    output = bytearray()
    counter = 0
    while len(output) < length:
        block = hmac.new(
            key, nonce + counter.to_bytes(8, "big"), hashlib.sha256
        ).digest()
        output.extend(block)
        counter += 1
    return bytes(output[:length])

def _xor_bytes(data: bytes, stream: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, stream))

def encrypt_text(plaintext: str):
    enc_key, mac_key = _derive_keys()
    nonce = os.urandom(16)  # nonce unik secara probabilistik untuk setiap enkripsi
    plain_bytes = plaintext.encode("utf-8")
    stream = _keystream(enc_key, nonce, len(plain_bytes))
    ciphertext = _xor_bytes(plain_bytes, stream)
    tag = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    return nonce, ciphertext, tag

def decrypt_text(nonce: bytes, ciphertext: bytes, tag: bytes) -> str:
    enc_key, mac_key = _derive_keys()
    expected_tag = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(expected_tag, tag):
        raise ValueError("Autentikasi ciphertext gagal.")
    stream = _keystream(enc_key, nonce, len(ciphertext))
    plaintext = _xor_bytes(ciphertext, stream)
    return plaintext.decode("utf-8")
