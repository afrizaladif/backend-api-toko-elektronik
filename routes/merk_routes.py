
from flask import Blueprint
from controllers import merk_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


merk_bp = Blueprint(
    "merk",
    __name__,
    url_prefix="/api/merk"
)


# ==========================================
# GET - PUBLIC
# ==========================================

# Mengambil semua data merk
@merk_bp.route("", methods=["GET"])
@merk_bp.route("/", methods=["GET"])
def get_all_merk():
    return merk_controller.get_all()


# Mengambil merk berdasarkan ID
@merk_bp.route("/<string:id_merk>", methods=["GET"])
def get_merk_by_id(id_merk):
    return merk_controller.get_by_id(id_merk)


# ==========================================
# POST - ADMIN ONLY (JWT)
# ==========================================

# Menambahkan merk
@merk_bp.route("", methods=["POST"])
@merk_bp.route("/", methods=["POST"])
@jwt_required
@admin_required
def create_merk():
    return merk_controller.create()


# ==========================================
# PUT - ADMIN ONLY (JWT)
# ==========================================

# Mengubah seluruh data merk
@merk_bp.route("/<string:id_merk>", methods=["PUT"])
@jwt_required
@admin_required
def update_merk(id_merk):
    return merk_controller.update(id_merk)


# ==========================================
# PATCH - ADMIN ONLY (JWT)
# ==========================================

# Mengubah sebagian data merk
@merk_bp.route("/<string:id_merk>", methods=["PATCH"])
@jwt_required
@admin_required
def patch_merk(id_merk):
    return merk_controller.patch(id_merk)


# ==========================================
# DELETE - ADMIN ONLY (JWT)
# ==========================================

# Menghapus merk
@merk_bp.route("/<string:id_merk>", methods=["DELETE"])
@jwt_required
@admin_required
def delete_merk(id_merk):
    return merk_controller.delete(id_merk)


# ==========================================
# DELETE SEMUA MERK - ADMIN ONLY (JWT)
# ==========================================

@merk_bp.route("", methods=["DELETE"])
@merk_bp.route("/", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all_merk():
    return merk_controller.delete_all()
