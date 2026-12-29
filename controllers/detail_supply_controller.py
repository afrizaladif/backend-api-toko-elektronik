
import re

from flask import request, jsonify
from models import detail_supply
from utils.sanitizer import sanitize_dict


# =====================================
# FIELD YANG BOLEH DIUBAH
# =====================================

EDITABLE_FIELDS = {
    "id_supply",
    "id_produk",
    "jumlah_supply"
}

ALL_FIELDS = EDITABLE_FIELDS | {"id_detail_supply"}


# =====================================
# VALIDASI IDENTIFIER
# =====================================

def validate_identifier(field, value, max_length=20):
    """
    Memvalidasi identifier agar hanya berisi
    huruf, angka, tanda hubung, dan underscore.
    """

    if not isinstance(value, str):
        return f"{field} harus berupa teks."

    value = value.strip()

    if not value:
        return f"{field} tidak boleh kosong."

    if len(value) > max_length:
        return f"{field} maksimal {max_length} karakter."

    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        return (
            f"{field} hanya boleh berisi huruf, angka, "
            "tanda hubung, dan underscore."
        )

    return None


# =====================================
# VALIDASI JUMLAH SUPPLY
# =====================================

def validate_jumlah_supply(value):
    """
    Jumlah supply harus berupa bilangan bulat
    dan lebih besar dari nol.
    """

    if isinstance(value, bool) or not isinstance(value, int):
        return "jumlah_supply harus berupa bilangan bulat."

    if value <= 0:
        return "jumlah_supply harus lebih besar dari 0."

    return None


# =====================================
# NORMALISASI DATA
# =====================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field identifier.
    """

    normalized = data.copy()

    for field in (
        "id_detail_supply",
        "id_supply",
        "id_produk"
    ):
        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# =====================================
# VALIDASI DATA DETAIL SUPPLY
# =====================================

def validasi(data, wajib_lengkap=True, allow_id=False):
    """
    allow_id=True digunakan untuk POST karena
    primary key dikirim melalui body.

    allow_id=False digunakan untuk PUT/PATCH
    karena primary key tidak boleh diubah.
    """

    if not isinstance(data, dict):
        return "Data harus berupa JSON object."

    if not data:
        return "Data tidak boleh kosong."

    # Field yang diperbolehkan
    kolom_diizinkan = set(EDITABLE_FIELDS)

    if allow_id:
        kolom_diizinkan.add("id_detail_supply")

    # Menolak field yang tidak dikenal
    unknown = set(data.keys()) - kolom_diizinkan

    if unknown:
        return (
            "Field tidak dikenali: "
            + ", ".join(sorted(unknown))
        )

    # Primary key tidak boleh diubah pada PUT/PATCH
    if not allow_id and "id_detail_supply" in data:
        return "id_detail_supply tidak dapat diubah."

    # Memastikan seluruh field wajib dikirim
    if wajib_lengkap:

        kolom_wajib = set(EDITABLE_FIELDS)

        if allow_id:
            kolom_wajib.add("id_detail_supply")

        missing = kolom_wajib - set(data.keys())

        if missing:
            return (
                "Field wajib diisi: "
                + ", ".join(sorted(missing))
            )

    # Validasi ID
    for field in (
        "id_detail_supply",
        "id_supply",
        "id_produk"
    ):

        if field in data:

            error = validate_identifier(
                field,
                data[field]
            )

            if error:
                return error

    # Validasi jumlah supply
    if "jumlah_supply" in data:

        error = validate_jumlah_supply(
            data["jumlah_supply"]
        )

        if error:
            return error

    return None


# =====================================
# GET ALL DETAIL SUPPLY
# =====================================

def get_all():

    try:

        data = detail_supply.get_all()

        return jsonify({
            "pesan": "Data detail supply berhasil diambil.",
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET ALL DETAIL SUPPLY:", repr(e))

        return jsonify({
            "pesan": "Gagal mengambil data detail supply."
        }), 500


# =====================================
# GET DETAIL SUPPLY BERDASARKAN ID
# =====================================

def get_by_id(id_detail_supply):

    error = validate_identifier(
        "id_detail_supply",
        id_detail_supply
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    try:

        data = detail_supply.get_by_id(id_detail_supply)

        if data is None:
            return jsonify({
                "pesan": "Data detail supply tidak ditemukan."
            }), 404

        return jsonify({
            "data": data
        }), 200

    except Exception as e:

        print("ERROR GET DETAIL SUPPLY:", repr(e))

        return jsonify({
            "pesan": "Gagal mengambil data detail supply."
        }), 500


# =====================================
# POST TAMBAH DETAIL SUPPLY
# =====================================

def create():

    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh field termasuk primary key
    error = validasi(
        data,
        wajib_lengkap=True,
        allow_id=True
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    # Normalisasi data
    data = normalize_data(data)

    id_detail_supply = data["id_detail_supply"]

    try:

        # Memeriksa duplikasi primary key
        if detail_supply.get_by_id(id_detail_supply) is not None:
            return jsonify({
                "pesan": "ID detail supply sudah digunakan."
            }), 409

        # Menyimpan data
        detail_supply.create(data)

        data_baru = detail_supply.get_by_id(id_detail_supply)

        return jsonify({
            "pesan": "Data detail supply berhasil ditambahkan.",
            "data": data_baru if data_baru is not None else data
        }), 201

    except Exception as e:

        print("ERROR CREATE DETAIL SUPPLY:", repr(e))

        return jsonify({
            "pesan": (
                "Gagal menambahkan data. "
                "Pastikan ID supply dan ID produk tersedia."
            )
        }), 400


# =====================================
# PUT UPDATE DETAIL SUPPLY
# =====================================

def update(id_detail_supply):

    error = validate_identifier(
        "id_detail_supply",
        id_detail_supply
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # PUT harus mengirim seluruh field yang dapat diubah
    # Primary key tidak perlu dikirim dalam body.
    error = validasi(
        data,
        wajib_lengkap=True,
        allow_id=False
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    data = normalize_data(data)

    try:

        existing = detail_supply.get_by_id(id_detail_supply)

        if existing is None:
            return jsonify({
                "pesan": "Data detail supply tidak ditemukan."
            }), 404

        detail_supply.update(
            id_detail_supply,
            data
        )

        data_baru = detail_supply.get_by_id(id_detail_supply)

        return jsonify({
            "pesan": "Data detail supply berhasil diperbarui.",
            "data": data_baru if data_baru is not None else data
        }), 200

    except Exception as e:

        print("ERROR UPDATE DETAIL SUPPLY:", repr(e))

        return jsonify({
            "pesan": (
                "Gagal memperbarui data. "
                "Periksa kembali ID supply dan ID produk."
            )
        }), 400


# =====================================
# PATCH UPDATE SEBAGIAN DETAIL SUPPLY
# =====================================

def patch(id_detail_supply):

    error = validate_identifier(
        "id_detail_supply",
        id_detail_supply
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # PATCH hanya memvalidasi field yang dikirim
    error = validasi(
        data,
        wajib_lengkap=False,
        allow_id=False
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    data = normalize_data(data)

    try:

        existing = detail_supply.get_by_id(id_detail_supply)

        if existing is None:
            return jsonify({
                "pesan": "Data detail supply tidak ditemukan."
            }), 404

        # Memperbarui hanya field yang dikirim
        detail_supply.patch(
            id_detail_supply,
            data
        )

        data_baru = detail_supply.get_by_id(id_detail_supply)

        return jsonify({
            "pesan": "Data detail supply berhasil diperbarui sebagian.",
            "data": data_baru if data_baru is not None else {
                **existing,
                **data
            }
        }), 200

    except Exception as e:

        print("ERROR PATCH DETAIL SUPPLY:", repr(e))

        return jsonify({
            "pesan": (
                "Gagal memperbarui data. "
                "Periksa kembali ID supply dan ID produk."
            )
        }), 400


# =====================================
# DELETE DETAIL SUPPLY
# =====================================

def delete(id_detail_supply):

    error = validate_identifier(
        "id_detail_supply",
        id_detail_supply
    )

    if error:
        return jsonify({
            "pesan": error
        }), 400

    try:

        existing = detail_supply.get_by_id(id_detail_supply)

        if existing is None:
            return jsonify({
                "pesan": "Data detail supply tidak ditemukan."
            }), 404

        detail_supply.delete(id_detail_supply)

        return jsonify({
            "pesan": "Data detail supply berhasil dihapus."
        }), 200

    except Exception as e:

        print("ERROR DELETE DETAIL SUPPLY:", repr(e))

        # MySQL foreign key constraint
        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "pesan": (
                    "Data detail supply tidak dapat dihapus karena "
                    "masih digunakan oleh unit produk."
                )
            }), 409

        return jsonify({
            "pesan": (
                "Gagal menghapus data detail supply. "
                "Periksa relasi dengan tabel lain."
            )
        }), 400


# =====================================
# DELETE SEMUA DETAIL SUPPLY
# =====================================

def delete_all():

    try:

        total = detail_supply.delete_all()

        return jsonify({
            "pesan": (
                f"Semua data detail supply berhasil dihapus "
                f"({total} data)."
            ),
            "terhapus": total
        }), 200

    except Exception as e:

        print("ERROR DELETE ALL DETAIL SUPPLY:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "pesan": (
                    "Data detail supply tidak dapat dihapus semua "
                    "karena masih digunakan oleh unit produk."
                )
            }), 409

        return jsonify({
            "pesan": "Gagal menghapus semua data detail supply."
        }), 500
