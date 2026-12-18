
from db import get_connection
from extension import bcrypt


# ==========================================
# MEMBUAT ADMIN PERTAMA
# ==========================================

def seed_admin():

    nama_user = "Admin"
    email = "admin@gmail.com"
    password = "Admin123"
    no_telepon = "081234567890"
    role = "admin"

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Periksa apakah email sudah terdaftar
        cursor.execute("""
            SELECT id_user
            FROM users
            WHERE email = %s
        """, (email,))

        if cursor.fetchone():
            print("Admin sudah terdaftar!")
            return

        # Generate ID Admin
        cursor.execute("""
            SELECT id_user
            FROM users
            WHERE id_user REGEXP '^USR[0-9]+$'
            ORDER BY CAST(SUBSTRING(id_user, 4) AS UNSIGNED) DESC
            LIMIT 1
        """)

        result = cursor.fetchone()

        if result:
            last_number = int(result[0][3:])
            new_number = last_number + 1
        else:
            new_number = 1

        id_user = f"USR{new_number:03d}"

        # Hash password menggunakan Bcrypt
        password_hash = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        # Simpan Admin
        cursor.execute("""
            INSERT INTO users (
                id_user,
                nama_user,
                email,
                password,
                no_telepon,
                role
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            id_user,
            nama_user,
            email,
            password_hash,
            no_telepon,
            role
        ))

        conn.commit()

        print("Admin pertama berhasil dibuat!")
        print("ID Admin:", id_user)
        print("Email:", email)

    except Exception as error:
        if conn:
            conn.rollback()

        print("Gagal membuat Admin:", error)

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


if __name__ == "__main__":
    seed_admin()
