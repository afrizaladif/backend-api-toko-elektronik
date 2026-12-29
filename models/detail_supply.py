
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA DETAIL SUPPLY
# ==========================================

def get_all():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = "SELECT * FROM detail_supply"

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENGAMBIL DETAIL SUPPLY BERDASARKAN ID
# ==========================================

def get_by_id(id_detail_supply):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM detail_supply
            WHERE id_detail_supply = %s
        """

        cursor.execute(query, (id_detail_supply,))

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENAMBAHKAN DATA DETAIL SUPPLY
# ==========================================

def create(data):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO detail_supply (
                id_detail_supply,
                id_supply,
                id_produk,
                jumlah_supply
            )
            VALUES (%s, %s, %s, %s)
        """

        values = (
            data["id_detail_supply"],
            data["id_supply"],
            data["id_produk"],
            data["jumlah_supply"]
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
# MEMPERBARUI SELURUH DATA DETAIL SUPPLY
# ==========================================

def update(id_detail_supply, data):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE detail_supply
            SET id_supply = %s,
                id_produk = %s,
                jumlah_supply = %s
            WHERE id_detail_supply = %s
        """

        values = (
            data["id_supply"],
            data["id_produk"],
            data["jumlah_supply"],
            id_detail_supply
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
# MEMPERBARUI SEBAGIAN DATA DETAIL SUPPLY
# ==========================================

def patch(id_detail_supply, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_supply": "id_supply",
        "id_produk": "id_produk",
        "jumlah_supply": "jumlah_supply"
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

    values.append(id_detail_supply)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = f"""
            UPDATE detail_supply
            SET {assignments}
            WHERE id_detail_supply = %s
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
# MENGHAPUS DETAIL SUPPLY BERDASARKAN ID
# ==========================================

def delete(id_detail_supply):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            DELETE FROM detail_supply
            WHERE id_detail_supply = %s
        """

        cursor.execute(query, (id_detail_supply,))

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==========================================
# MENGHAPUS SELURUH DATA DETAIL SUPPLY
# ==========================================

def delete_all():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = "DELETE FROM detail_supply"

        cursor.execute(query)

        conn.commit()

        return cursor.rowcount

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
