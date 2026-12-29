
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA DETAIL PEMBELIAN
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM detail_pembelian"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL DETAIL PEMBELIAN BERDASARKAN ID
# ==========================================

def get_by_id(id_detail_pembelian):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM detail_pembelian
            WHERE id_detail_pembelian = %s
        """

        cursor.execute(query, (id_detail_pembelian,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA DETAIL PEMBELIAN
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO detail_pembelian (
                id_detail_pembelian,
                id_pembelian,
                kode_serial,
                harga_beli,
                jumlah_pembelian,
                diskon_pembelian
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            data["id_detail_pembelian"],
            data["id_pembelian"],
            data["kode_serial"],
            data["harga_beli"],
            data["jumlah_pembelian"],
            data["diskon_pembelian"]
        )

        cursor.execute(query, values)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MEMPERBARUI SELURUH DATA DETAIL PEMBELIAN
# ==========================================

def update(id_detail_pembelian, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE detail_pembelian
            SET id_pembelian = %s,
                kode_serial = %s,
                harga_beli = %s,
                jumlah_pembelian = %s,
                diskon_pembelian = %s
            WHERE id_detail_pembelian = %s
        """

        values = (
            data["id_pembelian"],
            data["kode_serial"],
            data["harga_beli"],
            data["jumlah_pembelian"],
            data["diskon_pembelian"],
            id_detail_pembelian
        )

        cursor.execute(query, values)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MEMPERBARUI SEBAGIAN DATA DETAIL PEMBELIAN
# ==========================================

def patch(id_detail_pembelian, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_pembelian": "id_pembelian",
        "kode_serial": "kode_serial",
        "harga_beli": "harga_beli",
        "jumlah_pembelian": "jumlah_pembelian",
        "diskon_pembelian": "diskon_pembelian"
    }

    # Memilih kolom yang diizinkan.
    fields = [
        field for field in data
        if field in allowed_fields
    ]

    if not fields:
        return 0

    # Nama kolom hanya berasal dari whitelist.
    assignments = ", ".join(
        f"`{allowed_fields[field]}` = %s"
        for field in fields
    )

    # Nilai input dikirim secara terpisah.
    values = [
        data[field] for field in fields
    ]

    values.append(id_detail_pembelian)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE detail_pembelian
            SET {assignments}
            WHERE id_detail_pembelian = %s
        """

        cursor.execute(query, tuple(values))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS DETAIL PEMBELIAN BERDASARKAN ID
# ==========================================

def delete(id_detail_pembelian):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM detail_pembelian
            WHERE id_detail_pembelian = %s
        """

        cursor.execute(query, (id_detail_pembelian,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA DETAIL PEMBELIAN
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM detail_pembelian"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
