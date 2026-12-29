
import re

from flask import request
from models import kategori


# ==========================================
# FIELD KATEGORI YANG DIIZINKAN
# ==========================================

EDITABLE_FIELDS = {
    "nama_kategori"
}


# ==========================================
# VALIDASI ID KATEGORI
# ==========================================

def validate_id_kategori(value):
    """
    ID kategori hanya boleh berisi huruf,
    angka, tanda hubung, dan underscore.
    """

    if not isinstance(value, str):
        return "id_kategori harus berupa teks"

    value = value.strip()

    if not value:
        return "id_kategori tidak boleh kosong"

    if len(value) > 20:
        return "id_kategori maksimal 20 karakter"

    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        return (
            "id_kategori hanya boleh berisi huruf, "
            "angka, tanda hubung, dan underscore"
        )

    return None


# ==========================================
# VALIDASI NAMA KATEGORI
# ==========================================

def validate_nama_kategori(value):
    """
    Memvalidasi nama kategori agar tidak menerima
    markup HTML atau karakter kontrol.
    """

    if not isinstance(value, str):
        return "nama_kategori harus berupa teks"

    value = value.strip()

    if not value:
        return "nama_kategori tidak boleh kosong"

    if len(value) > 50:
        return "nama_kategori maksimal 50 karakter"

    # Menolak karakter pembentuk markup HTML
    if "<" in value or ">" in value:
        return "nama_kategori tidak boleh mengandung markup HTML"

    # Menolak karakter kontrol yang tidak diperlukan
    if re.search(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", value):
        return "nama_kategori mengandung karakter yang tidak valid"

    return None


# ==========================================
# NORMALISASI DATA KATEGORI
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field teks.
    """

    normalized = data.copy()

    for field in ("id_kategori", "nama_kategori"):
        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# GET SEMUA KATEGORI
# ==========================================

def get_all():
    try:
        return {
            "message": "Data kategori berhasil diambil",
            "data": kategori.get_all()
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data kategori"
        }, 500


# ==========================================
# GET KATEGORI BERDASARKAN ID
# ==========================================

def get_by_id(id_kategori):
    try:
        data = kategori.get_by_id(id_kategori)

        if data is None:
            return {
                "message": "Kategori tidak ditemukan"
            }, 404

        return {
            "data": data
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data kategori"
        }, 500


# ==========================================
# POST TAMBAH KATEGORI
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "message": "Body harus berupa JSON object"
        }, 400

    # Memeriksa field yang tidak dikenal
    allowed_fields = {
        "id_kategori",
        "nama_kategori"
    }

    unknown_fields = set(data.keys()) - allowed_fields

    if unknown_fields:
        return {
            "message": (
                "Field tidak dikenal: "
                + ", ".join(sorted(unknown_fields))
            )
        }, 400

    # Memeriksa field wajib
    if "id_kategori" not in data or "nama_kategori" not in data:
        return {
            "message": "id_kategori dan nama_kategori wajib diisi"
        }, 400

    # Validasi ID kategori
    error = validate_id_kategori(data["id_kategori"])

    if error:
        return {
            "message": error
        }, 400

    # Validasi nama kategori
    error = validate_nama_kategori(data["nama_kategori"])

    if error:
        return {
            "message": error
        }, 400

    # Normalisasi data
    data = normalize_data(data)

    id_kategori = data["id_kategori"]

    try:

        # Memeriksa apakah ID sudah digunakan
        if kategori.get_by_id(id_kategori) is not None:
            return {
                "message": "ID kategori sudah digunakan"
            }, 409

        # Menyimpan kategori
        kategori.create(data)

        data_baru = kategori.get_by_id(id_kategori)

        return {
            "message": "Kategori berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }, 201

    except Exception:
        return {
            "message": "Gagal menambahkan kategori"
        }, 500


# ==========================================
# PUT DAN PATCH KATEGORI
# ==========================================

def update(id_kategori, partial=False):

    # Memeriksa keberadaan kategori
    try:
        existing = kategori.get_by_id(id_kategori)

    except Exception:
        return {
            "message": "Gagal mengambil data kategori"
        }, 500

    if existing is None:
        return {
            "message": "Kategori tidak ditemukan"
        }, 404

    # Mengambil body JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "message": "Body harus berupa JSON object"
        }, 400

    # ID kategori tidak boleh diubah
    if "id_kategori" in data:
        return {
            "message": "ID kategori tidak boleh diubah"
        }, 400

    # Memeriksa field yang tidak dikenal
    unknown_fields = set(data.keys()) - EDITABLE_FIELDS

    if unknown_fields:
        return {
            "message": (
                "Field tidak dikenal: "
                + ", ".join(sorted(unknown_fields))
            )
        }, 400

    # PUT wajib mengirim nama kategori
    if not partial and "nama_kategori" not in data:
        return {
            "message": "nama_kategori wajib dikirim untuk PUT"
        }, 400

    # PATCH wajib mengirim minimal satu field
    if partial and not data:
        return {
            "message": "Kirim minimal satu field yang ingin diubah"
        }, 400

    # Validasi nama kategori jika dikirim
    if "nama_kategori" in data:

        error = validate_nama_kategori(data["nama_kategori"])

        if error:
            return {
                "message": error
            }, 400

    # Normalisasi data
    data = normalize_data(data)

    # Menentukan nama kategori baru
    if partial:
        nama_baru = data.get(
            "nama_kategori",
            existing["nama_kategori"]
        )
    else:
        nama_baru = data["nama_kategori"]

    try:

        # PUT dan PATCH memperbarui nama kategori
        kategori.update(
            id_kategori,
            {
                "nama_kategori": nama_baru
            }
        )

        data_baru = kategori.get_by_id(id_kategori)

        return {
            "message": "Kategori berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "id_kategori": id_kategori,
                "nama_kategori": nama_baru
            }
        }, 200

    except Exception:
        return {
            "message": "Gagal memperbarui kategori"
        }, 500


# ==========================================
# DELETE KATEGORI
# ==========================================

def delete(id_kategori):

    try:
        # Memeriksa keberadaan kategori
        if kategori.get_by_id(id_kategori) is None:
            return {
                "message": "Kategori tidak ditemukan"
            }, 404

        # Menghapus kategori
        kategori.delete(id_kategori)

        return {
            "message": "Kategori berhasil dihapus"
        }, 200

    except Exception:
        return {
            "message": (
                "Kategori tidak dapat dihapus karena "
                "masih digunakan oleh produk."
            )
        }, 409


# ==========================================
# DELETE SEMUA KATEGORI
# ==========================================

def delete_all():

    try:
        total = kategori.delete_all()

        return {
            "message": (
                f"Semua data kategori berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }, 200

    except Exception as e:

        if getattr(e, "errno", None) == 1451:
            return {
                "message": (
                    "Data kategori tidak dapat dihapus semua karena "
                    "masih digunakan oleh produk."
                )
            }, 409

        return {
            "message": "Gagal menghapus semua data kategori"
        }, 500
