
from flask import Blueprint

from extension import limiter

from controllers.auth.auth_controller import (
    login,
    register
)


# =====================================
# BLUEPRINT AUTENTIKASI
# =====================================

auth_bp = Blueprint("auth", __name__)


# =====================================
# REGISTER USER
# =====================================

@auth_bp.route("/register", methods=["POST"])
@limiter.limit("3 per minute")
def register_route():
    return register()


# =====================================
# LOGIN USER
# =====================================

@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login_route():
    return login()
