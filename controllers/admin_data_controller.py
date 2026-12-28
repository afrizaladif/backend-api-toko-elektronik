from flask import g, jsonify

from models import admin_data


# ==========================================
# MENGHAPUS SEMUA DATA (KHUSUS ADMIN)
# ==========================================

def delete_all_data():
    try:
        current_user = getattr(g, "current_user", None) or {}
        current_admin_id = (
            current_user.get("id_user")
            or current_user.get("id")
        )

        counts = admin_data.delete_all_data(
            exclude_user_id=current_admin_id
        )
        total = sum(counts.values())

        return jsonify({
            "status": "success",
            "message": (
                "Semua data berhasil dihapus "
                f"({total} baris). Akun admin yang sedang login dipertahankan."
            ),
            "terhapus": total,
            "detail": counts
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Gagal menghapus semua data"
        }), 500
