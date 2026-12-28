
from flask import Blueprint
from controllers import supply_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


supply_bp = Blueprint("supply", __name__)


# ==========================================
# GET ALL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route("/api/supply", methods=["GET"])
@jwt_required
@admin_required
def get_all():
    return supply_controller.get_all()


# ==========================================
# GET SUPPLY BY ID - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route(
    "/api/supply/<string:id_supply>",
    methods=["GET"]
)
@jwt_required
@admin_required
def get_by_id(id_supply):
    return supply_controller.get_by_id(id_supply)


# ==========================================
# CREATE SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route("/api/supply", methods=["POST"])
@jwt_required
@admin_required
def create():
    return supply_controller.create()


# ==========================================
# UPDATE SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route(
    "/api/supply/<string:id_supply>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update(id_supply):
    return supply_controller.update(
        id_supply,
        partial=False
    )


# ==========================================
# PATCH SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route(
    "/api/supply/<string:id_supply>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch(id_supply):
    return supply_controller.update(
        id_supply,
        partial=True
    )


# ==========================================
# DELETE SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route(
    "/api/supply/<string:id_supply>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_supply):
    return supply_controller.delete(id_supply)


# ==========================================
# DELETE SEMUA SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@supply_bp.route("/api/supply", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return supply_controller.delete_all()
