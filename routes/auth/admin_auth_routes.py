from flask import Blueprint

from extension import limiter

from controllers.auth.admin_auth_controller import (
    admin_login,
    create_admin
)

from middleware.jwt_auth import jwt_required
from middleware.admin_required import admin_required


# ==========================================
# BLUEPRINT ADMIN AUTHENTICATION
# ==========================================

admin_auth_bp = Blueprint(
    "admin_auth",
    __name__
)


# ==========================================
# REGISTRASI ADMIN
# ==========================================
# Endpoint:
# POST /api/admin/register
#
# Hanya Admin yang sudah login
# menggunakan JWT yang dapat mendaftarkan Admin baru.

@admin_auth_bp.route(
    "/admin/register",
    methods=["POST"]
)
@jwt_required
@admin_required
@limiter.limit("3 per minute")
def register_admin():
    return create_admin()


# ==========================================
# LOGIN ADMIN
# ==========================================
# Endpoint:
# POST /api/admin/login
#
# Login Admin menggunakan email dan password.
# Menghasilkan JWT Admin.

@admin_auth_bp.route(
    "/admin/login",
    methods=["POST"]
)
@limiter.limit("5 per minute")
def login_admin():
    return admin_login()