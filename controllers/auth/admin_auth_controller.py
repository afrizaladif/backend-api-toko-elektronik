
import os
import re
import uuid
import jwt

from datetime import datetime, timedelta, timezone
from flask import jsonify, request, current_app
from dotenv import load_dotenv

from db import get_connection
from models import users
from extension import bcrypt
from utils.sanitizer import sanitize_text


# ==========================================
# LOAD ENVIRONMENT
# ==========================================

load_dotenv()


# ==========================================
# KONFIGURASI VALIDASI
# ==========================================

MAX_NAMA_LENGTH = 100
MAX_EMAIL_LENGTH = 100
MAX_TELEPON_LENGTH = 20
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72

NAMA_PATTERN = re.compile(r"[A-Za-zÀ-ÿ0-9 .'-]+")

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

TELEPON_PATTERN = re.compile(r"\+?[0-9 ()-]+")


# ==========================================
# HELPER RESPONSE
# ==========================================

def error_response(message, status_code):
    return jsonify({
        "status": "error",
        "message": message
    }), status_code


# ==========================================
# HELPER VALIDASI
# ==========================================

def validate_nama(nama):
    return (
        isinstance(nama, str)
        and 0 < len(nama) <= MAX_NAMA_LENGTH
        and NAMA_PATTERN.fullmatch(nama) is not None
    )


def validate_email(email):
    return (
        isinstance(email, str)
        and 0 < len(email) <= MAX_EMAIL_LENGTH
        and EMAIL_PATTERN.fullmatch(email) is not None
    )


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


def validate_password(password):
    if not isinstance(password, str):
        return False

    if len(password) < MIN_PASSWORD_LENGTH:
        return False

    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return False

    return True


# ==========================================
# SANITASI DATA ADMIN
# ==========================================

def sanitize_admin_data(data):
    try:
        return {
            "nama_user": sanitize_text(data["nama_user"]),
            "email": sanitize_text(data["email"]).lower(),
            "no_telepon": sanitize_text(data["no_telepon"]),

            # Password tidak disanitasi.
            # Karakter khusus tetap diperbolehkan.
            "password": data["password"]
        }

    except (TypeError, ValueError):
        raise ValueError("Format input tidak valid")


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
        return error_response(
            "Request harus berupa JSON",
            400
        )

    email = data.get("email")
    password = data.get("password")

    # ==========================================
    # VALIDASI INPUT
    # ==========================================

    if not isinstance(email, str) or not email.strip():
        return error_response(
            "Email wajib diisi",
            400
        )

    if not isinstance(password, str) or not password:
        return error_response(
            "Password wajib diisi",
            400
        )

    # ==========================================
    # SANITASI DAN VALIDASI EMAIL
    # ==========================================

    try:
        email = sanitize_text(email).lower()

    except (TypeError, ValueError):
        return error_response(
            "Format email tidak valid",
            400
        )

    if not validate_email(email):
        return error_response(
            "Format email tidak valid",
            400
        )

    # Password tidak disanitasi.
    # Karakter khusus tetap diperbolehkan.

    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return error_response(
            "Password maksimal 72 byte",
            400
        )

    # ==========================================
    # MENGAMBIL DATA ADMIN
    # ==========================================

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Parameterized query untuk mencegah SQL Injection.
        cursor.execute("""
            SELECT
                id_user,
                nama_user,
                email,
                password,
                role
            FROM users
            WHERE email = %s
              AND role = %s
            LIMIT 1
        """, (email, "admin"))

        admin = cursor.fetchone()

        if not admin:
            return error_response(
                "Email atau password salah",
                401
            )

        # ==========================================
        # VALIDASI DATA ADMIN
        # ==========================================

        required_fields = [
            "id_user",
            "nama_user",
            "email",
            "password",
            "role"
        ]

        for field in required_fields:
            if field not in admin or admin[field] is None:
                current_app.logger.error(
                    "Data admin tidak lengkap: %s",
                    field
                )

                return error_response(
                    "Data Admin tidak lengkap",
                    500
                )

        if admin["role"] != "admin":
            return error_response(
                "Akses ditolak",
                403
            )

        # ==========================================
        # VERIFIKASI PASSWORD BCRYPT
        # ==========================================

        password_hash = admin.get("password")

        if not password_hash:
            return error_response(
                "Email atau password salah",
                401
            )

        try:
            password_valid = bcrypt.check_password_hash(
                password_hash,
                password
            )

        except (ValueError, TypeError):
            current_app.logger.exception(
                "ERROR BCRYPT ADMIN LOGIN"
            )

            return error_response(
                "Terjadi kesalahan saat memverifikasi password",
                500
            )

        if not password_valid:
            return error_response(
                "Email atau password salah",
                401
            )

        # ==========================================
        # GENERATE JWT ADMIN
        # ==========================================

        token = generate_admin_token(admin)

        # ==========================================
        # RESPONSE LOGIN BERHASIL
        # ==========================================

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

        return error_response(
            "Terjadi kesalahan saat login Admin",
            500
        )

    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                current_app.logger.exception(
                    "ERROR MENUTUP CURSOR ADMIN LOGIN"
                )

        if conn is not None:
            try:
                conn.close()
            except Exception:
                current_app.logger.exception(
                    "ERROR MENUTUP KONEKSI ADMIN LOGIN"
                )


# ==========================================
# REGISTRASI ADMIN
# ==========================================

def create_admin():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Request harus berupa JSON",
            400
        )

    # ==========================================
    # VALIDASI FIELD WAJIB
    # ==========================================

    required_fields = [
        "nama_user",
        "email",
        "password",
        "no_telepon"
    ]

    for field in required_fields:
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            return error_response(
                f"Field {field} wajib diisi",
                400
            )

    # ==========================================
    # SANITASI DATA
    # ==========================================

    try:
        admin_data = sanitize_admin_data(data)

    except (ValueError, TypeError):
        return error_response(
            "Format input tidak valid",
            400
        )

    nama_user = admin_data["nama_user"]
    email = admin_data["email"]
    no_telepon = admin_data["no_telepon"]
    password = admin_data["password"]

    # ==========================================
    # VALIDASI NAMA
    # ==========================================

    if not validate_nama(nama_user):
        return error_response(
            "Nama maksimal 100 karakter dan hanya boleh berisi "
            "huruf, angka, spasi, titik, apostrof, atau tanda hubung",
            400
        )

    # ==========================================
    # VALIDASI EMAIL
    # ==========================================

    if not validate_email(email):
        return error_response(
            "Format email tidak valid",
            400
        )

    # ==========================================
    # VALIDASI NOMOR TELEPON
    # ==========================================

    if not validate_telepon(no_telepon):
        return error_response(
            "Format nomor telepon tidak valid",
            400
        )

    # ==========================================
    # VALIDASI PASSWORD
    # ==========================================

    if not validate_password(password):
        return error_response(
            "Password minimal 8 karakter dan maksimal 72 byte",
            400
        )

    # ==========================================
    # MENYIMPAN DATA ADMIN
    # ==========================================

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

    except ValueError:
        current_app.logger.exception(
            "ERROR VALIDASI CREATE ADMIN"
        )

        return error_response(
            "Data Admin tidak dapat didaftarkan",
            400
        )

    except Exception:
        current_app.logger.exception(
            "ERROR CREATE ADMIN"
        )

        return error_response(
            "Gagal membuat akun Admin",
            500
        )
