
import time

from flask import request, g
from models import activity_log


# ==========================================
# REGISTER ACTIVITY LOGGER
# ==========================================

def register_activity_logger(app):

    # ==========================================
    # MENCATAT WAKTU AWAL REQUEST
    # ==========================================

    @app.before_request
    def mulai_menghitung_waktu():

        # Catat hanya request API
        if request.path.startswith("/api/"):
            g.request_start_time = time.perf_counter()


    # ==========================================
    # MENCATAT SEMUA AKTIVITAS API
    # ==========================================

    @app.after_request
    def catat_semua_aktivitas_api(response):

        # Catat hanya request API
        if not request.path.startswith("/api/"):
            return response

        # ==========================================
        # MENGHITUNG WAKTU EKSEKUSI
        # ==========================================

        waktu_mulai = getattr(
            g,
            "request_start_time",
            None
        )

        execution_time = None

        if waktu_mulai is not None:
            execution_time = round(
                time.perf_counter() - waktu_mulai,
                6
            )

        # ==========================================
        # MENGAMBIL ID USER
        # ==========================================

        current_user = getattr(
            g,
            "current_user",
            None
        )

        id_user = None

        if isinstance(current_user, dict):
            id_user = current_user.get("id_user")

        # ==========================================
        # MENGAMBIL INFORMASI REQUEST
        # ==========================================

        method = request.method
        endpoint = request.path
        status_code = response.status_code

        # ==========================================
        # MENENTUKAN NAMA AKTIVITAS
        # ==========================================

        # Aktivitas autentikasi
        if endpoint == "/api/login":
            aktivitas = "Login pengguna"

        elif endpoint == "/api/register":
            aktivitas = "Registrasi pengguna"

        elif endpoint == "/api/admin/login":
            aktivitas = "Login admin"

        elif endpoint == "/api/admin/register":
            aktivitas = "Registrasi admin"

        # Aktivitas berdasarkan HTTP Method
        elif method == "GET":
            aktivitas = "Mengambil data"

        elif method == "POST":
            aktivitas = "Menambahkan data"

        elif method == "PUT":
            aktivitas = "Memperbarui seluruh data"

        elif method == "PATCH":
            aktivitas = "Memperbarui sebagian data"

        elif method == "DELETE":
            aktivitas = "Menghapus data"

        else:
            aktivitas = "Mengakses API"

        # ==========================================
        # MENENTUKAN LEVEL LOG
        # ==========================================

        if 200 <= status_code < 400:

            level = "INFO"
            aktivitas += " berhasil"

        elif 400 <= status_code < 500:

            level = "WARNING"
            aktivitas += " gagal"

        else:

            level = "ERROR"
            aktivitas += " karena kesalahan server"

        # ==========================================
        # MENGAMBIL PESAN ERROR
        # ==========================================

        error_message = None

        if status_code >= 400:

            try:
                response_data = response.get_json(
                    silent=True
                )

                if isinstance(response_data, dict):

                    error_message = (
                        response_data.get("message")
                        or response_data.get("error")
                    )

            except Exception:
                error_message = None

        # ==========================================
        # MENYIMPAN ACTIVITY LOG
        # ==========================================

        try:

            activity_log.create(
                id_user=id_user,
                aktivitas=aktivitas,
                endpoint=endpoint[:255],
                method=method,
                status_code=status_code,
                ip_address=request.remote_addr,
                level=level,
                execution_time=execution_time,
                error_message=error_message
            )

        except Exception as error:

            # Kegagalan logging tidak boleh
            # merusak response API

            app.logger.error(
                "Gagal menyimpan activity log: %s",
                error
            )

        return response
