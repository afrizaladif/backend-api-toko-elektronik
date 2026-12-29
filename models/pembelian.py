
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA PEMBELIAN
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM pembelian"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL PEMBELIAN BERDASARKAN ID
# ==========================================

def get_by_id(id_pembelian):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM pembelian
            WHERE id_pembelian = %s
        """

        cursor.execute(query, (id_pembelian,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA PEMBELIAN
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO pembelian (
                id_pembelian,
                id_customer,
                tanggal_pembelian,
                total_harga,
                tipe_diskon
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            data["id_pembelian"],
            data["id_user"],
            data["tanggal_pembelian"],
            data["total_harga"],
            data["tipe_diskon"]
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
# MEMPERBARUI SELURUH DATA PEMBELIAN
# ==========================================

def update(id_pembelian, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE pembelian
            SET id_customer = %s,
                tanggal_pembelian = %s,
                total_harga = %s,
                tipe_diskon = %s
            WHERE id_pembelian = %s
        """

        values = (
            data["id_customer"],
            data["tanggal_pembelian"],
            data["total_harga"],
            data["tipe_diskon"],
            id_pembelian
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
# MEMPERBARUI SEBAGIAN DATA PEMBELIAN
# ==========================================

def patch(id_pembelian, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_customer": "id_customer",
        "tanggal_pembelian": "tanggal_pembelian",
        "total_harga": "total_harga",
        "tipe_diskon": "tipe_diskon"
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

    # Nilai input dikirim sebagai parameter.
    values = [
        data[field] for field in fields
    ]

    values.append(id_pembelian)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE pembelian
            SET {assignments}
            WHERE id_pembelian = %s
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
# MENGHAPUS PEMBELIAN BERDASARKAN ID
# ==========================================

def delete(id_pembelian):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM pembelian
            WHERE id_pembelian = %s
        """

        cursor.execute(query, (id_pembelian,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA PEMBELIAN
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM pembelian"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
