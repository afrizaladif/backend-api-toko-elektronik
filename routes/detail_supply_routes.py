
from flask import Blueprint
from controllers import detail_supply_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required


detail_supply_bp = Blueprint(
    "detail_supply",
    __name__,
    url_prefix="/api/detail-supply"
)


# ==========================================
# GET ALL DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route("/", methods=["GET"])
@jwt_required
@admin_required
def get_all_detail_supply():
    return detail_supply_controller.get_all()


# ==========================================
# GET DETAIL SUPPLY BY ID - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route(
    "/<string:id_detail_supply>",
    methods=["GET"]
)
@jwt_required
@admin_required
def get_detail_supply_by_id(id_detail_supply):
    return detail_supply_controller.get_by_id(id_detail_supply)


# ==========================================
# CREATE DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route("/", methods=["POST"])
@jwt_required
@admin_required
def create_detail_supply():
    return detail_supply_controller.create()


# ==========================================
# UPDATE DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route(
    "/<string:id_detail_supply>",
    methods=["PUT"]
)
@jwt_required
@admin_required
def update_detail_supply(id_detail_supply):
    return detail_supply_controller.update(id_detail_supply)


# ==========================================
# PATCH DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route(
    "/<string:id_detail_supply>",
    methods=["PATCH"]
)
@jwt_required
@admin_required
def patch_detail_supply(id_detail_supply):
    return detail_supply_controller.patch(id_detail_supply)


# ==========================================
# DELETE DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route(
    "/<string:id_detail_supply>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete_detail_supply(id_detail_supply):
    return detail_supply_controller.delete(id_detail_supply)


# ==========================================
# DELETE SEMUA DETAIL SUPPLY - ADMIN ONLY (JWT)
# ==========================================

@detail_supply_bp.route("/", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all_detail_supply():
    return detail_supply_controller.delete_all()
