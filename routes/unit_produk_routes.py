
from flask import Blueprint
from controllers import unit_produk_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


unit_produk_bp = Blueprint("unit_produk", __name__)


# ==========================================
# GET ALL UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route("/api/unit_produk", methods=["GET"])
@jwt_required
@admin_required
def get_all():
    return unit_produk_controller.get_all()


# ==========================================
# GET UNIT PRODUK BY KODE SERIAL - ADMIN ONLY
# ==========================================

@unit_produk_bp.route(
    "/api/unit_produk/<string:kode_serial>",
    methods=["GET"]
)
@jwt_required
@admin_required
def get_by_id(kode_serial):
    return unit_produk_controller.get_by_id(kode_serial)


# ==========================================
# CREATE UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route("/api/unit_produk", methods=["POST"])
@jwt_required
@admin_required
def create():
    return unit_produk_controller.create()


# ==========================================
# UPDATE UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route(
    "/api/unit_produk/<string:kode_serial>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(kode_serial):
    return unit_produk_controller.update(
        kode_serial,
        partial=False
    )


# ==========================================
# PATCH UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route(
    "/api/unit_produk/<string:kode_serial>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(kode_serial):
    return unit_produk_controller.update(
        kode_serial,
        partial=True
    )


# ==========================================
# DELETE UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route(
    "/api/unit_produk/<string:kode_serial>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(kode_serial):
    return unit_produk_controller.delete(kode_serial)


# ==========================================
# DELETE SEMUA UNIT PRODUK - ADMIN ONLY (JWT)
# ==========================================

@unit_produk_bp.route("/api/unit_produk", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return unit_produk_controller.delete_all()
