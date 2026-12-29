
import re

from flask import jsonify, request
from models import merk
from utils.sanitizer import sanitize_dict


# ==========================================
# VALIDASI IDENTIFIER
# ==========================================

def validasi_identifier(field, value, max_length=20):
    """
    Memvalidasi ID merk.
    Hanya menerima huruf, angka, dan tanda hubung.
    """

    if not isinstance(value, str):
        return f"{field} harus berupa teks."

    value = value.strip()

    if not value:
        return f"{field} tidak boleh kosong."

    if len(value) > max_length:
        return f"{field} maksimal {max_length} karakter."

    if not re.fullmatch(r"[A-Za-z0-9-]+", value):
        return (
            f"{field} hanya boleh berisi huruf, angka, "
            "dan tanda hubung."
        )

    return None


# ==========================================
# VALIDASI DATA MERK
# ==========================================

def validasi(data, wajib_lengkap=True):
    """
    Memvalidasi data merk.

    wajib_lengkap=True:
        Digunakan untuk POST dan PUT.

    wajib_lengkap=False:
        Digunakan untuk PATCH.
    """

    # Memastikan body berupa JSON object
    if not isinstance(data, dict):
        return "Data harus berupa JSON object."

    if not data:
        return "Data tidak boleh kosong."

    kolom_diizinkan = {"id_merk", "nama_merk"}

    # Memeriksa field yang tidak dikenal
    for kolom in data:
        if kolom not in kolom_diizinkan:
            return f"Field '{kolom}' tidak dikenali."

    # Memeriksa field wajib
    if wajib_lengkap:
        field_wajib = {"id_merk", "nama_merk"}
        field_hilang = field_wajib - set(data.keys())

        if field_hilang:
            return (
                "Field wajib diisi: "
                + ", ".join(sorted(field_hilang))
                + "."
            )

    # ======================================
    # VALIDASI ID MERK
    # ======================================

    if "id_merk" in data:

        error = validasi_identifier(
            "id_merk",
            data["id_merk"]
        )

        if error:
            return error

    # ======================================
    # VALIDASI NAMA MERK
    # ======================================

    if "nama_merk" in data:

        nama_merk = data["nama_merk"]

        if not isinstance(nama_merk, str):
            return "nama_merk harus berupa teks."

        nama_merk = nama_merk.strip()

        if not nama_merk:
            return "nama_merk tidak boleh kosong."

        if len(nama_merk) > 50:
            return "nama_merk maksimal 50 karakter."

        # Nama merk menerima huruf, angka, spasi,
        # titik, koma, &, apostrof, dan tanda hubung.
        pola_nama = r"[A-Za-zÀ-ÿ0-9 .,&'-]+"

        if not re.fullmatch(pola_nama, nama_merk):
            return "nama_merk mengandung karakter yang tidak diizinkan."

    return None


# ==========================================
# NORMALISASI DATA
# ==========================================

def normalisasi_data(data):
    """
    Menghapus spasi di awal dan akhir
    field teks sebelum diproses.
    """

    hasil = data.copy()

    for field in ("id_merk", "nama_merk"):

        if field in hasil and isinstance(hasil[field], str):
            hasil[field] = hasil[field].strip()

    return hasil


# ==========================================
# GET: MENGAMBIL SEMUA DATA MERK
# ==========================================

def get_all():

    try:

        data = merk.get_all()

        return jsonify({
            "data": data,
            "message": "Data merk berhasil diambil"
        }), 200

    except Exception as e:

        print("ERROR GET ALL MERK:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data merk."
        }), 500


# ==========================================
# GET: MENGAMBIL MERK BERDASARKAN ID
# ==========================================

def get_by_id(id_merk):

    error = validasi_identifier(
        "id_merk",
        id_merk
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        data = merk.get_by_id(id_merk)

        if data is None:
            return jsonify({
                "message": "Data merk tidak ditemukan."
            }), 404

        return jsonify({
            "data": data,
            "message": "Data merk berhasil diambil"
        }), 200

    except Exception as e:

        print("ERROR GET MERK:", repr(e))

        return jsonify({
            "message": "Gagal mengambil data merk."
        }), 500


# ==========================================
# POST: MENAMBAHKAN DATA MERK
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi data
    error = validasi(data)

    if error:
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalisasi_data(data)

    try:

        # Memeriksa apakah ID sudah digunakan
        if merk.get_by_id(data["id_merk"]) is not None:
            return jsonify({
                "message": "ID merk sudah digunakan."
            }), 409

        # Menyimpan data merk
        merk.create(data)

        data_baru = merk.get_by_id(data["id_merk"])

        return jsonify({
            "message": "Data merk berhasil ditambahkan.",
            "data": data_baru if data_baru is not None else data
        }), 201

    except Exception as e:

        print("ERROR CREATE MERK:", repr(e))

        return jsonify({
            "message": (
                "Gagal menambahkan data merk. "
                "Periksa kembali data yang dikirim."
            )
        }), 400


# ==========================================
# PUT: MENGGANTI SELURUH DATA MERK
# ==========================================

def update(id_merk):

    # Validasi ID pada URL
    error = validasi_identifier(
        "id_merk",
        id_merk
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi seluruh field
    error = validasi(data)

    if error:
        return jsonify({
            "message": error
        }), 400

    # Normalisasi data
    data = normalisasi_data(data)

    # ID pada URL dan body harus sama
    if data["id_merk"] != id_merk:
        return jsonify({
            "message": "id_merk pada URL dan body harus sama."
        }), 400

    try:

        # Memeriksa keberadaan data merk
        data_lama = merk.get_by_id(id_merk)

        if data_lama is None:
            return jsonify({
                "message": "Data merk tidak ditemukan."
            }), 404

        # Memperbarui data merk
        merk.update(id_merk, data)

        data_baru = merk.get_by_id(id_merk)

        return jsonify({
            "message": "Data merk berhasil diperbarui.",
            "data": data_baru if data_baru is not None else data
        }), 200

    except Exception as e:

        print("ERROR UPDATE MERK:", repr(e))

        return jsonify({
            "message": "Gagal memperbarui data merk."
        }), 400


# ==========================================
# PATCH: MEMPERBARUI SEBAGIAN DATA MERK
# ==========================================

def patch(id_merk):

    # Validasi ID pada URL
    error = validasi_identifier(
        "id_merk",
        id_merk
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Sanitasi input sebelum validasi
    data = sanitize_dict(data)

    # Validasi field yang dikirim
    error = validasi(
        data,
        wajib_lengkap=False
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    # Primary key tidak boleh diubah
    if "id_merk" in data:
        return jsonify({
            "message": "id_merk tidak dapat diubah."
        }), 400

    # Minimal satu field yang dapat diubah harus dikirim
    if "nama_merk" not in data:
        return jsonify({
            "message": "Field nama_merk harus diisi."
        }), 400

    # Normalisasi data
    data = normalisasi_data(data)

    try:

        # Memeriksa keberadaan data merk
        data_lama = merk.get_by_id(id_merk)

        if data_lama is None:
            return jsonify({
                "message": "Data merk tidak ditemukan."
            }), 404

        # Memperbarui sebagian data merk
        merk.patch(id_merk, data)

        data_baru = merk.get_by_id(id_merk)

        return jsonify({
            "message": "Data merk berhasil diperbarui sebagian.",
            "data": data_baru if data_baru is not None else {
                "id_merk": id_merk,
                **data
            }
        }), 200

    except Exception as e:

        print("ERROR PATCH MERK:", repr(e))

        return jsonify({
            "message": "Gagal memperbarui data merk."
        }), 400


# ==========================================
# DELETE: MENGHAPUS DATA MERK
# ==========================================

def delete(id_merk):

    # Validasi ID pada URL
    error = validasi_identifier(
        "id_merk",
        id_merk
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    try:

        # Memeriksa keberadaan data merk
        data_lama = merk.get_by_id(id_merk)

        if data_lama is None:
            return jsonify({
                "message": "Data merk tidak ditemukan."
            }), 404

        # Menghapus data merk
        merk.delete(id_merk)

        return jsonify({
            "message": "Data merk berhasil dihapus."
        }), 200

    except Exception as e:

        print("ERROR DELETE MERK:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Merk tidak dapat dihapus karena masih "
                    "digunakan oleh data produk."
                )
            }), 409

        return jsonify({
            "message": "Gagal menghapus data merk."
        }), 500


# ==========================================
# DELETE: MENGHAPUS SEMUA DATA MERK
# ==========================================

def delete_all():

    try:

        total = merk.delete_all()

        return jsonify({
            "message": (
                f"Semua data merk berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }), 200

    except Exception as e:

        print("ERROR DELETE ALL MERK:", repr(e))

        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "message": (
                    "Data merk tidak dapat dihapus semua karena "
                    "masih digunakan oleh produk."
                )
            }), 409

        return jsonify({
            "message": "Gagal menghapus semua data merk."
        }), 500
