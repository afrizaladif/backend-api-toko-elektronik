from flask import Blueprint

from extension import limiter

from controllers.auth.auth_controller import (
    login,
    register
)


# ==========================================
# BLUEPRINT AUTENTIKASI CUSTOMER
# ==========================================

auth_bp = Blueprint(
    "auth",
    __name__
)


# ==========================================
# REGISTRASI CUSTOMER
# ==========================================
# Endpoint:
# POST /api/register
#
# Registrasi publik.
# Role otomatis menjadi customer.

@auth_bp.route(
    "/register",
    methods=["POST"]
)
@limiter.limit("3 per minute")
def register_route():
    return register()


# ==========================================
# LOGIN CUSTOMER
# ==========================================
# Endpoint:
# POST /api/login
#
# Login menggunakan email dan password.
# Menghasilkan JWT Customer.

@auth_bp.route(
    "/login",
    methods=["POST"]
)
@limiter.limit("5 per minute")
def login_route():
    return login()