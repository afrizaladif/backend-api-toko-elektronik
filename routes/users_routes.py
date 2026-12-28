
from flask import Blueprint
from controllers import users_controller

from middleware.jwt_auth import jwt_required
from middleware.rbac import admin_required, self_or_admin_required


users_bp = Blueprint("users", __name__)


# ==========================================
# GET ALL USERS - ADMIN ONLY
# ==========================================

@users_bp.route("/api/users", methods=["GET"])
@jwt_required
@admin_required
def get_all():
    return users_controller.get_all()


# ==========================================
# GET USER BY ID - ADMIN / CUSTOMER
# ==========================================

@users_bp.route(
    "/api/users/<string:id_user>",
    methods=["GET"]
)
@jwt_required
@self_or_admin_required("id_user", "melihat")
def get_by_id(id_user):
    return users_controller.get_by_id(id_user)


# ==========================================
# CREATE USER - PUBLIC (REGISTER)
# ==========================================

@users_bp.route("/api/users", methods=["POST"])
def create():
    return users_controller.create()


# ==========================================
# UPDATE USER - ADMIN / CUSTOMER
# ==========================================

@users_bp.route(
    "/api/users/<string:id_user>",
    methods=["PUT"]
)
@jwt_required
@self_or_admin_required("id_user", "mengubah")
def update(id_user):
    return users_controller.update(
        id_user,
        partial=False
    )


# ==========================================
# PATCH USER - ADMIN / CUSTOMER
# ==========================================

@users_bp.route(
    "/api/users/<string:id_user>",
    methods=["PATCH"]
)
@jwt_required
@self_or_admin_required("id_user", "mengubah")
def patch(id_user):
    return users_controller.update(
        id_user,
        partial=True
    )


# ==========================================
# DELETE USER - ADMIN ONLY
# ==========================================

@users_bp.route(
    "/api/users/<string:id_user>",
    methods=["DELETE"]
)
@jwt_required
@admin_required
def delete(id_user):
    return users_controller.delete(id_user)


# ==========================================
# DELETE SEMUA USERS - ADMIN ONLY
# Akun admin yang sedang login dipertahankan
# ==========================================

@users_bp.route("/api/users", methods=["DELETE"])
@jwt_required
@admin_required
def delete_all():
    return users_controller.delete_all()
