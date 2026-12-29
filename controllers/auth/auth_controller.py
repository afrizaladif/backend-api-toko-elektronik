
import os
import re
import uuid
import jwt

from datetime import datetime, timedelta, timezone
from flask import request, jsonify, current_app, g
from dotenv import load_dotenv

from extension import bcrypt
from models import users
from utils.sanitizer import sanitize_text


load_dotenv()


# =====================================
# KONFIGURASI VALIDASI
# =====================================

MAX_NAMA_LENGTH = 100
MAX_EMAIL_LENGTH = 100
MAX_TELEPON_LENGTH = 20
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72

# Karakter yang boleh digunakan untuk nama.
NAMA_PATTERN = re.compile(r"[A-Za-zÀ-ÿ0-9 .'-]+")

# Format email.
EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

# Karakter yang boleh digunakan untuk nomor telepon.
TELEPON_PATTERN = re.compile(r"\+?[0-9 ()-]+")


# =====================================
# RESPONSE ERROR
# =====================================

def error_response(message, status_code):
    return jsonify({
        "status": "error",
        "message": message
    }), status_code


# =====================================
# VALIDASI NAMA
# =====================================

def validate_nama(nama_user):

    if not isinstance(nama_user, str):
        return False

    if not nama_user or len(nama_user) > MAX_NAMA_LENGTH:
        return False

    return NAMA_PATTERN.fullmatch(nama_user) is not None


# =====================================
# VALIDASI EMAIL
# =====================================

def validate_email(email):

    if not isinstance(email, str):
        return False

    if not email or len(email) > MAX_EMAIL_LENGTH:
        return False

    return EMAIL_PATTERN.fullmatch(email) is not None


# =====================================
# VALIDASI NOMOR TELEPON
# =====================================

def validate_telepon(no_telepon):

    if not isinstance(no_telepon, str):
        return False

    if not no_telepon or len(no_telepon) > MAX_TELEPON_LENGTH:
        return False

    if not TELEPON_PATTERN.fullmatch(no_telepon):
        return False

    jumlah_digit = sum(
        char.isdigit() for char in no_telepon
    )

    return 8 <= jumlah_digit <= 15


# =====================================
# VALIDASI PASSWORD
# =====================================

def validate_password(password):

    if not isinstance(password, str):
        return False

    if len(password) < MIN_PASSWORD_LENGTH:
        return False

    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return False

    return True


# =====================================
# REGISTER USER
# =====================================

def register():

    # Mengambil data JSON.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Data yang dikirim harus berupa JSON.",
            400
        )

    nama_user = data.get("nama_user")
    email = data.get("email")
    no_telepon = data.get("no_telepon")
    password = data.get("password")
    konfirmasi_password = data.get("konfirmasi_password")

    # =====================================
    # VALIDASI TIPE DATA
    # =====================================

    if not all(
        isinstance(value, str)
        for value in [
            nama_user,
            email,
            no_telepon,
            password,
            konfirmasi_password
        ]
    ):
        return error_response(
            "Semua kolom wajib diisi dengan benar.",
            400
        )

    # =====================================
    # SANITASI INPUT TEKS
    # =====================================

    # Password tidak disanitasi agar karakter aslinya
    # tetap sama dengan yang dimasukkan pengguna.

    try:
        nama_user = sanitize_text(nama_user)
        email = sanitize_text(email).lower()
        no_telepon = sanitize_text(no_telepon)

    except (TypeError, ValueError):
        return error_response(
            "Data yang dimasukkan tidak valid.",
            400
        )

    # =====================================
    # VALIDASI FIELD WAJIB
    # =====================================

    if not all([
        nama_user,
        email,
        no_telepon,
        password,
        konfirmasi_password
    ]):
        return error_response(
            "Semua kolom wajib diisi.",
            400
        )

    # =====================================
    # VALIDASI NAMA
    # =====================================

    if not NAMA_PATTERN.fullmatch(nama_user):
        return error_response(
            "Nama mengandung karakter yang tidak diperbolehkan. Silakan periksa kembali.",
            400
        )

    if len(nama_user) > MAX_NAMA_LENGTH:
        return error_response(
            "Nama maksimal 100 karakter.",
            400
        )

    # =====================================
    # VALIDASI EMAIL
    # =====================================

    if not validate_email(email):
        return error_response(
            "Format email tidak valid. Silakan periksa kembali.",
            400
        )

    # =====================================
    # VALIDASI NOMOR TELEPON
    # =====================================

    # Memeriksa karakter yang digunakan terlebih dahulu.
    if not TELEPON_PATTERN.fullmatch(no_telepon):
        return error_response(
            "Nomor telepon mengandung karakter yang tidak diperbolehkan.",
            400
        )

    # Memeriksa panjang dan jumlah angka.
    if len(no_telepon) > MAX_TELEPON_LENGTH:
        return error_response(
            "Nomor telepon maksimal 20 karakter.",
            400
        )

    jumlah_digit = sum(
        char.isdigit() for char in no_telepon
    )

    if jumlah_digit < 8 or jumlah_digit > 15:
        return error_response(
            "Nomor telepon harus terdiri dari 8 sampai 15 angka.",
            400
        )

    # =====================================
    # VALIDASI PASSWORD
    # =====================================

    if len(password) < MIN_PASSWORD_LENGTH:
        return error_response(
            "Password minimal 8 karakter.",
            400
        )

    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return error_response(
            "Password maksimal 72 byte.",
            400
        )

    # =====================================
    # VALIDASI KONFIRMASI PASSWORD
    # =====================================

    if len(konfirmasi_password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return error_response(
            "Konfirmasi password maksimal 72 byte.",
            400
        )

    if password != konfirmasi_password:
        return error_response(
            "Konfirmasi password tidak cocok.",
            400
        )

    # =====================================
    # MEMERIKSA EMAIL DUPLIKAT
    # =====================================

    try:
        user = users.get_by_email(email)

        if user:
            return error_response(
                "Email sudah terdaftar.",
                409
            )

    except Exception:
        current_app.logger.exception(
            "ERROR MEMERIKSA EMAIL REGISTER"
        )

        return error_response(
            "Terjadi kesalahan pada server.",
            500
        )

    # =====================================
    # MENYIAPKAN DATA PENGGUNA
    # =====================================

    user_data = {
        "nama_user": nama_user,
        "email": email,
        "no_telepon": no_telepon,
        "password": password
    }

    # =====================================
    # MENYIMPAN DATA PENGGUNA
    # =====================================

    try:
        # Password akan di-hash di users.create().
        id_user = users.create(user_data)

        return jsonify({
            "status": "success",
            "message": "Registrasi berhasil. Silakan login.",
            "data": {
                "id_user": id_user,
                "nama_user": nama_user,
                "email": email,
                "role": "customer"
            }
        }), 201

    except ValueError:
        current_app.logger.exception(
            "ERROR VALIDASI REGISTER USER"
        )

        return error_response(
            "Data pengguna tidak dapat didaftarkan.",
            409
        )

    except Exception:
        current_app.logger.exception(
            "ERROR REGISTER USER"
        )

        return error_response(
            "Registrasi gagal karena kesalahan server.",
            500
        )


# =====================================
# LOGIN USER
# =====================================

def login():

    # Mengambil data JSON.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Data yang dikirim harus berupa JSON.",
            400
        )

    email = data.get("email")
    password = data.get("password")

    # =====================================
    # VALIDASI TIPE DATA
    # =====================================

    if not isinstance(email, str) or not isinstance(password, str):
        return error_response(
            "Email dan password wajib diisi.",
            400
        )

    # =====================================
    # SANITASI EMAIL
    # =====================================

    try:
        email = sanitize_text(email).lower()

    except (TypeError, ValueError):
        return error_response(
            "Format email tidak valid.",
            400
        )

    # Password tidak disanitasi atau diubah.

    # =====================================
    # VALIDASI INPUT LOGIN
    # =====================================

    if not email or not password:
        return error_response(
            "Email dan password wajib diisi.",
            400
        )

    if not validate_email(email):
        return error_response(
            "Format email tidak valid.",
            400
        )

    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return error_response(
            "Password maksimal 72 byte.",
            400
        )

    # =====================================
    # KONFIGURASI JWT
    # =====================================

    secret_key = os.getenv("JWT_SECRET_KEY")
    issuer = os.getenv("JWT_ISSUER")
    audience = os.getenv("JWT_AUDIENCE")

    if not secret_key or not issuer or not audience:
        current_app.logger.error(
            "Konfigurasi JWT belum lengkap"
        )

        return error_response(
            "Konfigurasi login belum lengkap.",
            500
        )

    # =====================================
    # MENCARI USER BERDASARKAN EMAIL
    # =====================================

    try:
        user = users.get_by_email(email)

    except Exception:
        current_app.logger.exception(
            "ERROR GET USER LOGIN"
        )

        return error_response(
            "Terjadi kesalahan pada server.",
            500
        )

    if not user:
        return error_response(
            "Email atau password salah.",
            401
        )

    # =====================================
    # MEMERIKSA DATA USER
    # =====================================

    if not isinstance(user, dict):
        current_app.logger.error(
            "Data pengguna dari database tidak valid"
        )

        return error_response(
            "Data pengguna tidak lengkap.",
            500
        )

    required_user_fields = [
        "id_user",
        "nama_user",
        "email",
        "password",
        "role"
    ]

    for field in required_user_fields:

        if field not in user or user[field] is None:
            current_app.logger.error(
                "Data user tidak lengkap: %s",
                field
            )

            return error_response(
                "Data pengguna tidak lengkap.",
                500
            )

    # =====================================
    # VERIFIKASI PASSWORD DENGAN BCRYPT
    # =====================================

    try:
        password_valid = bcrypt.check_password_hash(
            user["password"],
            password
        )

    except (ValueError, TypeError):
        current_app.logger.exception(
            "ERROR BCRYPT LOGIN"
        )

        return error_response(
            "Terjadi kesalahan saat memeriksa password.",
            500
        )

    if not password_valid:
        return error_response(
            "Email atau password salah.",
            401
        )

    # =====================================
    # MEMBUAT JWT CLAIMS
    # =====================================

    sekarang = datetime.now(timezone.utc)

    payload = {
        # Standard JWT Claims
        "iss": issuer,
        "sub": str(user["id_user"]),
        "aud": audience,
        "iat": int(sekarang.timestamp()),
        "exp": int(
            (sekarang + timedelta(hours=1)).timestamp()
        ),
        "jti": str(uuid.uuid4()),

        # Custom JWT Claims
        "id_user": user["id_user"],
        "user_id": user["id_user"],
        "nama": user["nama_user"],
        "email": user["email"],
        "role": user["role"]
    }

    # =====================================
    # GENERATE JWT
    # =====================================

    try:
        token = jwt.encode(
            payload,
            secret_key,
            algorithm="HS256"
        )

    except Exception:
        current_app.logger.exception(
            "ERROR GENERATE JWT"
        )

        return error_response(
            "Gagal membuat token login.",
            500
        )

    # =====================================
    # MENYIMPAN IDENTITAS USER
    # UNTUK ACTIVITY LOGGER
    # =====================================

    g.current_user = {
        "id_user": user["id_user"],
        "nama_user": user["nama_user"],
        "email": user["email"],
        "role": user["role"]
    }

    # =====================================
    # RESPONSE LOGIN BERHASIL
    # =====================================

    return jsonify({
        "status": "success",
        "message": "Login berhasil.",
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": 3600,
        "user": {
            "id": user["id_user"],
            "nama": user["nama_user"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200
