
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA KATEGORI
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM kategori"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL KATEGORI BERDASARKAN ID
# ==========================================

def get_by_id(id_kategori):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM kategori
            WHERE id_kategori = %s
        """

        cursor.execute(query, (id_kategori,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN DATA KATEGORI
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO kategori (
                id_kategori,
                nama_kategori
            )
            VALUES (%s, %s)
        """

        values = (
            data["id_kategori"],
            data["nama_kategori"]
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
# MEMPERBARUI DATA KATEGORI
# ==========================================

def update(id_kategori, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE kategori
            SET nama_kategori = %s
            WHERE id_kategori = %s
        """

        values = (
            data["nama_kategori"],
            id_kategori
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
# MEMPERBARUI SEBAGIAN DATA KATEGORI
# ==========================================

def patch(id_kategori, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "nama_kategori": "nama_kategori"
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

    values.append(id_kategori)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE kategori
            SET {assignments}
            WHERE id_kategori = %s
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
# MENGHAPUS KATEGORI BERDASARKAN ID
# ==========================================

def delete(id_kategori):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM kategori
            WHERE id_kategori = %s
        """

        cursor.execute(query, (id_kategori,))

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA KATEGORI
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM kategori"

        cursor.execute(query)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
