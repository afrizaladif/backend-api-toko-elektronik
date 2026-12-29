
import re

from datetime import datetime
from flask import request
from models import pembelian
from utils.sanitizer import sanitize_dict


# ==========================================
# FIELD PEMBELIAN YANG DAPAT DIUBAH
# ==========================================

EDITABLE_FIELDS = {
    "id_customer",
    "tanggal_pembelian",
    "total_harga",
    "tipe_diskon"
}


# ==========================================
# VALIDASI IDENTIFIER
# ==========================================

def validate_identifier(field, value, max_length=20):
    """
    Memvalidasi ID agar hanya berisi huruf,
    angka, tanda hubung, dan underscore.
    """

    if not isinstance(value, str):
        return f"{field} harus berupa teks"

    value = value.strip()

    if not value:
        return f"{field} tidak boleh kosong"

    if len(value) > max_length:
        return f"{field} maksimal {max_length} karakter"

    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        return (
            f"{field} hanya boleh berisi huruf, angka, "
            "tanda hubung, dan underscore"
        )

    return None


# ==========================================
# NORMALISASI DATA
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field teks sebelum diproses.
    """

    normalized = data.copy()

    text_fields = {
        "id_pembelian",
        "id_customer",
        "tanggal_pembelian"
    }

    for field in text_fields:

        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# VALIDASI DATA PEMBELIAN
# ==========================================

def validate(data, partial=False, allow_id=False):
    """
    Memvalidasi data pembelian.

    partial=True:
        Digunakan untuk PATCH.
        Hanya field yang dikirim yang divalidasi.

    allow_id=True:
        Digunakan untuk POST.
        id_pembelian boleh dikirim.
    """

    # Memastikan body berupa JSON object
    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    # Memeriksa field kosong
    if not data:
        return "Body tidak boleh kosong"

    # Field yang diperbolehkan
    allowed_fields = set(EDITABLE_FIELDS)

    if allow_id:
        allowed_fields.add("id_pembelian")

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - allowed_fields

    if unknown:
        return "Field tidak dikenal: " + ", ".join(sorted(unknown))

    # ID pembelian tidak boleh diubah melalui PUT/PATCH
    if not allow_id and "id_pembelian" in data:
        return "id_pembelian tidak boleh diubah"

    # POST dan PUT wajib mengirim seluruh field
    if not partial:

        required_fields = set(EDITABLE_FIELDS)

        if allow_id:
            required_fields.add("id_pembelian")

        missing = required_fields - set(data.keys())

        if missing:
            return "Field wajib dikirim: " + ", ".join(sorted(missing))

    # PATCH wajib mengirim minimal satu field
    elif not data:
        return "Kirim minimal satu field yang ingin diubah"

    # ======================================
    # VALIDASI ID PEMBELIAN
    # ======================================

    if "id_pembelian" in data:

        error = validate_identifier(
            "id_pembelian",
            data["id_pembelian"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI ID CUSTOMER
    # ======================================

    if "id_customer" in data:

        error = validate_identifier(
            "id_customer",
            data["id_customer"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI TANGGAL PEMBELIAN
    # ======================================

    if "tanggal_pembelian" in data:

        value = data["tanggal_pembelian"]

        if not isinstance(value, str):
            return "tanggal_pembelian harus berupa teks"

        value = value.strip()

        if not value:
            return "tanggal_pembelian tidak boleh kosong"

        try:

            datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )

        except ValueError:
            return "Format tanggal harus berupa tanggal ISO yang valid"

    # ======================================
    # VALIDASI TOTAL HARGA
    # ======================================

    if "total_harga" in data:

        value = data["total_harga"]

        if isinstance(value, bool) or not isinstance(value, int):
            return "total_harga harus berupa bilangan bulat"

        if value < 0:
            return "total_harga tidak boleh negatif"

    # ======================================
    # VALIDASI TIPE DISKON
    # ======================================

    if "tipe_diskon" in data:

        value = data["tipe_diskon"]

        if isinstance(value, bool) or not isinstance(value, int):
            return "tipe_diskon harus berupa bilangan bulat"

        if not -128 <= value <= 127:
            return "tipe_diskon di luar rentang TINYINT bertanda"

    return None


# ==========================================
# GET SEMUA PEMBELIAN
# ==========================================

def get_all():

    try:

        return {
            "message": "Data pembelian berhasil diambil",
            "data": pembelian.get_all()
        }, 200

    except Exception as e:

        print("ERROR GET ALL PEMBELIAN:", repr(e))

        return {
            "message": "Gagal mengambil data pembelian"
        }, 500


# ==========================================
# GET PEMBELIAN BERDASARKAN ID
# ==========================================

def get_by_id(id_pembelian):

    error = validate_identifier(
        "id_pembelian",
        id_pembelian
    )

    if error:
        return {
            "message": error
        }, 400

    try:

        data = pembelian.get_by_id(id_pembelian)

        if data is None:
            return {
                "message": "Pembelian tidak ditemukan"
            }, 404

        return {
            "data": data
        }, 200

    except Exception as e:

        print("ERROR GET PEMBELIAN:", repr(e))

        return {
            "message": "Gagal mengambil data pembelian"
        }, 500


# ==========================================
# POST TAMBAH PEMBELIAN
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh data termasuk ID pembelian
    error = validate(
        data,
        allow_id=True
    )

    if error:
        return {
            "message": error
        }, 400

    # Normalisasi data
    data = normalize_data(data)

    id_pembelian = data["id_pembelian"]

    try:

        # Memeriksa apakah ID sudah digunakan
        if pembelian.get_by_id(id_pembelian) is not None:
            return {
                "message": "ID pembelian sudah digunakan"
            }, 409

        # Menyimpan data pembelian
        pembelian.create(data)

        data_baru = pembelian.get_by_id(id_pembelian)

        return {
            "message": "Pembelian berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }, 201

    except Exception as e:

        print("ERROR CREATE PEMBELIAN:", repr(e))

        return {
            "message": (
                "Gagal menambahkan pembelian. "
                "Periksa id_customer dan format data."
            )
        }, 400


# ==========================================
# PUT DAN PATCH PEMBELIAN
# ==========================================

def update(id_pembelian, partial=False):

    # Validasi ID pada URL
    error = validate_identifier(
        "id_pembelian",
        id_pembelian
    )

    if error:
        return {
            "message": error
        }, 400

    # Memeriksa keberadaan pembelian
    try:

        existing = pembelian.get_by_id(id_pembelian)

    except Exception as e:

        print("ERROR CHECK PEMBELIAN:", repr(e))

        return {
            "message": "Gagal mengambil data pembelian"
        }, 500

    if existing is None:
        return {
            "message": "Pembelian tidak ditemukan"
        }, 404

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi data
    error = validate(
        data,
        partial=partial
    )

    if error:
        return {
            "message": error
        }, 400

    # Normalisasi data
    data = normalize_data(data)

    try:

        if partial:

            # PATCH hanya memperbarui field yang dikirim
            update_data = data

            pembelian.patch(
                id_pembelian,
                update_data
            )

        else:

            # PUT mengganti seluruh field yang dapat diedit
            update_data = data

            pembelian.update(
                id_pembelian,
                update_data
            )

        # Mengambil data terbaru dari database
        data_baru = pembelian.get_by_id(id_pembelian)

        return {
            "message": "Pembelian berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "id_pembelian": id_pembelian,
                **update_data
            }
        }, 200

    except Exception as e:

        print("ERROR UPDATE PEMBELIAN:", repr(e))

        return {
            "message": "Gagal memperbarui data pembelian"
        }, 400


# ==========================================
# DELETE PEMBELIAN
# ==========================================

def delete(id_pembelian):

    error = validate_identifier(
        "id_pembelian",
        id_pembelian
    )

    if error:
        return {
            "message": error
        }, 400

    try:

        # Memeriksa keberadaan pembelian
        if pembelian.get_by_id(id_pembelian) is None:
            return {
                "message": "Pembelian tidak ditemukan"
            }, 404

        # Menghapus pembelian
        pembelian.delete(id_pembelian)

        return {
            "message": "Pembelian berhasil dihapus"
        }, 200

    except Exception as e:

        print("ERROR DELETE PEMBELIAN:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return {
                "message": (
                    "Pembelian tidak dapat dihapus karena "
                    "masih memiliki detail pembelian."
                )
            }, 409

        return {
            "message": "Gagal menghapus data pembelian"
        }, 500


# ==========================================
# DELETE SEMUA PEMBELIAN
# ==========================================

def delete_all():

    try:

        total = pembelian.delete_all()

        return {
            "message": (
                f"Semua data pembelian berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }, 200

    except Exception as e:

        print("ERROR DELETE ALL PEMBELIAN:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return {
                "message": (
                    "Data pembelian tidak dapat dihapus semua karena "
                    "masih memiliki detail pembelian."
                )
            }, 409

        return {
            "message": "Gagal menghapus semua data pembelian"
        }, 500
