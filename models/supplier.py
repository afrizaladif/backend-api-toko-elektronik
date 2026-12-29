
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA SUPPLIER
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM supplier"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL SUPPLIER BERDASARKAN ID
# ==========================================

def get_by_id(id_supplier):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM supplier
            WHERE id_supplier = %s
        """

        cursor.execute(query, (id_supplier,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA SUPPLIER
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO supplier (
                id_supplier,
                nama_supplier,
                alamat_supplier,
                no_telpon_supplier
            )
            VALUES (%s, %s, %s, %s)
        """

        values = (
            data["id_supplier"],
            data["nama_supplier"],
            data["alamat_supplier"],
            data["no_telpon_supplier"]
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
# MEMPERBARUI SELURUH DATA SUPPLIER
# ==========================================

def update(id_supplier, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE supplier
            SET nama_supplier = %s,
                alamat_supplier = %s,
                no_telpon_supplier = %s
            WHERE id_supplier = %s
        """

        values = (
            data["nama_supplier"],
            data["alamat_supplier"],
            data["no_telpon_supplier"],
            id_supplier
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
# MEMPERBARUI SEBAGIAN DATA SUPPLIER
# ==========================================

def patch(id_supplier, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "nama_supplier": "nama_supplier",
        "alamat_supplier": "alamat_supplier",
        "no_telpon_supplier": "no_telpon_supplier"
    }

    # Memilih kolom yang diizinkan saja.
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

    values.append(id_supplier)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE supplier
            SET {assignments}
            WHERE id_supplier = %s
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
# MENGHAPUS SUPPLIER BERDASARKAN ID
# ==========================================

def delete(id_supplier):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM supplier
            WHERE id_supplier = %s
        """

        cursor.execute(query, (id_supplier,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA SUPPLIER
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM supplier"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
