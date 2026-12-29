
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA MERK
# ==========================================

def get_all():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = "SELECT * FROM merk"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENGAMBIL MERK BERDASARKAN ID
# ==========================================

def get_by_id(id_merk):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM merk
            WHERE id_merk = %s
        """

        cursor.execute(query, (id_merk,))

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENAMBAHKAN DATA MERK
# ==========================================

def create(data):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO merk (
                id_merk,
                nama_merk
            )
            VALUES (%s, %s)
        """

        values = (
            data["id_merk"],
            data["nama_merk"]
        )

        cursor.execute(query, values)

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MEMPERBARUI DATA MERK
# ==========================================

def update(id_merk, data):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE merk
            SET nama_merk = %s
            WHERE id_merk = %s
        """

        values = (
            data["nama_merk"],
            id_merk
        )

        cursor.execute(query, values)

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MEMPERBARUI SEBAGIAN DATA MERK
# ==========================================

def patch(id_merk, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "nama_merk": "nama_merk"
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

    values.append(id_merk)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = f"""
            UPDATE merk
            SET {assignments}
            WHERE id_merk = %s
        """

        cursor.execute(query, tuple(values))

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENGHAPUS MERK BERDASARKAN ID
# ==========================================

def delete(id_merk):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            DELETE FROM merk
            WHERE id_merk = %s
        """

        cursor.execute(query, (id_merk,))

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENGHAPUS SELURUH DATA MERK
# ==========================================

def delete_all():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = "DELETE FROM merk"

        cursor.execute(query)

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
