from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flasgger import Swagger

# Password hashing
bcrypt = Bcrypt()

# Rate limiting
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per minute"]
)

# ==========================================
# SWAGGER CONFIGURATION
# ==========================================

swagger_template = {
    "swagger": "2.0",

    "info": {
        "title": "ElectroShop REST API",
        "description": """
        Dokumentasi REST API untuk sistem toko elektronik.

        API ini menyediakan layanan pengelolaan:
        - Users
        - Produk
        - Kategori
        - Merk
        - Supplier
        - Supply
        - Detail Supply
        - Unit Produk
        - Pembelian
        - Detail Pembelian

        Autentikasi menggunakan JSON Web Token (JWT).
        """,
        "version": "1.0.0"
    },

    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Masukkan token dengan format: Bearer <JWT>"
        }
    }
}


swagger_config = {
    "headers": [],

    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True
        }
    ],

    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/"
}


# Inisialisasi Swagger
swagger = Swagger()
