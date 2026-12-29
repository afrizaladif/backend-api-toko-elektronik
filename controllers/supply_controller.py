
import re
from datetime import datetime

from flask import request, jsonify
from models import supply
from utils.sanitizer import sanitize_dict


# ==========================================
# FIELD SUPPLY YANG DAPAT DIUBAH
# ==========================================

EDITABLE_FIELDS = {
    "id_supplier",
    "tanggal_supply"
}


# ==========================================
# VALIDASI ID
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
            f"{field} hanya boleh berisi huruf, "
            "angka, tanda hubung, dan underscore"
        )

    return None


# ==========================================
# VALIDASI TANGGAL SUPPLY
# ==========================================

def validate_tanggal_supply(value):
    """
    Memastikan tanggal supply memiliki format
    tanggal/waktu ISO yang valid.
    """

    if not isinstance(value, str):
        return "tanggal_supply harus berupa teks tanggal/waktu"

    value = value.strip()

    if not value:
        return "tanggal_supply tidak boleh kosong"

    try:
        datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    except ValueError:
        return (
            "Format tanggal_supply harus berupa "
            "tanggal/waktu ISO yang valid"
        )

    return None


# ==========================================
# NORMALISASI DATA SUPPLY
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field teks.
    """

    normalized = data.copy()

    text_fields = {
        "id_supply",
        "id_supplier",
        "tanggal_supply"
    }

    for field in text_fields:
        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# VALIDASI DATA SUPPLY
# ==========================================

def validate(data, partial=False, allow_id=False):
    """
    Memvalidasi data supply.

    partial=True:
        Digunakan untuk PATCH.
        Hanya field yang dikirim yang divalidasi.

    allow_id=True:
        Digunakan untuk POST.
        id_supply boleh dikirim.
    """

    # Memastikan body berupa JSON object
    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    if not data:
        return "Body tidak boleh kosong"

    # Field yang diperbolehkan
    allowed_fields = set(EDITABLE_FIELDS)

    if allow_id:
        allowed_fields.add("id_supply")

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - allowed_fields

    if unknown:
        return "Field tidak dikenal: " + ", ".join(sorted(unknown))

    # ID supply tidak boleh diubah melalui PUT/PATCH
    if not allow_id and "id_supply" in data:
        return "id_supply tidak boleh diubah"

    # POST dan PUT wajib mengirim seluruh field
    if not partial:

        required_fields = set(EDITABLE_FIELDS)

        if allow_id:
            required_fields.add("id_supply")

        missing = required_fields - set(data.keys())

        if missing:
            return "Field wajib dikirim: " + ", ".join(sorted(missing))

    # PATCH wajib mengirim minimal satu field
    elif not data:
        return "Kirim minimal satu field yang ingin diubah"

    # ======================================
    # VALIDASI ID SUPPLY
    # ======================================

    if "id_supply" in data:

        error = validate_identifier(
            "id_supply",
            data["id_supply"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI ID SUPPLIER
    # ======================================

    if "id_supplier" in data:

        error = validate_identifier(
            "id_supplier",
            data["id_supplier"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI TANGGAL SUPPLY
    # ======================================

    if "tanggal_supply" in data:

        error = validate_tanggal_supply(
            data["tanggal_supply"]
        )

        if error:
            return error

    return None


# ==========================================
# GET SEMUA SUPPLY
# ==========================================

def get_all():

    try:

        return jsonify({
            "message": "Data supply berhasil diambil",
            "data": supply.get_all()
        }), 200

    except Exception as e:

        print("ERROR GET ALL SUPPLY:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data supply"
        }), 500


# ==========================================
# GET SUPPLY BERDASARKAN ID
# ==========================================

def get_by_id(id_supply):

    # Validasi ID pada URL
    error = validate_identifier(
        "id_supply",
        id_supply
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        data = supply.get_by_id(id_supply)

        if data is None:
            return jsonify({
                "message": "Data supply tidak ditemukan"
            }), 404

        return jsonify({
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET SUPPLY:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data supply"
        }), 500


# ==========================================
# POST TAMBAH SUPPLY
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh data termasuk ID supply
    error = validate(
        data,
        allow_id=True
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalize_data(data)

    id_supply = data["id_supply"]

    try:

        # Memeriksa apakah ID supply sudah digunakan
        if supply.get_by_id(id_supply) is not None:
            return jsonify({
                "message": "ID supply sudah digunakan"
            }), 409

        # Menyimpan data supply
        supply.create(data)

        data_baru = supply.get_by_id(id_supply)

        return jsonify({
            "message": "Data supply berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }), 201

    except Exception as e:

        print("ERROR CREATE SUPPLY:", repr(e))

        return jsonify({
            "message": (
                "Gagal menambahkan supply. "
                "Periksa id_supplier dan format tanggal."
            )
        }), 400


# ==========================================
# PUT DAN PATCH SUPPLY
# ==========================================

def update(id_supply, partial=False):

    # Validasi ID pada URL
    error = validate_identifier(
        "id_supply",
        id_supply
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Memeriksa keberadaan supply
    try:

        existing = supply.get_by_id(id_supply)

    except Exception as e:

        print("ERROR CHECK SUPPLY:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data supply"
        }), 500

    if existing is None:
        return jsonify({
            "message": "Data supply tidak ditemukan"
        }), 404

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
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalize_data(data)

    try:

        if partial:

            # PATCH hanya memperbarui field yang dikirim
            update_data = data

            # Menggabungkan data lama dan data baru
            merged = {
                field: existing[field]
                for field in EDITABLE_FIELDS
            }

            merged.update(update_data)

            supply.patch(
                id_supply,
                update_data
            )

        else:

            # PUT mengganti seluruh field yang dapat diedit
            update_data = {
                field: data[field]
                for field in EDITABLE_FIELDS
            }

            merged = update_data

            supply.update(
                id_supply,
                update_data
            )

        # Mengambil data terbaru dari database
        data_baru = supply.get_by_id(id_supply)

        return jsonify({
            "message": "Data supply berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "id_supply": id_supply,
                **merged
            }
        }), 200

    except Exception as e:

        print("ERROR UPDATE SUPPLY:", repr(e))

        return jsonify({
            "message": "Gagal memperbarui data supply"
        }), 400


# ==========================================
# PUT SUPPLY
# ==========================================

def put(id_supply):

    return update(
        id_supply,
        partial=False
    )


# ==========================================
# PATCH SUPPLY
# ==========================================

def patch(id_supply):

    return update(
        id_supply,
        partial=True
    )


# ==========================================
# DELETE SUPPLY
# ==========================================

def delete(id_supply):

    # Validasi ID pada URL
    error = validate_identifier(
        "id_supply",
        id_supply
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        # Memeriksa keberadaan supply
        if supply.get_by_id(id_supply) is None:
            return jsonify({
                "message": "Data supply tidak ditemukan"
            }), 404

        # Menghapus data supply
        supply.delete(id_supply)

        return jsonify({
            "message": "Data supply berhasil dihapus"
        }), 200

    except Exception as e:

        print("ERROR DELETE SUPPLY:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Data supply tidak dapat dihapus karena "
                    "masih memiliki detail supply."
                )
            }), 409

        return jsonify({
            "message": (
                "Data supply tidak dapat dihapus karena "
                "mungkin masih memiliki detail supply."
            )
        }), 409


# ==========================================
# DELETE SEMUA SUPPLY
# ==========================================

def delete_all():

    try:

        total = supply.delete_all()

        return jsonify({
            "message": (
                f"Semua data supply berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }), 200

    except Exception as e:

        print("ERROR DELETE ALL SUPPLY:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Data supply tidak dapat dihapus semua karena "
                    "masih memiliki detail supply."
                )
            }), 409

        return jsonify({
            "message": "Gagal menghapus semua data supply"
        }), 500
