
from flask import Blueprint

from extension import limiter

from controllers.auth.admin_auth_controller import create_admin

from middleware.jwt_auth import jwt_required
from middleware.admin_required import admin_required


# ==========================================
# BLUEPRINT ADMIN
# ==========================================

admin_auth_bp = Blueprint(
    "admin_auth",
    __name__
)


# ==========================================
# REGISTRASI ADMIN
# ==========================================

@admin_auth_bp.route(
    "/admin/register",
    methods=["POST"]
)
@jwt_required
@admin_required
@limiter.limit("3 per minute")
def register_admin():
    return create_admin()
