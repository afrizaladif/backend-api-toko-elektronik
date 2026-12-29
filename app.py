
from flask import Flask, jsonify
from db import get_connection

# ==========================================
# IMPORT EXTENSIONS
# ==========================================
from extension import limiter, bcrypt
from docs.swagger import init_swagger, apply_docs_security

# ==========================================
# IMPORT SECURITY
# ==========================================
from security.cors import init_cors
from flask_talisman import Talisman

# ==========================================
# IMPORT MIDDLEWARE
# ==========================================
from middleware.activity_log import register_activity_logger

# ==========================================
# IMPORT ROUTES / BLUEPRINT
# ==========================================
from routes.users_routes import users_bp
from routes.produk_routes import produk_bp
from routes.pembelian_routes import pembelian_bp
from routes.supplier_routes import supplier_bp
from routes.detail_pembelian_routes import detail_pembelian_bp
from routes.unit_produk_routes import unit_produk_bp
from routes.supply_routes import supply_bp
from routes.detail_supply_routes import detail_supply_bp
from routes.merk_routes import merk_bp
from routes.kategori_routes import kategori_bp
from routes.activity_log_routes import activity_log_bp
from routes.admin_data_routes import admin_data_bp

# ==========================================
# IMPORT ROUTES AUTENTIKASI
# ==========================================
from routes.auth.auth_routes import auth_bp
from routes.auth.admin_auth_routes import admin_auth_bp

from pathlib import Path
from flask import Flask, jsonify, render_template

BASE_DIR = Path(__file__).resolve().parent
CLIENT_DIR = BASE_DIR / "website" / "client"

# ==========================================
# INISIALISASI FLASK
# ==========================================
app = Flask(
    __name__,
    template_folder=str(CLIENT_DIR),
    static_folder=str(CLIENT_DIR),
    static_url_path="/static"
)


# ==========================================
# INISIALISASI EXTENSIONS
# ==========================================
limiter.init_app(app)
bcrypt.init_app(app)
init_swagger(app)


# ==========================================
# KONFIGURASI CORS
# ==========================================
init_cors(app)


# ==========================================
# ACTIVITY LOGGER
# ==========================================
register_activity_logger(app)


# ==========================================
# CONTENT SECURITY POLICY (CSP)
# ==========================================
# Hanya sumber daya same-origin yang diizinkan untuk script.
# Font Google tetap diizinkan agar tampilan frontend tidak rusak.
# Swagger UI memiliki kebijakan CSP khusus di docs/swagger.py.
APP_CONTENT_SECURITY_POLICY = {
    "default-src": ["'self'"],
    "script-src": ["'self'"],
    "style-src": [
        "'self'",
        "https://fonts.googleapis.com"
    ],
    "font-src": [
        "'self'",
        "https://fonts.gstatic.com"
    ],
    "img-src": [
        "'self'",
        "data:"
    ],
    "connect-src": [
        "'self'",
        "http://127.0.0.1:5000",
        "http://localhost:5000"
    ],
    "object-src": ["'none'"],
    "base-uri": ["'self'"],
    "form-action": ["'self'"],
    "frame-ancestors": ["'none'"]
}

# ==========================================
# SECURITY HEADERS
# ==========================================
Talisman(
    app,
    force_https=False,
    strict_transport_security=False,
    frame_options="DENY",
    x_content_type_options=True,
    referrer_policy="no-referrer",
    content_security_policy=APP_CONTENT_SECURITY_POLICY
)
# ==========================================
# KEBIJAKAN CSP KHUSUS HALAMAN SWAGGER UI
# ==========================================
apply_docs_security(app)


# ==========================================
# REGISTRASI BLUEPRINT DATA UTAMA
# ==========================================
app.register_blueprint(users_bp)
app.register_blueprint(produk_bp)
app.register_blueprint(pembelian_bp)
app.register_blueprint(supplier_bp)
app.register_blueprint(detail_pembelian_bp)
app.register_blueprint(unit_produk_bp)
app.register_blueprint(supply_bp)
app.register_blueprint(detail_supply_bp)
app.register_blueprint(merk_bp)
app.register_blueprint(kategori_bp)
app.register_blueprint(activity_log_bp)
app.register_blueprint(admin_data_bp)


# ==========================================
# FRONTEND - HALAMAN LOGIN
# ==========================================

@app.route("/", methods=["GET"])
def login_page():
    return render_template("login.html")

@app.route("/register")
def register_page():
    return render_template("register.html")

# ==========================================
# FRONTEND - HALAMAN DASHBOARD
# ==========================================

@app.route("/dashboard", methods=["GET"])
def dashboard_page():
    return render_template("dashboard.html")

# ==========================================
# FRONTEND - HALAMAN ACTIVITY LOG
# ==========================================

@app.route("/activity-logs", methods=["GET"])
@app.route("/logs", methods=["GET"])
def activity_logs_page():
    return render_template("activity-logs.html")

# ==========================================
# REGISTRASI BLUEPRINT AUTENTIKASI
# ==========================================

# Autentikasi user
app.register_blueprint(
    auth_bp,
    url_prefix="/api"
)

# Autentikasi admin
app.register_blueprint(
    admin_auth_bp,
    url_prefix="/api"
)


# ==========================================
# API - STATUS BACKEND
# ==========================================
@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "status": "success",
        "message": "Backend API Toko Elektronik aktif.",
        "server": "Flask API"
    }), 200


# ==========================================
# API - PENGUJIAN CORS
# ==========================================
@app.route("/api/cors-test", methods=["GET"])
def cors_test():
    return jsonify({
        "status": "success",
        "message": "CORS berhasil! Frontend dapat mengakses backend Flask.",
        "server": "Flask API",
        "cors": "enabled"
    }), 200


# ==========================================
# CEK KONEKSI DATABASE
# ==========================================
@app.route("/test-db", methods=["GET"])
def test_db():

    conn = None

    try:
        conn = get_connection()

        if conn is None:
            return jsonify({
                "status": "error",
                "message": "Koneksi database gagal."
            }), 500

        if conn.is_connected():
            return jsonify({
                "status": "success",
                "message": "Koneksi database berhasil.",
                "database": "api"
            }), 200

        return jsonify({
            "status": "error",
            "message": "Koneksi database tidak aktif."
        }), 500

    except Exception as error:
        app.logger.error("Error koneksi database: %s", error)

        return jsonify({
            "status": "error",
            "message": "Tidak dapat terhubung ke database."
        }), 500

    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as error:
                app.logger.error(
                    "Error menutup koneksi database: %s",
                    error
                )


# ==========================================
# PENANGANAN ERROR 404
# ==========================================
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "code": 404,
        "message": "Endpoint tidak ditemukan."
    }), 404


# ==========================================
# PENANGANAN ERROR 429
# ==========================================
@app.errorhandler(429)
def handle_rate_limit(error):

    response = error.get_response()

    retry_after = response.headers.get(
        "Retry-After",
        "60"
    )

    try:
        retry_after = int(retry_after)
    except (ValueError, TypeError):
        retry_after = 60

    return jsonify({
        "status": "error",
        "code": 429,
        "message": "Terlalu banyak percobaan request.",
        "retry_after": retry_after
    }), 429, {
        "Retry-After": str(retry_after)
    }


# ==========================================
# PENANGANAN ERROR 500
# ==========================================
@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "status": "error",
        "code": 500,
        "message": "Terjadi kesalahan pada server."
    }), 500


# ==========================================
# MENJALANKAN FLASK
# ==========================================
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
