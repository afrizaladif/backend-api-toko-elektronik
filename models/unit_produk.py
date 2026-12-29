
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA UNIT PRODUK
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM unit_produk"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL UNIT PRODUK BERDASARKAN KODE SERIAL
# ==========================================

def get_by_id(kode_serial):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM unit_produk
            WHERE kode_serial = %s
        """

        cursor.execute(query, (kode_serial,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA UNIT PRODUK
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO unit_produk (
                kode_serial,
                id_detail_supply,
                id_produk,
                status
            )
            VALUES (%s, %s, %s, %s)
        """

        values = (
            data["kode_serial"],
            data["id_detail_supply"],
            data["id_produk"],
            data["status"]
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
# MEMPERBARUI SELURUH DATA UNIT PRODUK
# ==========================================

def update(kode_serial, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE unit_produk
            SET id_detail_supply = %s,
                id_produk = %s,
                status = %s
            WHERE kode_serial = %s
        """

        values = (
            data["id_detail_supply"],
            data["id_produk"],
            data["status"],
            kode_serial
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
# MEMPERBARUI SEBAGIAN DATA UNIT PRODUK
# ==========================================

def patch(kode_serial, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_detail_supply": "id_detail_supply",
        "id_produk": "id_produk",
        "status": "status"
    }

    # Memilih kolom yang diizinkan.
    fields = [
        field for field in data
        if field in allowed_fields
    ]

    if not fields:
        return 0

    # Nama kolom berasal dari whitelist.
    assignments = ", ".join(
        f"`{allowed_fields[field]}` = %s"
        for field in fields
    )

    # Nilai input dikirim secara terpisah.
    values = [
        data[field] for field in fields
    ]

    values.append(kode_serial)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE unit_produk
            SET {assignments}
            WHERE kode_serial = %s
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
# MENGHAPUS UNIT PRODUK BERDASARKAN KODE SERIAL
# ==========================================

def delete(kode_serial):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM unit_produk
            WHERE kode_serial = %s
        """

        cursor.execute(query, (kode_serial,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA UNIT PRODUK
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM unit_produk"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
