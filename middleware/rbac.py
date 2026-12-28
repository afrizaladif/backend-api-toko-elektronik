
from functools import wraps
from flask import jsonify, g


# ==========================================
# HELPER: VALIDASI ROLE PENGGUNA
# ==========================================

def role_required(role):
    """
    Memastikan pengguna memiliki role yang sesuai.
    JWT harus divalidasi terlebih dahulu oleh jwt_required.
    """

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):

            # Mengambil payload pengguna dari JWT
            current_user = getattr(g, "current_user", None)

            # Memastikan pengguna sudah terautentikasi
            if not isinstance(current_user, dict):
                return jsonify({
                    "status": "error",
                    "message": "User tidak terautentikasi."
                }), 401

            # Mengambil role dari payload JWT
            user_role = current_user.get("role")

            # Memastikan role berupa string
            if not isinstance(user_role, str):
                return jsonify({
                    "status": "error",
                    "message": "Role pengguna tidak valid."
                }), 403

            # Memeriksa kesesuaian role
            if user_role.lower() != role.lower():
                return jsonify({
                    "status": "error",
                    "message": f"Akses ditolak: hanya {role} yang diizinkan."
                }), 403

            # Melanjutkan ke fungsi route
            return f(*args, **kwargs)

        return decorated

    return decorator


# ==========================================
# ADMIN ROLE REQUIRED (JWT)
# ==========================================

admin_required = role_required("admin")


# ==========================================
# CUSTOMER ROLE REQUIRED (JWT)
# ==========================================

customer_required = role_required("customer")


# ==========================================
# SELF OR ADMIN REQUIRED (JWT)
# Admin boleh mengakses semua ID.
# Customer hanya boleh mengakses ID miliknya sendiri.
# ==========================================

def self_or_admin_required(id_param="id_user", action="mengakses"):
    """
    Membatasi akses customer ke resource miliknya sendiri berdasarkan
    parameter path (default: id_user). Admin tetap dapat mengakses semua.

    JWT harus divalidasi terlebih dahulu oleh jwt_required.
    """

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):

            current_user = getattr(g, "current_user", None)

            if not isinstance(current_user, dict):
                return jsonify({
                    "status": "error",
                    "message": "User tidak terautentikasi."
                }), 401

            user_role = current_user.get("role")

            if not isinstance(user_role, str):
                return jsonify({
                    "status": "error",
                    "message": "Role pengguna tidak valid."
                }), 403

            # Admin bebas mengakses semua ID
            if user_role.lower() == "admin":
                return f(*args, **kwargs)

            if user_role.lower() != "customer":
                return jsonify({
                    "status": "error",
                    "message": "Akses ditolak: role pengguna tidak dikenali."
                }), 403

            target_id = kwargs.get(id_param)
            current_id = (
                current_user.get("id_user")
                or current_user.get("user_id")
                or current_user.get("sub")
            )

            if (
                not target_id
                or current_id is None
                or str(target_id) != str(current_id)
            ):
                return jsonify({
                    "status": "error",
                    "message": (
                        f"Akses ditolak: customer hanya dapat {action} "
                        "data miliknya sendiri."
                    )
                }), 403

            return f(*args, **kwargs)

        return decorated

    return decorator
