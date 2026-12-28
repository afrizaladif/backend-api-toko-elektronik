
from flask import Blueprint
from controllers import pembelian_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required, customer_required


pembelian_bp = Blueprint("pembelian", __name__)


# ==========================================
# GET - ADMIN DAN CUSTOMER
# ==========================================

@pembelian_bp.route("/api/pembelian", methods=["GET"])
@jwt_required
def get_all():
    return pembelian_controller.get_all()


@pembelian_bp.route(
    "/api/pembelian/<string:id_pembelian>",
    methods=["GET"]
)
@jwt_required
def get_by_id(id_pembelian):
    return pembelian_controller.get_by_id(id_pembelian)


# ==========================================
# POST - CUSTOMER ONLY
# ==========================================

@pembelian_bp.route("/api/pembelian", methods=["POST"])
@jwt_required
@customer_required
def create():
    return pembelian_controller.create()


# ==========================================
# PUT - ADMIN ONLY
# ==========================================

@pembelian_bp.route(
    "/api/pembelian/<string:id_pembelian>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(id_pembelian):
    return pembelian_controller.update(
        id_pembelian,
        partial=False
    )


# ==========================================
# PATCH - ADMIN ONLY
# ==========================================

@pembelian_bp.route(
    "/api/pembelian/<string:id_pembelian>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(id_pembelian):
    return pembelian_controller.update(
        id_pembelian,
        partial=True
    )


# ==========================================
# DELETE - ADMIN ONLY
# ==========================================

@pembelian_bp.route(
    "/api/pembelian/<string:id_pembelian>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_pembelian):
    return pembelian_controller.delete(id_pembelian)


# ==========================================
# DELETE SEMUA PEMBELIAN - ADMIN ONLY
# ==========================================

@pembelian_bp.route("/api/pembelian", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return pembelian_controller.delete_all()
