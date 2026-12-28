
from flask import Blueprint
from controllers import detail_pembelian_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required, customer_required


detail_pembelian_bp = Blueprint("detail_pembelian", __name__)


# ==========================================
# GET ALL DETAIL PEMBELIAN
# ADMIN DAN CUSTOMER (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian",
    methods=["GET"]
)
@jwt_required
def get_all():
    return detail_pembelian_controller.get_all()


# ==========================================
# GET DETAIL PEMBELIAN BY ID
# ADMIN DAN CUSTOMER (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian/<string:id_detail_pembelian>",
    methods=["GET"]
)
@jwt_required
def get_by_id(id_detail_pembelian):
    return detail_pembelian_controller.get_by_id(
        id_detail_pembelian
    )


# ==========================================
# CREATE DETAIL PEMBELIAN
# CUSTOMER ONLY (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian",
    methods=["POST"]
)
@jwt_required
@customer_required
def create():
    return detail_pembelian_controller.create()


# ==========================================
# UPDATE DETAIL PEMBELIAN
# ADMIN ONLY (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian/<string:id_detail_pembelian>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(id_detail_pembelian):
    return detail_pembelian_controller.update(
        id_detail_pembelian,
        partial=False
    )


# ==========================================
# PATCH DETAIL PEMBELIAN
# ADMIN ONLY (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian/<string:id_detail_pembelian>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(id_detail_pembelian):
    return detail_pembelian_controller.update(
        id_detail_pembelian,
        partial=True
    )


# ==========================================
# DELETE DETAIL PEMBELIAN
# ADMIN ONLY (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian/<string:id_detail_pembelian>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_detail_pembelian):
    return detail_pembelian_controller.delete(
        id_detail_pembelian
    )


# ==========================================
# DELETE SEMUA DETAIL PEMBELIAN
# ADMIN ONLY (JWT)
# ==========================================

@detail_pembelian_bp.route(
    "/api/detail_pembelian",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete_all():
    return detail_pembelian_controller.delete_all()
