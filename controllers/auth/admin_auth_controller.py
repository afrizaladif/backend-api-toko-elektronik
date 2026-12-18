
import os
import uuid
import jwt

from datetime import datetime, timedelta, timezone
from flask import jsonify, request, current_app
from dotenv import load_dotenv

from db import get_connection
from models import users
from extension import bcrypt


# ==========================================
# LOAD ENVIRONMENT
# ==========================================

load_dotenv()


# ==========================================
# GENERATE JWT ADMIN
# ==========================================

def generate_admin_token(admin):

    secret_key = os.getenv("JWT_SECRET_KEY")
    issuer = os.getenv("JWT_ISSUER")
    audience = os.getenv("JWT_AUDIENCE")

    if not secret_key or not issuer or not audience:
        raise RuntimeError(
            "Konfigurasi JWT belum lengkap"
        )

    sekarang = datetime.now(timezone.utc)

    payload = {
        # Standard JWT Claims
        "iss": issuer,
        "sub": str(admin["id_user"]),
        "aud": audience,
        "iat": int(sekarang.timestamp()),
        "exp": int(
            (sekarang + timedelta(hours=1)).timestamp()
        ),
        "jti": str(uuid.uuid4()),

        # Custom JWT Claims
        "id_user": admin["id_user"],
        "nama": admin["nama_user"],
        "email": admin["email"],
        "role": admin["role"]
    }

    token = jwt.encode(
        payload,
        secret_key,
        algorithm="HS256"
    )

    return token


# ==========================================
# LOGIN ADMIN
# ==========================================

def admin_login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request harus berupa JSON"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "status": "error",
            "message": "Email wajib diisi"
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "status": "error",
            "message": "Password wajib diisi"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id_user,
                nama_user,
                email,
                password,
                role
            FROM users
            WHERE email = %s
              AND role = 'admin'
            LIMIT 1
        """, (email.strip().lower(),))

        admin = cursor.fetchone()

        if not admin:
            return jsonify({
                "status": "error",
                "message": "Email atau password salah"
            }), 401

        password_hash = admin.get("password")

        if not password_hash or not bcrypt.check_password_hash(
            password_hash,
            password
        ):
            return jsonify({
                "status": "error",
                "message": "Email atau password salah"
            }), 401

        token = generate_admin_token(admin)

        return jsonify({
            "status": "success",
            "message": "Login Admin berhasil",
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": 3600,
            "user": {
                "id": admin["id_user"],
                "nama": admin["nama_user"],
                "email": admin["email"],
                "role": admin["role"]
            }
        }), 200

    except Exception:
        current_app.logger.exception(
            "ERROR ADMIN LOGIN"
        )

        return jsonify({
            "status": "error",
            "message": "Terjadi kesalahan saat login Admin"
        }), 500

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# REGISTRASI ADMIN
# ==========================================

def create_admin():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request harus berupa JSON"
        }), 400

    required_fields = [
        "nama_user",
        "email",
        "password",
        "no_telepon"
    ]

    for field in required_fields:

        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            return jsonify({
                "status": "error",
                "message": f"Field {field} wajib diisi"
            }), 400

    admin_data = {
        "nama_user": data["nama_user"].strip(),
        "email": data["email"].strip().lower(),
        "password": data["password"],
        "no_telepon": data["no_telepon"].strip()
    }

    try:
        admin_id = users.create_admin(admin_data)

        return jsonify({
            "status": "success",
            "message": "Admin berhasil didaftarkan",
            "data": {
                "id_user": admin_id,
                "role": "admin"
            }
        }), 201

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:
        current_app.logger.exception(
            "ERROR CREATE ADMIN"
        )

        return jsonify({
            "status": "error",
            "message": "Gagal membuat akun Admin"
        }), 500
