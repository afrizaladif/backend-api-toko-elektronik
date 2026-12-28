from flask import Blueprint

from controllers import admin_data_controller

from middleware.jwt_auth import jwt_required
from middleware.admin_required import admin_required


# ==========================================
# BLUEPRINT ADMIN DATA
# ==========================================

admin_data_bp = Blueprint(
    "admin_data",
    __name__
)


# ==========================================
# RESET / HAPUS SEMUA DATA
# HANYA ADMIN
# ==========================================

@admin_data_bp.route(
    "/api/admin/reset-data",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete_all_data():
    return admin_data_controller.delete_all_data()
