
from db import get_connection


# ==========================================
# MENGAMBIL SEMUA DATA PRODUK
# ==========================================

def get_all():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM produk"
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGAMBIL PRODUK BERDASARKAN ID
# ==========================================

def get_by_id(id_produk):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT *
            FROM produk
            WHERE id_produk = %s
        """

        cursor.execute(query, (id_produk,))

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENAMBAHKAN PRODUK
# ==========================================

def create(data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO produk (
                id_produk,
                id_merk,
                id_kategori,
                nama_produk,
                harga_produk,
                stok,
                diskon_produk
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            data["id_produk"],
            data["id_merk"],
            data["id_kategori"],
            data["nama_produk"],
            data["harga_produk"],
            data.get("stok"),
            data["diskon_produk"]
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
# MEMPERBARUI SELURUH DATA PRODUK
# ==========================================

def update(id_produk, data):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE produk
            SET id_merk = %s,
                id_kategori = %s,
                nama_produk = %s,
                harga_produk = %s,
                stok = %s,
                diskon_produk = %s
            WHERE id_produk = %s
        """

        values = (
            data["id_merk"],
            data["id_kategori"],
            data["nama_produk"],
            data["harga_produk"],
            data.get("stok"),
            data["diskon_produk"],
            id_produk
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
# MEMPERBARUI SEBAGIAN DATA PRODUK
# ==========================================

def patch(id_produk, data):

    # Whitelist kolom yang boleh diperbarui.
    allowed_fields = {
        "id_merk": "id_merk",
        "id_kategori": "id_kategori",
        "nama_produk": "nama_produk",
        "harga_produk": "harga_produk",
        "stok": "stok",
        "diskon_produk": "diskon_produk"
    }

    # Hanya mengambil kolom yang termasuk whitelist.
    fields = [
        field for field in data
        if field in allowed_fields
    ]

    if not fields:
        return 0

    # Nama kolom hanya berasal dari whitelist.
    assignments = ", ".join(
        f"{allowed_fields[field]} = %s"
        for field in fields
    )

    # Nilai input tetap dikirim sebagai parameter.
    values = [
        data[field] for field in fields
    ]

    values.append(id_produk)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = f"""
            UPDATE produk
            SET {assignments}
            WHERE id_produk = %s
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
# MENGHAPUS PRODUK BERDASARKAN ID
# ==========================================

def delete(id_produk):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            DELETE FROM produk
            WHERE id_produk = %s
        """

        cursor.execute(query, (id_produk,))
        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MENGHAPUS SELURUH DATA PRODUK
# ==========================================

def delete_all():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM produk"

        cursor.execute(query)
        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
