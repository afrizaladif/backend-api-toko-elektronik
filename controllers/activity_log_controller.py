
from flask import jsonify

from models import activity_log


# ==========================================
# MENGAMBIL SEMUA ACTIVITY LOG
# ==========================================

def get_all():
    try:
        data = activity_log.get_all()

        return jsonify({
            "status": "success",
            "message": "Data activity log berhasil diambil",
            "jumlah": len(data),
            "data": data
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Gagal mengambil data activity log"
        }), 500


# ==========================================
# MENGAMBIL ACTIVITY LOG BERDASARKAN USER
# ==========================================

def get_by_user(id_user):
    try:
        data = activity_log.get_by_user(id_user)

        return jsonify({
            "status": "success",
            "message": "Data activity log pengguna berhasil diambil",
            "jumlah": len(data),
            "data": data
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Gagal mengambil data activity log pengguna"
        }), 500


# ==========================================
# MENGAMBIL ACTIVITY LOG BERDASARKAN ROLE
# ==========================================

def get_by_role(role):
    try:
        data = activity_log.get_by_role(role)

        return jsonify({
            "status": "success",
            "message": "Data activity log berdasarkan role berhasil diambil",
            "jumlah": len(data),
            "data": data
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Gagal mengambil data activity log berdasarkan role"
        }), 500


# ==========================================
# MENGHAPUS SEMUA ACTIVITY LOG
# ==========================================

def delete_all():
    try:
        total = activity_log.delete_all()

        return jsonify({
            "status": "success",
            "message": f"Semua activity log berhasil dihapus ({total} data).",
            "terhapus": total
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Gagal menghapus semua activity log"
        }), 500
