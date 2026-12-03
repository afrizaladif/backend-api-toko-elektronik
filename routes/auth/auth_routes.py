from flask import Blueprint
from controllers.auth.auth_controller import login
from extension import limiter

auth_bp = Blueprint("auth", __name__)


# Login Customer
@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login_route():
    return login()