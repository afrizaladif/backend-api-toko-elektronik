
import re

from flask import request, jsonify
from models import unit_produk
from utils.sanitizer import sanitize_dict


# ==========================================
# FIELD UNIT PRODUK YANG DAPAT DIUBAH
# ==========================================

EDITABLE_FIELDS = {
    "id_detail_supply",
    "id_produk",
    "status"
}

ALL_FIELDS = EDITABLE_FIELDS | {"kode_serial"}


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
            f"{field} hanya boleh berisi huruf, "
            "angka, tanda hubung, dan underscore"
        )

    return None


# ==========================================
# VALIDASI STATUS UNIT PRODUK
# ==========================================

def validate_status(value):
    """
    Memvalidasi status unit produk.
    Sesuaikan pilihan status dengan aturan bisnis
    dan nilai ENUM pada database.
    """

    if not isinstance(value, str):
        return "status harus berupa teks"

    value = value.strip()

    if not value:
        return "status tidak boleh kosong"

    if len(value) > 20:
        return "status maksimal 20 karakter"

    if "<" in value or ">" in value:
        return "status tidak boleh mengandung markup HTML"

    if re.search(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", value):
        return "status mengandung karakter yang tidak valid"

    # Sesuaikan dengan nilai status yang digunakan database.
    allowed_status = {
        "Tersedia",
        "Terjual",
        "Rusak",
        "Retur"
    }

    if value not in allowed_status:
        return (
            "status harus berupa salah satu dari: "
            + ", ".join(sorted(allowed_status))
        )

    return None


# ==========================================
# NORMALISASI DATA UNIT PRODUK
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field teks.
    """

    normalized = data.copy()

    text_fields = {
        "kode_serial",
        "id_detail_supply",
        "id_produk",
        "status"
    }

    for field in text_fields:
        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# VALIDASI DATA UNIT PRODUK
# ==========================================

def validate(data, partial=False, allow_id=False):
    """
    partial=True:
        Digunakan untuk PATCH.
        Hanya field yang dikirim yang divalidasi.

    allow_id=True:
        Digunakan untuk POST.
        kode_serial boleh dikirim.
    """

    # Memastikan body berupa JSON object
    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    if not data:
        return "Body tidak boleh kosong"

    # Field yang diperbolehkan
    allowed_fields = set(EDITABLE_FIELDS)

    if allow_id:
        allowed_fields.add("kode_serial")

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - allowed_fields

    if unknown:
        return "Field tidak dikenal: " + ", ".join(sorted(unknown))

    # Primary key tidak boleh diubah melalui PUT/PATCH
    if not allow_id and "kode_serial" in data:
        return "kode_serial tidak boleh diubah"

    # POST dan PUT wajib mengirim seluruh field
    if not partial:

        required_fields = set(EDITABLE_FIELDS)

        if allow_id:
            required_fields.add("kode_serial")

        missing = required_fields - set(data.keys())

        if missing:
            return "Field wajib dikirim: " + ", ".join(sorted(missing))

    # PATCH wajib mengirim minimal satu field
    elif not data:
        return "Kirim minimal satu field yang ingin diubah"

    # ======================================
    # VALIDASI KODE SERIAL
    # ======================================

    if "kode_serial" in data:

        error = validate_identifier(
            "kode_serial",
            data["kode_serial"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI ID DETAIL SUPPLY
    # ======================================

    if "id_detail_supply" in data:

        error = validate_identifier(
            "id_detail_supply",
            data["id_detail_supply"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI ID PRODUK
    # ======================================

    if "id_produk" in data:

        error = validate_identifier(
            "id_produk",
            data["id_produk"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI STATUS
    # ======================================

    if "status" in data:

        error = validate_status(data["status"])

        if error:
            return error

    return None


# ==========================================
# GET SEMUA UNIT PRODUK
# ==========================================

def get_all():

    try:

        return jsonify({
            "message": "Data unit produk berhasil diambil",
            "data": unit_produk.get_all()
        }), 200

    except Exception as e:

        print("ERROR GET ALL UNIT PRODUK:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data unit produk"
        }), 500


# ==========================================
# GET UNIT PRODUK BERDASARKAN KODE SERIAL
# ==========================================

def get_by_id(kode_serial):

    # Validasi kode serial pada URL
    error = validate_identifier(
        "kode_serial",
        kode_serial
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        data = unit_produk.get_by_id(kode_serial)

        if data is None:
            return jsonify({
                "message": "Unit produk tidak ditemukan"
            }), 404

        return jsonify({
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET UNIT PRODUK:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data unit produk"
        }), 500


# ==========================================
# POST TAMBAH UNIT PRODUK
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh data termasuk kode serial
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

    kode_serial = data["kode_serial"]

    try:

        # Memeriksa apakah kode serial sudah digunakan
        if unit_produk.get_by_id(kode_serial) is not None:
            return jsonify({
                "message": "Kode serial sudah digunakan"
            }), 409

        # Menyimpan unit produk
        unit_produk.create(data)

        data_baru = unit_produk.get_by_id(kode_serial)

        return jsonify({
            "message": "Unit produk berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }), 201

    except Exception as e:

        print("ERROR CREATE UNIT PRODUK:", repr(e))

        return jsonify({
            "message": (
                "Gagal menambahkan unit produk. "
                "Periksa id_detail_supply dan id_produk."
            )
        }), 400


# ==========================================
# PUT DAN PATCH UNIT PRODUK
# ==========================================

def update(kode_serial, partial=False):

    # Validasi kode serial pada URL
    error = validate_identifier(
        "kode_serial",
        kode_serial
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Memeriksa keberadaan unit produk
    try:

        existing = unit_produk.get_by_id(kode_serial)

    except Exception as e:

        print("ERROR CHECK UNIT PRODUK:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data unit produk"
        }), 500

    if existing is None:
        return jsonify({
            "message": "Unit produk tidak ditemukan"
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

            unit_produk.patch(
                kode_serial,
                update_data
            )

        else:

            # PUT mengganti seluruh field yang dapat diedit
            update_data = {
                field: data[field]
                for field in EDITABLE_FIELDS
            }

            merged = update_data

            unit_produk.update(
                kode_serial,
                update_data
            )

        # Mengambil data terbaru
        data_baru = unit_produk.get_by_id(kode_serial)

        return jsonify({
            "message": "Unit produk berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "kode_serial": kode_serial,
                **merged
            }
        }), 200

    except Exception as e:

        print("ERROR UPDATE UNIT PRODUK:", repr(e))

        return jsonify({
            "message": "Gagal memperbarui data unit produk"
        }), 400


# ==========================================
# PUT UNIT PRODUK
# ==========================================

def put(kode_serial):

    return update(
        kode_serial,
        partial=False
    )


# ==========================================
# PATCH UNIT PRODUK
# ==========================================

def patch(kode_serial):

    return update(
        kode_serial,
        partial=True
    )


# ==========================================
# DELETE UNIT PRODUK
# ==========================================

def delete(kode_serial):

    # Validasi kode serial pada URL
    error = validate_identifier(
        "kode_serial",
        kode_serial
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        # Memeriksa keberadaan unit produk
        if unit_produk.get_by_id(kode_serial) is None:
            return jsonify({
                "message": "Unit produk tidak ditemukan"
            }), 404

        # Menghapus unit produk
        unit_produk.delete(kode_serial)

        return jsonify({
            "message": "Unit produk berhasil dihapus"
        }), 200

    except Exception as e:

        print("ERROR DELETE UNIT PRODUK:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Unit produk tidak dapat dihapus karena "
                    "masih digunakan dalam detail pembelian."
                )
            }), 409

        return jsonify({
            "message": (
                "Unit produk tidak dapat dihapus karena "
                "mungkin masih digunakan dalam detail pembelian."
            )
        }), 409


# ==========================================
# DELETE SEMUA UNIT PRODUK
# ==========================================

def delete_all():

    try:

        total = unit_produk.delete_all()

        return jsonify({
            "message": (
                f"Semua data unit produk berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }), 200

    except Exception as e:

        print("ERROR DELETE ALL UNIT PRODUK:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Data unit produk tidak dapat dihapus semua karena "
                    "masih digunakan dalam detail pembelian."
                )
            }), 409

        return jsonify({
            "message": "Gagal menghapus semua data unit produk"
        }), 500
