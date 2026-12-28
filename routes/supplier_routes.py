
from flask import Blueprint
from controllers import supplier_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


supplier_bp = Blueprint("supplier", __name__)


# ==========================================
# GET ALL SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route("/api/supplier", methods=["GET"])
@jwt_required
@admin_required
def get_all():
    return supplier_controller.get_all()


# ==========================================
# GET SUPPLIER BY ID - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route(
    "/api/supplier/<string:id_supplier>",
    methods=["GET"]
)
@jwt_required
@admin_required
def get_by_id(id_supplier):
    return supplier_controller.get_by_id(id_supplier)


# ==========================================
# CREATE SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route("/api/supplier", methods=["POST"])
@jwt_required
@admin_required
def create():
    return supplier_controller.create()


# ==========================================
# UPDATE SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route(
    "/api/supplier/<string:id_supplier>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(id_supplier):
    return supplier_controller.update(
        id_supplier,
        partial=False
    )


# ==========================================
# PATCH SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route(
    "/api/supplier/<string:id_supplier>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(id_supplier):
    return supplier_controller.update(
        id_supplier,
        partial=True
    )


# ==========================================
# DELETE SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route(
    "/api/supplier/<string:id_supplier>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_supplier):
    return supplier_controller.delete(id_supplier)


# ==========================================
# DELETE SEMUA SUPPLIER - ADMIN ONLY (JWT)
# ==========================================

@supplier_bp.route("/api/supplier", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return supplier_controller.delete_all()
