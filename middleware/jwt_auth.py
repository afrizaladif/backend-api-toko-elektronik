import os
import jwt

from functools import wraps
from flask import request, jsonify, g
from dotenv import load_dotenv


# ==========================================
# LOAD ENVIRONMENT
# ==========================================

load_dotenv()


# ==========================================
# MIDDLEWARE JWT AUTHENTICATION
# ==========================================

def jwt_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        # Ambil Authorization Header
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "status": "error",
                "message": "Authorization header tidak ditemukan"
            }), 401

        # Validasi format Bearer Token
        if not auth_header.startswith("Bearer "):
            return jsonify({
                "status": "error",
                "message": "Format token harus Bearer <token>"
            }), 401

        token = auth_header.split(" ", 1)[1].strip()

        if not token:
            return jsonify({
                "status": "error",
                "message": "Token tidak boleh kosong"
            }), 401

        # Ambil konfigurasi JWT
        secret_key = os.getenv("JWT_SECRET_KEY")
        issuer = os.getenv("JWT_ISSUER")
        audience = os.getenv("JWT_AUDIENCE")

        if not secret_key or not issuer or not audience:
            return jsonify({
                "status": "error",
                "message": "Konfigurasi JWT belum lengkap"
            }), 500

        try:
            # Verifikasi JWT
            payload = jwt.decode(
                token,
                secret_key,
                algorithms=["HS256"],
                issuer=issuer,
                audience=audience
            )

            # Ambil informasi pengguna
            id_user = payload.get("id_user")
            role = payload.get("role")

            # Validasi payload
            if not id_user or role not in ("admin", "customer"):
                return jsonify({
                    "status": "error",
                    "message": "Informasi pengguna dalam token tidak valid"
                }), 401

            # Simpan pengguna ke Flask Global
            g.current_user = payload

        except jwt.ExpiredSignatureError:
            return jsonify({
                "status": "error",
                "message": "Token sudah kedaluwarsa"
            }), 401

        except jwt.InvalidIssuerError:
            return jsonify({
                "status": "error",
                "message": "Issuer token tidak valid"
            }), 401

        except jwt.InvalidAudienceError:
            return jsonify({
                "status": "error",
                "message": "Audience token tidak valid"
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "status": "error",
                "message": "Token tidak valid"
            }), 401

        return f(*args, **kwargs)

    return decorated
