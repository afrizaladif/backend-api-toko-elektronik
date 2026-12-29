
import re

from flask import request
from models import supplier


# ==========================================
# FIELD SUPPLIER YANG DIIZINKAN
# ==========================================

FIELDS = {
    "nama_supplier": 50,
    "alamat_supplier": 50,
    "no_telpon_supplier": 50
}


# ==========================================
# VALIDASI ID SUPPLIER
# ==========================================

def validate_id_supplier(value):
    """
    ID supplier hanya boleh berisi huruf,
    angka, tanda hubung, dan underscore.
    """

    if not isinstance(value, str):
        return "id_supplier harus berupa teks"

    value = value.strip()

    if not value:
        return "id_supplier tidak boleh kosong"

    if len(value) > 20:
        return "id_supplier maksimal 20 karakter"

    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        return (
            "id_supplier hanya boleh berisi huruf, "
            "angka, tanda hubung, dan underscore"
        )

    return None


# ==========================================
# VALIDASI FIELD TEKS
# ==========================================

def validate_text(field, value, max_length):
    """
    Memvalidasi field teks agar tidak menerima
    markup HTML dan karakter kontrol.
    """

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
# VALIDASI NOMOR TELEPON
# ==========================================

def validate_phone(value):
    """
    Nomor telepon menerima angka, spasi,
    tanda tambah, tanda hubung, dan tanda kurung.
    """

    if not isinstance(value, str):
        return "no_telpon_supplier harus berupa teks"

    value = value.strip()

    if not value:
        return "no_telpon_supplier tidak boleh kosong"

    if len(value) > FIELDS["no_telpon_supplier"]:
        return (
            "no_telpon_supplier maksimal "
            f"{FIELDS['no_telpon_supplier']} karakter"
        )

    if not re.fullmatch(r"[0-9+() -]+", value):
        return "no_telpon_supplier mengandung karakter yang tidak valid"

    # Memastikan setidaknya ada satu angka
    if not re.search(r"[0-9]", value):
        return "Nomor telepon harus mengandung angka"

    return None


# ==========================================
# NORMALISASI DATA SUPPLIER
# ==========================================

def normalize_data(data):
    """
    Membersihkan spasi di awal dan akhir
    setiap field teks.
    """

    normalized = data.copy()

    text_fields = {
        "id_supplier",
        "nama_supplier",
        "alamat_supplier",
        "no_telpon_supplier"
    }

    for field in text_fields:
        if field in normalized and isinstance(normalized[field], str):
            normalized[field] = normalized[field].strip()

    return normalized


# ==========================================
# VALIDASI DATA SUPPLIER
# ==========================================

def validate(data, required_fields=None, allow_id=False):
    """
    Memvalidasi data supplier.

    required_fields:
        Field yang wajib dikirim.

    allow_id:
        True untuk POST karena id_supplier
        boleh dikirim ketika membuat data.
    """

    if not isinstance(data, dict):
        return "Body harus berupa JSON object"

    if required_fields is None:
        required_fields = []

    # Field yang diperbolehkan
    allowed_fields = set(FIELDS)

    if allow_id:
        allowed_fields.add("id_supplier")

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - allowed_fields

    if unknown:
        return "Field tidak dikenal: " + ", ".join(sorted(unknown))

    # Memeriksa field wajib
    for field in required_fields:

        if field not in data:
            return f"{field} wajib dikirim"

        value = data[field]

        if field == "id_supplier":
            error = validate_id_supplier(value)

        elif field == "no_telpon_supplier":
            error = validate_phone(value)

        else:
            error = validate_text(
                field,
                value,
                FIELDS[field]
            )

        if error:
            return error

    return None


# ==========================================
# GET SEMUA SUPPLIER
# ==========================================

def get_all():

    try:
        return {
            "message": "Data supplier berhasil diambil",
            "data": supplier.get_all()
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data supplier"
        }, 500


# ==========================================
# GET SUPPLIER BERDASARKAN ID
# ==========================================

def get_by_id(id_supplier):

    try:
        data = supplier.get_by_id(id_supplier)

        if data is None:
            return {
                "message": "Supplier tidak ditemukan"
            }, 404

        return {
            "data": data
        }, 200

    except Exception:
        return {
            "message": "Gagal mengambil data supplier"
        }, 500


# ==========================================
# POST TAMBAH SUPPLIER
# ==========================================

def create():

    # Mengambil body JSON
    data = request.get_json(silent=True)

    # Memeriksa format JSON
    if not isinstance(data, dict):
        return {
            "message": "Body harus berupa JSON object"
        }, 400

    # Memastikan semua field wajib dikirim
    required_fields = {
        "id_supplier",
        *FIELDS.keys()
    }

    # Validasi seluruh field
    error = validate(
        data,
        required_fields=required_fields,
        allow_id=True
    )

    if error:
        return {
            "message": error
        }, 400

    # Normalisasi data
    data = normalize_data(data)

    id_supplier = data["id_supplier"]

    try:

        # Memeriksa apakah ID sudah digunakan
        if supplier.get_by_id(id_supplier) is not None:
            return {
                "message": "ID supplier sudah digunakan"
            }, 409

        # Menyimpan supplier
        supplier.create(data)

        data_baru = supplier.get_by_id(id_supplier)

        return {
            "message": "Supplier berhasil ditambahkan",
            "data": data_baru if data_baru is not None else data
        }, 201

    except Exception:
        return {
            "message": "Gagal menambahkan supplier"
        }, 400


# ==========================================
# PUT DAN PATCH SUPPLIER
# ==========================================

def update(id_supplier, partial=False):

    # Memeriksa keberadaan supplier
    try:
        existing = supplier.get_by_id(id_supplier)

    except Exception:
        return {
            "message": "Gagal mengambil data supplier"
        }, 500

    if existing is None:
        return {
            "message": "Supplier tidak ditemukan"
        }, 404

    # Mengambil body JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "message": "Body harus berupa JSON object"
        }, 400

    # ID supplier tidak boleh diubah
    if "id_supplier" in data:
        return {
            "message": "id_supplier tidak boleh diubah"
        }, 400

    # Memeriksa field yang tidak dikenal
    unknown = set(data.keys()) - set(FIELDS)

    if unknown:
        return {
            "message": "Field tidak dikenal: " + ", ".join(sorted(unknown))
        }, 400

    # PATCH minimal mengirim satu field
    if partial and not data:
        return {
            "message": "Kirim field yang ingin diubah"
        }, 400

    # PUT wajib mengirim semua field
    if not partial:
        required_fields = set(FIELDS)
    else:
        required_fields = set(data.keys())

    # Validasi data
    error = validate(
        data,
        required_fields=required_fields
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

            # Menggabungkan data lama dan data baru
            merged = {
                field: existing[field]
                for field in FIELDS
            }

            merged.update(update_data)

            supplier.patch(
                id_supplier,
                update_data
            )

        else:

            # PUT mengganti seluruh field supplier
            update_data = {
                field: data[field]
                for field in FIELDS
            }

            merged = update_data

            supplier.update(
                id_supplier,
                update_data
            )

        # Mengambil data terbaru
        data_baru = supplier.get_by_id(id_supplier)

        return {
            "message": "Supplier berhasil diperbarui",
            "data": data_baru if data_baru is not None else {
                "id_supplier": id_supplier,
                **merged
            }
        }, 200

    except Exception:
        return {
            "message": "Gagal memperbarui data supplier"
        }, 400


# ==========================================
# DELETE SUPPLIER
# ==========================================

def delete(id_supplier):

    try:

        # Memeriksa keberadaan supplier
        if supplier.get_by_id(id_supplier) is None:
            return {
                "message": "Supplier tidak ditemukan"
            }, 404

        # Menghapus supplier
        supplier.delete(id_supplier)

        return {
            "message": "Supplier berhasil dihapus"
        }, 200

    except Exception:
        return {
            "message": (
                "Supplier tidak dapat dihapus karena "
                "mungkin masih digunakan oleh tabel supply."
            )
        }, 409


# ==========================================
# DELETE SEMUA SUPPLIER
# ==========================================

def delete_all():

    try:
        total = supplier.delete_all()

        return {
            "message": (
                f"Semua data supplier berhasil dihapus ({total} data)."
            ),
            "terhapus": total
        }, 200

    except Exception as e:

        if getattr(e, "errno", None) == 1451:
            return {
                "message": (
                    "Data supplier tidak dapat dihapus semua karena "
                    "masih digunakan oleh supply."
                )
            }, 409

        return {
            "message": "Gagal menghapus semua data supplier"
        }, 500
