
import os
import uuid
import jwt
from datetime import datetime, timedelta, timezone
from flask import request, jsonify, current_app, g
from dotenv import load_dotenv
from extension import bcrypt
from models import users

load_dotenv()

# =====================================
# REGISTER USER
# =====================================

def register():

    # Mengambil data JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body harus berupa JSON"
        }), 400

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
        return jsonify({
            "status": "error",
            "message": "Semua field wajib diisi dengan format yang benar"
        }), 400

    # Membersihkan input
    nama_user = nama_user.strip()
    email = email.strip().lower()
    no_telepon = no_telepon.strip()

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
        return jsonify({
            "status": "error",
            "message": "Semua field wajib diisi"
        }), 400

    # =====================================
    # VALIDASI NAMA
    # =====================================

    if len(nama_user) > 100:
        return jsonify({
            "status": "error",
            "message": "Nama maksimal 100 karakter"
        }), 400

    # =====================================
    # VALIDASI EMAIL
    # =====================================

    if (
        "@" not in email
        or "." not in email.split("@")[-1]
        or len(email) > 100
    ):
        return jsonify({
            "status": "error",
            "message": "Format email tidak valid"
        }), 400

    # =====================================
    # VALIDASI NOMOR TELEPON
    # =====================================

    if len(no_telepon) > 20:
        return jsonify({
            "status": "error",
            "message": "Nomor telepon maksimal 20 karakter"
        }), 400

    # =====================================
    # VALIDASI PASSWORD
    # =====================================

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password minimal 8 karakter"
        }), 400

    if len(password.encode("utf-8")) > 72:
        return jsonify({
            "status": "error",
            "message": "Password maksimal 72 byte"
        }), 400

    if password != konfirmasi_password:
        return jsonify({
            "status": "error",
            "message": "Konfirmasi password tidak cocok"
        }), 400

    # =====================================
    # MEMERIKSA EMAIL DUPLIKAT
    # =====================================

    try:
        user = users.get_by_email(email)

        if user:
            return jsonify({
                "status": "error",
                "message": "Email sudah terdaftar"
            }), 409

    except Exception:
        current_app.logger.exception(
            "ERROR MEMERIKSA EMAIL REGISTER"
        )

        return jsonify({
            "status": "error",
            "message": "Terjadi kesalahan pada server"
        }), 500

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

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 409

    except Exception:
        current_app.logger.exception(
            "ERROR REGISTER USER"
        )

        return jsonify({
            "status": "error",
            "message": "Registrasi gagal karena kesalahan server"
        }), 500


# =====================================
# LOGIN USER
# =====================================

def login():

    # Mengambil data JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body harus berupa JSON"
        }), 400

    email = data.get("email")
    password = data.get("password")

    # =====================================
    # VALIDASI INPUT
    # =====================================

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Email dan password wajib diisi"
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email dan password wajib diisi"
        }), 400

    # =====================================
    # KONFIGURASI JWT
    # =====================================

    secret_key = os.getenv("JWT_SECRET_KEY")
    issuer = os.getenv("JWT_ISSUER")
    audience = os.getenv("JWT_AUDIENCE")

    if not secret_key or not issuer or not audience:
        return jsonify({
            "status": "error",
            "message": "Konfigurasi JWT belum lengkap"
        }), 500

    # =====================================
    # MENCARI USER BERDASARKAN EMAIL
    # =====================================

    try:
        user = users.get_by_email(email)

    except Exception:
        current_app.logger.exception(
            "ERROR GET USER LOGIN"
        )

        return jsonify({
            "status": "error",
            "message": "Terjadi kesalahan pada server"
        }), 500

    if not user:
        return jsonify({
            "status": "error",
            "message": "Email atau password salah"
        }), 401

    # =====================================
    # MEMERIKSA KELENGKAPAN DATA USER
    # =====================================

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
                "Data user tidak lengkap: %s", field
            )

            return jsonify({
                "status": "error",
                "message": "Data pengguna tidak lengkap"
            }), 500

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

        return jsonify({
            "status": "error",
            "message": "Format password pada database tidak valid"
        }), 500

    if not password_valid:
        return jsonify({
            "status": "error",
            "message": "Email atau password salah"
        }), 401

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

        return jsonify({
            "status": "error",
            "message": "Gagal membuat token autentikasi"
        }), 500

    # =====================================
# RESPONSE LOGIN BERHASIL
# =====================================

# Menyimpan identitas user untuk Activity Logger
    g.current_user = {
        "id_user": user["id_user"],
        "nama_user": user["nama_user"],
        "email": user["email"],
        "role": user["role"]
    }

    return jsonify({
        "status": "success",
        "message": "Login berhasil",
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
