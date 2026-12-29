
import re
from decimal import Decimal, InvalidOperation

from flask import request
from models import produk


# ==========================================
# FIELD PRODUK YANG DIIZINKAN
# ==========================================

FIELDS = {
    "id_merk",
    "id_kategori",
    "nama_produk",
    "harga_produk",
    "stok",
    "diskon_produk"
}


# ==========================================
# VALIDASI TEKS UNTUK MITIGASI XSS
# ==========================================

def validate_text(field, value, max_length):

    if not isinstance(value, str):
        return f"{field} harus berupa teks"

    value = value.strip()

    if not value:
        return f"{field} tidak boleh kosong"

    if len(value) > max_length:
        return f"{field} maksimal {max_length} karakter"

    # Menolak karakter pembentuk markup HTML
    if "<" in value or ">" in value:
        return f"{field} tidak boleh mengandung markup HTML"

    # Menolak karakter kontrol yang tidak diperlukan
    if re.search(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", value):
        return f"{field} mengandung karakter yang tidak valid"

    return None


# ==========================================
# VALIDASI DATA PRODUK
# ==========================================

def validate(data, partial=False, allow_id=False):
    """
    Memvalidasi data produk.

    partial=True:
        Digunakan untuk PATCH.
        Hanya field yang dikirim yang divalidasi.

    allow_id=True:
        Digunakan untuk POST.
        id_produk boleh dikirim.
    """

    # Memastikan body berupa JSON object
    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    # Memastikan ID tidak diubah melalui PUT/PATCH
    if not allow_id and "id_produk" in data:
        return "id_produk tidak boleh diubah"

    # Field yang diperbolehkan
    allowed_fields = set(FIELDS)

    if allow_id:
        allowed_fields.add("id_produk")

    # Memeriksa field yang tidak dikenal
    unknown_fields = set(data.keys()) - allowed_fields

    if unknown_fields:
        return (
            "Field tidak dikenal: "
            + ", ".join(sorted(unknown_fields))
        )

    # POST dan PUT wajib mengirim seluruh field
    if not partial:
        missing_fields = FIELDS - set(data.keys())

        if missing_fields:
            return (
                "Field wajib dikirim: "
                + ", ".join(sorted(missing_fields))
            )

    # PATCH wajib mengirim minimal satu field
    if partial and not data:
        return "Kirim minimal satu field yang ingin diubah"

    # ======================================
    # VALIDASI ID PRODUK
    # ======================================

    if allow_id:
        id_produk = data.get("id_produk")

        error = validate_text(
            "id_produk",
            id_produk,
            20
        )

        if error:
            return error

    # ======================================
    # VALIDASI FIELD TEKS
    # ======================================

    text_fields = {
        "id_merk": 20,
        "id_kategori": 20,
        "nama_produk": 255
    }

    for field, max_length in text_fields.items():

        if field not in data:
            continue

        error = validate_text(
            field,
            data[field],
            max_length
        )

        if error:
            return error

    # ======================================
    # VALIDASI HARGA DAN DISKON
    # ======================================

    numeric_fields = (
        "harga_produk",
        "diskon_produk"
    )

    for field in numeric_fields:

        if field not in data:
            continue

        value = data[field]

        # Boolean tidak boleh dianggap angka
        if isinstance(value, bool):
            return f"{field} harus berupa angka"

        # JSON harus mengirim angka, bukan teks
        if not isinstance(value, (int, float)):
            return f"{field} harus berupa angka"

        try:
            number = Decimal(str(value))

        except (InvalidOperation, ValueError, TypeError):
            return f"{field} harus berupa angka yang valid"

        # Menolak NaN dan Infinity
        if not number.is_finite():
            return f"{field} harus berupa angka yang valid"

        # Harga tidak boleh negatif
        if field == "harga_produk" and number < 0:
            return "harga_produk tidak boleh negatif"

        # Diskon antara 0 sampai 100 persen
        if field == "diskon_produk":

            if number < 0 or number > 100:
                return "diskon_produk harus antara 0 sampai 100"

        # Maksimal dua angka di belakang koma
        if number.as_tuple().exponent < -2:
            return f"{field} maksimal 2 angka di belakang koma"

    # ======================================
    # VALIDASI STOK
    # ======================================

    if "stok" in data:

        value = data["stok"]

        if isinstance(value, bool) or not isinstance(value, int):
            return "stok harus berupa bilangan bulat"

        if value < 0:
            return "stok tidak boleh negatif"

    return None


# ==========================================
# NORMALISASI DATA PRODUK
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    field teks sebelum data diproses.
    """

    normalized = data.copy()

    text_fields = {
        "id_produk",
        "id_merk",
        "id_kategori",
        "nama_produk"
    }

    for field in text_fields:

        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# GET SEMUA PRODUK
# ==========================================

def get_all():

    try:
        data = produk.get_all()

        return {
            "message": "Data produk berhasil diambil",
            "data": data
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data produk"
        }, 500


# ==========================================
# GET PRODUK BERDASARKAN ID
# ==========================================

def get_by_id(id_produk):

    try:
        data = produk.get_by_id(id_produk)

        if data is None:
            return {
                "message": "Produk tidak ditemukan"
            }, 404

        return {
            "message": "Data produk berhasil diambil",
            "data": data
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data produk"
        }, 500


# ==========================================
# POST TAMBAH PRODUK
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Validasi seluruh data
    error = validate(data, allow_id=True)

    if error:
        return {
            "message": error
        }, 400

    # Membersihkan data teks
    data = normalize_data(data)

    id_produk = data["id_produk"]

    # Memisahkan ID produk dari atribut lainnya
    product_data = {
        key: value
        for key, value in data.items()
        if key != "id_produk"
    }

    try:

        # Memeriksa apakah ID produk sudah digunakan
        existing = produk.get_by_id(id_produk)

        if existing is not None:
            return {
                "message": "ID produk sudah digunakan"
            }, 409

        # Menyimpan produk
        produk.create({
            "id_produk": id_produk,
            **product_data
        })

        return {
            "message": "Produk berhasil ditambahkan",
            "data": {
                "id_produk": id_produk,
                **product_data
            }
        }, 201

    except Exception:
        return {
            "message": (
                "Gagal menambahkan produk. "
                "Periksa kembali data dan relasi foreign key."
            )
        }, 500


# ==========================================
# PUT DAN PATCH UPDATE PRODUK
# ==========================================

def update(id_produk, partial=False):

    # Memeriksa keberadaan produk
    try:
        existing = produk.get_by_id(id_produk)

    except Exception:
        return {
            "message": "Gagal mengambil data produk"
        }, 500

    if existing is None:
        return {
            "message": "Produk tidak ditemukan"
        }, 404

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Validasi data
    error = validate(
        data,
        partial=partial
    )

    if error:
        return {
            "message": error
        }, 400

    # Membersihkan data teks
    data = normalize_data(data)

    try:

        if partial:

            # PATCH hanya memperbarui field yang dikirim
            update_data = data

            produk.patch(
                id_produk,
                update_data
            )

            # Menggabungkan data lama dengan data baru
            merged_data = {
                field: existing.get(field)
                for field in FIELDS
            }

            merged_data.update(update_data)

        else:

            # PUT mengganti seluruh atribut produk
            update_data = data

            produk.update(
                id_produk,
                update_data
            )

            merged_data = update_data

        return {
            "message": "Produk berhasil diperbarui",
            "data": {
                "id_produk": id_produk,
                **merged_data
            }
        }, 200

    except Exception:
        return {
            "message": (
                "Gagal memperbarui produk. "
                "Periksa kembali data dan relasi foreign key."
            )
        }, 500


# ==========================================
# DELETE PRODUK
# ==========================================

def delete(id_produk):

    try:

        # Memeriksa keberadaan produk
        existing = produk.get_by_id(id_produk)

        if existing is None:
            return {
                "message": "Produk tidak ditemukan"
            }, 404

        # Menghapus produk
        produk.delete(id_produk)

        return {
            "message": "Produk berhasil dihapus"
        }, 200

    except Exception:
        return {
            "message": (
                "Produk tidak dapat dihapus karena "
                "mungkin masih direferensikan tabel lain."
            )
        }, 409


# ==========================================
# DELETE SEMUA PRODUK (ADMIN)
# ==========================================

def delete_all():

    try:
        total = produk.delete_all()

        return {
            "message": f"Semua data produk berhasil dihapus ({total} data).",
            "terhapus": total
        }, 200

    except Exception as e:

        if getattr(e, "errno", None) == 1451:
            return {
                "message": (
                    "Data produk tidak dapat dihapus semua karena masih "
                    "digunakan oleh detail supply atau unit produk."
                )
            }, 409

        return {
            "message": "Gagal menghapus semua data produk"
        }, 500
