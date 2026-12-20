
from flask import Blueprint
from controllers import users_controller
from middleware.api_key import api_key_required

users_bp = Blueprint("users", __name__)


# =====================================
# GET ALL USERS
# =====================================

@users_bp.route("/api/users", methods=["GET"])
@api_key_required
def get_all():
    return users_controller.get_all()


# =====================================
# GET USER BY ID
# =====================================

@users_bp.route("/api/users/<string:id_user>", methods=["GET"])
@api_key_required
def get_by_id(id_user):
    return users_controller.get_by_id(id_user)


# =====================================
# CREATE USER (POST)
# =====================================

@users_bp.route("/api/users", methods=["POST"])
@api_key_required
def create():
    return users_controller.create()


# =====================================
# UPDATE USER (PUT)
# =====================================

@users_bp.route("/api/users/<string:id_user>", methods=["PUT"])
@api_key_required
def update(id_user):
    return users_controller.update(id_user, partial=False)


# =====================================
# PATCH USER
# =====================================

@users_bp.route("/api/users/<string:id_user>", methods=["PATCH"])
@api_key_required
def patch(id_user):
    return users_controller.update(id_user, partial=True)


# =====================================
# DELETE USER
# =====================================

@users_bp.route("/api/users/<string:id_user>", methods=["DELETE"])
@api_key_required
def delete(id_user):
    return users_controller.delete(id_user)
