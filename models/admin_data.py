from db import get_connection


# ==========================================
# URUTAN TABEL UNTUK RESET SEMUA DATA
# Disusun dari tabel anak ke tabel induk
# agar aman terhadap foreign key.
# ==========================================

DELETE_ORDER = [
    "detail_pembelian",
    "pembelian",
    "unit_produk",
    "detail_supply",
    "supply",
    "produk",
    "supplier",
    "merk",
    "kategori",
    "users",
    "activity_logs",
]


def delete_all_data(exclude_user_id=None):
    """
    Menghapus seluruh data pada semua tabel dalam satu transaksi.
    Akun admin yang sedang login dapat dipertahankan dengan
    mengirimkan exclude_user_id.
    """
    connection = get_connection()
    cursor = connection.cursor()

    try:
        counts = {}

        for table in DELETE_ORDER:
            if table == "users" and exclude_user_id:
                cursor.execute(
                    "DELETE FROM users WHERE id_user != %s",
                    (exclude_user_id,)
                )
            else:
                cursor.execute(f"DELETE FROM {table}")

            counts[table] = cursor.rowcount

        connection.commit()
        return counts

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
