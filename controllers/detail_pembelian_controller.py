
import re

from decimal import Decimal, InvalidOperation
from flask import request, jsonify
from models import detail_pembelian
from utils.sanitizer import sanitize_dict


# =====================================
# FIELD YANG BOLEH DIUBAH
# =====================================

EDITABLE_FIELDS = {
    "id_pembelian",
    "kode_serial",
    "harga_beli",
    "jumlah_pembelian",
    "diskon_pembelian"
}

ALL_FIELDS = EDITABLE_FIELDS | {"id_detail_pembelian"}


# =====================================
# VALIDASI IDENTIFIER
# =====================================

def validate_identifier(field, value, max_length=20):
    """
    Identifier hanya boleh berisi huruf,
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


# =====================================
# VALIDASI ID DETAIL PEMBELIAN
# =====================================

def validate_id_detail_pembelian(value):

    return validate_identifier(
        "id_detail_pembelian",
        value
    )


# =====================================
# VALIDASI HARGA BELI
# =====================================

def validate_harga_beli(value):

    if isinstance(value, bool):
        return "harga_beli harus berupa angka"

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return "harga_beli harus berupa angka"

    if not number.is_finite():
        return "harga_beli harus berupa angka valid"

    if number < 0:
        return "harga_beli tidak boleh negatif"

    if number.as_tuple().exponent < -2:
        return "harga_beli maksimal 2 angka di belakang koma"

    # Batas DECIMAL(12,2)
    if number >= Decimal("10000000000"):
        return "harga_beli melebihi batas DECIMAL(12,2)"

    return None


# =====================================
# VALIDASI JUMLAH PEMBELIAN
# =====================================

def validate_jumlah_pembelian(value):

    if isinstance(value, bool) or not isinstance(value, int):
        return "jumlah_pembelian harus berupa bilangan bulat"

    if value <= 0:
        return "jumlah_pembelian harus lebih dari 0"

    return None


# =====================================
# VALIDASI DISKON PEMBELIAN
# =====================================

def validate_diskon_pembelian(value):

    if isinstance(value, bool):
        return "diskon_pembelian harus berupa angka"

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return "diskon_pembelian harus berupa angka"

    if not number.is_finite():
        return "diskon_pembelian harus berupa angka valid"

    if not (Decimal("0") <= number <= Decimal("100")):
        return "diskon_pembelian harus antara 0 sampai 100"

    if number.as_tuple().exponent < -2:
        return "diskon_pembelian maksimal 2 angka di belakang koma"

    return None


# =====================================
# NORMALISASI DATA
# =====================================

def normalize_data(data):

    normalized = data.copy()

    for field in (
        "id_detail_pembelian",
        "id_pembelian",
        "kode_serial"
    ):

        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# =====================================
# VALIDASI DATA DETAIL PEMBELIAN
# =====================================

def validate(data, partial=False, allow_id=False):
    """
    allow_id=True digunakan untuk POST.
    allow_id=False digunakan untuk PUT/PATCH.

    partial=False digunakan untuk POST/PUT.
    partial=True digunakan untuk PATCH.
    """

    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    if not data:
        return "Body tidak boleh kosong"

    # Field yang diperbolehkan
    allowed_fields = set(EDITABLE_FIELDS)

    if allow_id:
        allowed_fields.add("id_detail_pembelian")

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - allowed_fields

    if unknown:
        return "Field tidak dikenal: " + ", ".join(sorted(unknown))

    # Primary key tidak boleh diubah melalui PUT/PATCH
    if not allow_id and "id_detail_pembelian" in data:
        return "id_detail_pembelian tidak boleh diubah"

    # Memeriksa field wajib
    if not partial:

        required_fields = set(EDITABLE_FIELDS)

        if allow_id:
            required_fields.add("id_detail_pembelian")

        missing = required_fields - set(data.keys())

        if missing:
            return "Field wajib dikirim: " + ", ".join(sorted(missing))

    elif not data:
        return "Kirim minimal satu field yang ingin diubah"

    # =====================================
    # VALIDASI ID
    # =====================================

    if "id_detail_pembelian" in data:

        error = validate_id_detail_pembelian(
            data["id_detail_pembelian"]
        )

        if error:
            return error

    for field in ("id_pembelian", "kode_serial"):

        if field in data:

            error = validate_identifier(
                field,
                data[field]
            )

            if error:
                return error

    # =====================================
    # VALIDASI HARGA BELI
    # =====================================

    if "harga_beli" in data:

        error = validate_harga_beli(
            data["harga_beli"]
        )

        if error:
            return error

    # =====================================
    # VALIDASI JUMLAH PEMBELIAN
    # =====================================

    if "jumlah_pembelian" in data:

        error = validate_jumlah_pembelian(
            data["jumlah_pembelian"]
        )

        if error:
            return error

    # =====================================
    # VALIDASI DISKON PEMBELIAN
    # =====================================

    if "diskon_pembelian" in data:

        error = validate_diskon_pembelian(
            data["diskon_pembelian"]
        )

        if error:
            return error

    return None


# =====================================
# GET ALL DETAIL PEMBELIAN
# =====================================

def get_all():

    try:

        data = detail_pembelian.get_all()

        return jsonify({
            "message": "Data detail pembelian berhasil diambil",
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET ALL DETAIL PEMBELIAN:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data detail pembelian"
        }), 500


# =====================================
# GET DETAIL PEMBELIAN BERDASARKAN ID
# =====================================

def get_by_id(id_detail_pembelian):

    error = validate_id_detail_pembelian(
        id_detail_pembelian
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        data = detail_pembelian.get_by_id(id_detail_pembelian)

        if data is None:
            return jsonify({
                "message": "Detail pembelian tidak ditemukan"
            }), 404

        return jsonify({
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET DETAIL PEMBELIAN:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data detail pembelian"
        }), 500


# =====================================
# POST TAMBAH DETAIL PEMBELIAN
# =====================================

def create():

    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh field termasuk primary key
    error = validate(
        data,
        partial=False,
        allow_id=True
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalize_data(data)

    id_detail = data["id_detail_pembelian"]

    try:

        # Memeriksa duplikasi ID
        if detail_pembelian.get_by_id(id_detail) is not None:
            return jsonify({
                "message": "ID detail pembelian sudah digunakan"
            }), 409

        # Menyimpan data
        detail_pembelian.create(data)

        data_baru = detail_pembelian.get_by_id(id_detail)

        return jsonify({
            "message": "Detail pembelian berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }), 201

    except Exception as e:

        print("ERROR CREATE DETAIL PEMBELIAN:", repr(e))

        return jsonify({
            "message": (
                "Gagal menambahkan detail pembelian. "
                "Periksa id_pembelian dan kode_serial."
            )
        }), 400


# =====================================
# PUT DAN PATCH DETAIL PEMBELIAN
# =====================================

def update(id_detail_pembelian, partial=False):

    # Validasi ID pada URL
    error = validate_id_detail_pembelian(
        id_detail_pembelian
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi PUT/PATCH
    error = validate(
        data,
        partial=partial,
        allow_id=False
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalize_data(data)

    # Memeriksa keberadaan data
    try:

        existing = detail_pembelian.get_by_id(
            id_detail_pembelian
        )

    except Exception as e:

        print("ERROR CHECK DETAIL PEMBELIAN:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data detail pembelian"
        }), 500

    if existing is None:
        return jsonify({
            "message": "Detail pembelian tidak ditemukan"
        }), 404

    try:

        if partial:

            # PATCH hanya memperbarui field yang dikirim
            detail_pembelian.patch(
                id_detail_pembelian,
                data
            )

        else:

            # PUT mengganti seluruh field yang dapat diubah
            detail_pembelian.update(
                id_detail_pembelian,
                data
            )

        # Mengambil data terbaru
        data_baru = detail_pembelian.get_by_id(
            id_detail_pembelian
        )

        return jsonify({
            "message": "Detail pembelian berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "id_detail_pembelian": id_detail_pembelian,
                **data
            }
        }), 200

    except Exception as e:

        print("ERROR UPDATE DETAIL PEMBELIAN:", repr(e))

        return jsonify({
            "message": (
                "Gagal memperbarui detail pembelian. "
                "Periksa kembali id_pembelian dan kode_serial."
            )
        }), 400


# =====================================
# PATCH DETAIL PEMBELIAN
# =====================================

def patch(id_detail_pembelian):

    return update(
        id_detail_pembelian,
        partial=True
    )


# =====================================
# PUT DETAIL PEMBELIAN
# =====================================

def put(id_detail_pembelian):

    return update(
        id_detail_pembelian,
        partial=False
    )


# =====================================
# DELETE DETAIL PEMBELIAN
# =====================================

def delete(id_detail_pembelian):

    error = validate_id_detail_pembelian(
        id_detail_pembelian
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        # Memeriksa keberadaan data
        if detail_pembelian.get_by_id(id_detail_pembelian) is None:
            return jsonify({
                "message": "Detail pembelian tidak ditemukan"
            }), 404

        detail_pembelian.delete(id_detail_pembelian)

        return jsonify({
            "message": "Detail pembelian berhasil dihapus"
        }), 200

    except Exception as e:

        print("ERROR DELETE DETAIL PEMBELIAN:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Detail pembelian tidak dapat dihapus "
                    "karena masih memiliki data terkait."
                )
            }), 409

        return jsonify({
            "message": "Detail pembelian tidak dapat dihapus"
        }), 409


# =====================================
# DELETE SEMUA DETAIL PEMBELIAN
# =====================================

def delete_all():

    try:

        total = detail_pembelian.delete_all()

        return jsonify({
            "message": (
                "Semua data detail pembelian berhasil dihapus "
                f"({total} data)."
            ),
            "terhapus": total
        }), 200

    except Exception as e:

        print("ERROR DELETE ALL DETAIL PEMBELIAN:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Data detail pembelian tidak dapat dihapus semua "
                    "karena masih digunakan oleh tabel lain."
                )
            }), 409

        return jsonify({
            "message": "Gagal menghapus semua data detail pembelian"
        }), 500
