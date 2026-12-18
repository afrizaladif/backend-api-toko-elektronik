
from functools import wraps
from flask import jsonify, g


# ==========================================
# MIDDLEWARE ADMIN AUTHORIZATION
# ==========================================

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        # Periksa autentikasi pengguna
        current_user = getattr(g, "current_user", None)

        if not current_user:
            return jsonify({
                "status": "error",
                "message": "Silakan login terlebih dahulu"
            }), 401

        # Ambil role pengguna dari JWT
        role = current_user.get("role")

        # Periksa hak akses Admin
        if role != "admin":
            return jsonify({
                "status": "error",
                "message": "Akses ditolak. Hanya Admin yang boleh mengakses"
            }), 403

        return func(*args, **kwargs)

    return wrapper
