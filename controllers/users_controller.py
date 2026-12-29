
import re

from flask import request, g, current_app
from models import users
from utils.sanitizer import sanitize_text


# =====================================
# FIELD YANG BOLEH DIKIRIM PENGGUNA
# =====================================

FIELDS = {
    "nama_user": 100,
    "email": 100,
    "password": 72,
    "no_telepon": 20
}

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72


# =====================================
# HELPER RESPONSE
# =====================================

def error_response(message, status_code):
    return {
        "status": "error",
        "message": message
    }, status_code


# =====================================
# VALIDASI ID USER
# =====================================

def validate_id_user(id_user):

    if not isinstance(id_user, str):
        return False

    id_user = id_user.strip()

    if not id_user or len(id_user) > 20:
        return False

    return bool(
        re.fullmatch(r"[A-Za-z0-9_-]+", id_user)
    )


# =====================================
# MENGHILANGKAN PASSWORD DARI RESPONSE
# =====================================

def public_user(data):

    if isinstance(data, dict):
        return {
            key: value
            for key, value in data.items()
            if key not in (
                "password",
                "password_hash"
            )
        }

    return data


def public_users(data):

    if isinstance(data, list):
        return [
            public_user(user)
            for user in data
        ]

    return data


# =====================================
# NORMALISASI DATA
# =====================================

def normalize_data(data):

    normalized = data.copy()

    # Password tidak disanitasi atau di-strip.
    # Karakter khusus dan spasi tetap dipertahankan.
    for field in ("nama_user", "email", "no_telepon"):

        if field in normalized:

            if not isinstance(normalized[field], str):
                continue

            normalized[field] = sanitize_text(
                normalized[field]
            )

    # Email disimpan dalam huruf kecil.
    if "email" in normalized:
        normalized["email"] = normalized["email"].lower()

    return normalized


# =====================================
# VALIDASI NAMA USER
# =====================================

def validate_nama_user(value):

    if not isinstance(value, str):
        return "nama_user harus berupa teks"

    if not value:
        return "nama_user tidak boleh kosong"

    if len(value) > FIELDS["nama_user"]:
        return "nama_user maksimal 100 karakter"

    # Mengizinkan huruf Unicode, angka, spasi,
    # titik, apostrof, dan tanda hubung.
    # Menolak tag HTML dan karakter yang tidak valid.
    if not re.fullmatch(
        r"[^\W\d_][\w .'-]*",
        value,
        re.UNICODE
    ):
        return "nama_user mengandung karakter yang tidak valid"

    if re.search(r"[\x00-\x1F\x7F]", value):
        return "nama_user mengandung karakter kontrol yang tidak valid"

    return None


# =====================================
# VALIDASI EMAIL
# =====================================

def validate_email(value):

    if not isinstance(value, str):
        return "email harus berupa teks"

    if not value:
        return "email tidak boleh kosong"

    if len(value) > FIELDS["email"]:
        return "email maksimal 100 karakter"

    email_pattern = (
        r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
        r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
    )

    if not re.fullmatch(email_pattern, value):
        return "Format email tidak valid"

    if ".." in value:
        return "Format email tidak valid"

    return None


# =====================================
# VALIDASI PASSWORD
# =====================================

def validate_password(value):

    if not isinstance(value, str):
        return "password harus berupa teks"

    if not value:
        return "password tidak boleh kosong"

    if len(value) < MIN_PASSWORD_LENGTH:
        return "Password minimal 8 karakter"

    if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return "Password maksimal 72 byte"

    # Password boleh mengandung karakter khusus,
    # termasuk <, >, tanda kutip, dan spasi.
    # Password tidak disanitasi.
    if re.search(
        r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]",
        value
    ):
        return "Password mengandung karakter kontrol yang tidak valid"

    return None


# =====================================
# VALIDASI NOMOR TELEPON
# =====================================

def validate_no_telepon(value):

    if not isinstance(value, str):
        return "no_telepon harus berupa teks"

    if not value:
        return "no_telepon tidak boleh kosong"

    if len(value) > FIELDS["no_telepon"]:
        return "no_telepon maksimal 20 karakter"

    if not re.fullmatch(r"[0-9+() -]+", value):
        return "Nomor telepon mengandung karakter yang tidak valid"

    jumlah_digit = sum(
        char.isdigit() for char in value
    )

    if not 8 <= jumlah_digit <= 15:
        return "Nomor telepon harus terdiri dari 8 sampai 15 angka"

    return None


# =====================================
# VALIDASI DATA USER
# =====================================

def validate(data, required_fields):

    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    # Menolak field yang tidak dikenal.
    unknown = set(data.keys()) - set(FIELDS.keys())

    if unknown:
        return (
            "Field tidak dikenal: "
            + ", ".join(sorted(unknown))
        )

    # Memeriksa field wajib.
    for field in required_fields:

        if field not in data:
            return f"{field} wajib dikirim"

        value = data[field]

        if field == "nama_user":
            error = validate_nama_user(value)

        elif field == "email":
            error = validate_email(value)

        elif field == "password":
            error = validate_password(value)

        elif field == "no_telepon":
            error = validate_no_telepon(value)

        else:
            error = None

        if error:
            return error

    return None


# =====================================
# GET ALL USERS
# =====================================

def get_all():

    try:
        data = users.get_all()

        return {
            "message": "Data user berhasil diambil",
            "data": public_users(data)
        }, 200

    except Exception:
        current_app.logger.exception(
            "ERROR GET ALL USERS"
        )

        return error_response(
            "Terjadi kesalahan pada server",
            500
        )


# =====================================
# GET USER BY ID
# =====================================

def get_by_id(id_user):

    if not validate_id_user(id_user):
        return error_response(
            "ID user tidak valid",
            400
        )

    try:
        data = users.get_by_id(id_user)

        if data is None:
            return error_response(
                "User tidak ditemukan",
                404
            )

        return {
            "message": "Data user berhasil diambil",
            "data": public_user(data)
        }, 200

    except Exception:
        current_app.logger.exception(
            "ERROR GET USER"
        )

        return error_response(
            "Terjadi kesalahan pada server",
            500
        )


# =====================================
# CREATE USER (POST)
# =====================================

def create():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Body harus berupa JSON object",
            400
        )

    # Semua field wajib saat registrasi.
    error = validate(data, list(FIELDS.keys()))

    if error:
        return error_response(error, 400)

    try:
        # Normalisasi data teks.
        data = normalize_data(data)

        # Validasi ulang setelah normalisasi.
        error = validate(data, list(FIELDS.keys()))

        if error:
            return error_response(error, 400)

        # Password dikirim ke model.
        # Hashing dilakukan di models/users.py.
        user_data = {
            field: data[field]
            for field in FIELDS
        }

        # ID dibuat otomatis oleh model.
        # Role otomatis customer.
        id_user = users.create(user_data)

        return {
            "message": "User berhasil ditambahkan",
            "data": {
                "id_user": id_user,
                "nama_user": data["nama_user"],
                "email": data["email"],
                "no_telepon": data["no_telepon"],
                "role": "customer"
            }
        }, 201

    except ValueError as error:
        return error_response(
            str(error),
            400
        )

    except Exception as error:
        current_app.logger.exception(
            "ERROR CREATE USER"
        )

        if getattr(error, "errno", None) == 1062:
            return error_response(
                "Email sudah digunakan",
                409
            )

        return error_response(
            "Gagal menambahkan user",
            500
        )


# =====================================
# UPDATE USER (PUT & PATCH)
# =====================================

def update(id_user, partial=False):

    if not validate_id_user(id_user):
        return error_response(
            "ID user tidak valid",
            400
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Body harus berupa JSON object",
            400
        )

    if not data:
        return error_response(
            "Kirim data yang ingin diperbarui",
            400
        )

    # PUT wajib mengirim seluruh field.
    # PATCH hanya memvalidasi field yang dikirim.
    required_fields = (
        list(data.keys())
        if partial
        else list(FIELDS.keys())
    )

    error = validate(data, required_fields)

    if error:
        return error_response(error, 400)

    try:
        # Normalisasi data teks.
        update_data = normalize_data(data)

        # Validasi ulang setelah normalisasi.
        error = validate(update_data, required_fields)

        if error:
            return error_response(error, 400)

        # Memeriksa keberadaan user.
        existing = users.get_by_id(id_user)

        if existing is None:
            return error_response(
                "User tidak ditemukan",
                404
            )

        if partial:

            # PATCH memperbarui sebagian data.
            # Model menangani hashing jika password dikirim.
            users.patch(id_user, update_data)

        else:

            # PUT memperbarui seluruh data.
            # Model menangani hashing password.
            users.update(id_user, update_data)

        # Mengambil data terbaru setelah perubahan.
        updated_user = users.get_by_id(id_user)

        if updated_user is None:
            return error_response(
                "Data user tidak ditemukan setelah diperbarui",
                404
            )

        return {
            "message": "Data user berhasil diperbarui",
            "data": public_user(updated_user)
        }, 200

    except ValueError as error:
        return error_response(
            str(error),
            400
        )

    except Exception as error:
        current_app.logger.exception(
            "ERROR UPDATE USER"
        )

        if getattr(error, "errno", None) == 1062:
            return error_response(
                "Email sudah digunakan",
                409
            )

        return error_response(
            "Gagal memperbarui data user",
            500
        )


# =====================================
# DELETE USER
# =====================================

def delete(id_user):

    if not validate_id_user(id_user):
        return error_response(
            "ID user tidak valid",
            400
        )

    try:
        existing = users.get_by_id(id_user)

        if existing is None:
            return error_response(
                "User tidak ditemukan",
                404
            )

        users.delete(id_user)

        return {
            "message": "User berhasil dihapus"
        }, 200

    except Exception as error:
        current_app.logger.exception(
            "ERROR DELETE USER"
        )

        # MySQL foreign key constraint.
        if getattr(error, "errno", None) == 1451:
            return error_response(
                "User tidak dapat dihapus karena masih memiliki data terkait",
                409
            )

        return error_response(
            "Terjadi kesalahan saat menghapus user",
            500
        )


# =====================================
# DELETE SEMUA USER
# KECUALI ADMIN AKTIF
# =====================================

def delete_all():

    try:
        current_user = getattr(g, "current_user", None) or {}

        current_admin_id = (
            current_user.get("id_user")
            or current_user.get("id")
        )

        total = users.delete_all(
            exclude_id=current_admin_id
        )

        return {
            "message": (
                "Semua data user berhasil dihapus "
                f"({total} data). "
                "Akun admin yang sedang login dipertahankan."
            ),
            "terhapus": total
        }, 200

    except Exception as error:
        current_app.logger.exception(
            "ERROR DELETE ALL USER"
        )

        if getattr(error, "errno", None) == 1451:
            return error_response(
                "User tidak dapat dihapus semua karena masih memiliki data terkait",
                409
            )

        return error_response(
            "Terjadi kesalahan saat menghapus semua user",
            500
        )
