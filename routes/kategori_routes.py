
from flask import Blueprint
from controllers import kategori_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


kategori_bp = Blueprint("kategori", __name__)


# ==========================================
# GET - PUBLIC
# ==========================================

@kategori_bp.route("/api/kategori", methods=["GET"])
def get_all():
    return kategori_controller.get_all()


@kategori_bp.route(
    "/api/kategori/<string:id_kategori>",
    methods=["GET"]
)
def get_by_id(id_kategori):
    return kategori_controller.get_by_id(id_kategori)


# ==========================================
# POST - ADMIN ONLY (JWT)
# ==========================================

@kategori_bp.route("/api/kategori", methods=["POST"])
@jwt_required
@admin_required
def create():
    return kategori_controller.create()


# ==========================================
# PUT - ADMIN ONLY (JWT)
# ==========================================

@kategori_bp.route(
    "/api/kategori/<string:id_kategori>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(id_kategori):
    return kategori_controller.update(
        id_kategori,
        partial=False
    )


# ==========================================
# PATCH - ADMIN ONLY (JWT)
# ==========================================

@kategori_bp.route(
    "/api/kategori/<string:id_kategori>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(id_kategori):
    return kategori_controller.update(
        id_kategori,
        partial=True
    )


# ==========================================
# DELETE - ADMIN ONLY (JWT)
# ==========================================

@kategori_bp.route(
    "/api/kategori/<string:id_kategori>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_kategori):
    return kategori_controller.delete(id_kategori)


# ==========================================
# DELETE SEMUA KATEGORI - ADMIN ONLY (JWT)
# ==========================================

@kategori_bp.route("/api/kategori", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return kategori_controller.delete_all()
