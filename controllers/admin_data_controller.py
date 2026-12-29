
from flask import g, jsonify

from models import admin_data


# ==========================================
# MENGHAPUS SEMUA DATA (KHUSUS ADMIN)
# ==========================================

def delete_all_data():

    try:

        # Mengambil informasi pengguna yang sedang login
        current_user = getattr(g, "current_user", None)

        if not isinstance(current_user, dict):
            return jsonify({
                "status": "error",
                "message": "Informasi pengguna tidak ditemukan"
            }), 401

        # Mengambil ID admin
        current_admin_id = (
            current_user.get("id_user")
            or current_user.get("id")
        )

        if current_admin_id is None:
            return jsonify({
                "status": "error",
                "message": "ID admin tidak ditemukan"
            }), 401

        # Memastikan ID admin berupa teks atau angka
        if (
            isinstance(current_admin_id, bool)
            or not isinstance(current_admin_id, (str, int))
        ):
            return jsonify({
                "status": "error",
                "message": "ID admin tidak valid"
            }), 401

        current_admin_id = str(current_admin_id).strip()

        if not current_admin_id:
            return jsonify({
                "status": "error",
                "message": "ID admin tidak valid"
            }), 401

        # Menghapus seluruh data kecuali akun admin aktif
        counts = admin_data.delete_all_data(
            exclude_user_id=current_admin_id
        )

        # Memastikan hasil model berupa dictionary
        if not isinstance(counts, dict):
            raise ValueError(
                "Hasil penghapusan dari model tidak valid"
            )

        # Memastikan seluruh jumlah baris berupa bilangan bulat
        for table, count in counts.items():

            if (
                isinstance(count, bool)
                or not isinstance(count, int)
                or count < 0
            ):
                raise ValueError(
                    f"Jumlah data tabel {table} tidak valid"
                )

        # Menghitung total data yang berhasil dihapus
        total = sum(counts.values())

        return jsonify({
            "status": "success",
            "message": (
                "Semua data berhasil dihapus "
                f"({total} baris). "
                "Akun admin yang sedang login dipertahankan."
            ),
            "terhapus": total,
            "detail": counts
        }), 200

    except Exception as e:

        # Error dicatat di terminal server,
        # tetapi tidak ditampilkan kepada client.
        print("ERROR DELETE ALL DATA:", repr(e))

        # MySQL foreign key constraint
        if getattr(e, "errno", None) == 1451:
            return jsonify({
                "status": "error",
                "message": (
                    "Data tidak dapat dihapus karena "
                    "masih memiliki relasi dengan tabel lain."
                )
            }), 409

        return jsonify({
            "status": "error",
            "message": "Gagal menghapus semua data"
        }), 500
