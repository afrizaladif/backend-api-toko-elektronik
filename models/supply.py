
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA SUPPLY
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM supply"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL SUPPLY BERDASARKAN ID
# ==========================================

def get_by_id(id_supply):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM supply
            WHERE id_supply = %s
        """

        cursor.execute(query, (id_supply,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA SUPPLY
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO supply (
                id_supply,
                id_supplier,
                tanggal_supply
            )
            VALUES (%s, %s, %s)
        """

        values = (
            data["id_supply"],
            data["id_supplier"],
            data["tanggal_supply"]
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
# MEMPERBARUI SELURUH DATA SUPPLY
# ==========================================

def update(id_supply, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE supply
            SET id_supplier = %s,
                tanggal_supply = %s
            WHERE id_supply = %s
        """

        values = (
            data["id_supplier"],
            data["tanggal_supply"],
            id_supply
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
# MEMPERBARUI SEBAGIAN DATA SUPPLY
# ==========================================

def patch(id_supply, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_supplier": "id_supplier",
        "tanggal_supply": "tanggal_supply"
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

    # Nilai input dikirim sebagai parameter.
    values = [
        data[field] for field in fields
    ]

    values.append(id_supply)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE supply
            SET {assignments}
            WHERE id_supply = %s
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
# MENGHAPUS SUPPLY BERDASARKAN ID
# ==========================================

def delete(id_supply):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM supply
            WHERE id_supply = %s
        """

        cursor.execute(query, (id_supply,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA SUPPLY
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM supply"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
