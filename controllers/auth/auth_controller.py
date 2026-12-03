
import os
import uuid
import jwt

from datetime import datetime, timedelta, timezone

from flask import request, jsonify
from dotenv import load_dotenv

from extension import bcrypt
from models import users


load_dotenv()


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

    email = email.strip()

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

    except Exception as e:
        print("ERROR GET USER LOGIN:", repr(e))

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
            print("DATA USER TIDAK LENGKAP:", field)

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

    except (ValueError, TypeError) as e:
        print("ERROR BCRYPT:", repr(e))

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

    except Exception as e:
        print("ERROR GENERATE JWT:", repr(e))

        return jsonify({
            "status": "error",
            "message": "Gagal membuat token autentikasi"
        }), 500

    # =====================================
    # RESPONSE LOGIN BERHASIL
    # =====================================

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
