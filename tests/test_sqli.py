import ast
from pathlib import Path
from urllib.parse import quote

import pytest

from controllers import produk_controller
from models import admin_data

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"

# MySQL/MariaDB membutuhkan spasi setelah "--" agar dianggap komentar.
SQLI_TAUTOLOGY = "' OR '1'='1' -- "
SQLI_TAUTOLOGY_2 = "' OR '1'='1"
SQLI_COMMENT = "'--"


# ==========================================
# SQLi PADA ENDPOINT LOGIN
# ==========================================

@pytest.mark.parametrize(
    "email",
    [
        SQLI_TAUTOLOGY,
        f"admin@example.com{SQLI_TAUTOLOGY}",
        f"admin@example.com{SQLI_COMMENT}",
        "admin@example.com' UNION SELECT 1,2,3,4,5 --",
    ],
    ids=[
        "tautology",
        "email-suffix-tautology",
        "email-suffix-comment",
        "union-select",
    ],
)
def test_login_rejects_sqli_payload_in_email(client, email):
    response = client.post(
        "/api/login",
        json={"email": email, "password": "Password123"},
    )

    assert response.status_code == 400

    body = response.get_json()
    assert body["status"] == "error"
    assert body["message"] == "Format email tidak valid."
    assert "access_token" not in body


# ==========================================
# SQLi PADA PATH PARAMETER ENDPOINT PRODUK
# ==========================================

@pytest.mark.parametrize(
    "id_produk",
    [
        f"PROD-001{SQLI_TAUTOLOGY_2}",
        f"PROD-001{SQLI_COMMENT}",
        "PROD-001'UNION--",
    ],
    ids=["tautology", "comment", "union-select"],
)
def test_get_produk_rejects_sqli_payload_in_path(client, admin_headers, id_produk):
    encoded_id = quote(id_produk, safe="")
    response = client.get(f"/api/produk/{encoded_id}", headers=admin_headers)

    assert response.status_code == 400

    body = response.get_json()
    assert body["message"] == (
        "id_produk hanya boleh berisi huruf, angka, "
        "tanda hubung, dan underscore"
    )


def test_sqli_string_in_product_name_is_allowed_as_plain_text():
    # Tanda kutip bukan markup HTML; keamanannya bergantung pada
    # parameterized query, bukan pada penolakan karakter kutip.
    data = {
        "id_produk": "PRD-SQLI1",
        "id_merk": "MRK-001",
        "id_kategori": "KAT-001",
        "nama_produk": f"Produk {SQLI_TAUTOLOGY}",
        "harga_produk": 1000,
        "stok": 1,
        "diskon_produk": 0,
    }

    assert produk_controller.validate(data, allow_id=True) is None


# ==========================================
# BUKTI PARAMETERIZED QUERY (DATABASE)
# ==========================================

def test_parameterized_query_blocks_tautology(db_connection):
    cursor = db_connection.cursor()

    try:
        cursor.execute(
            "CREATE TEMPORARY TABLE sqli_demo (email VARCHAR(100))"
        )
        cursor.execute(
            "INSERT INTO sqli_demo (email) VALUES (%s)",
            ("admin@example.com",),
        )

        # Query rentan (string interpolation) -> tautologi benar, 1 baris bocor.
        vulnerable_query = (
            f"SELECT COUNT(*) FROM sqli_demo "
            f"WHERE email = '{SQLI_TAUTOLOGY}'"
        )
        cursor.execute(vulnerable_query)
        assert cursor.fetchone()[0] == 1

        # Query aman (parameterized) -> payload diperlakukan sebagai data biasa.
        cursor.execute(
            "SELECT COUNT(*) FROM sqli_demo WHERE email = %s",
            (SQLI_TAUTOLOGY,),
        )
        assert cursor.fetchone()[0] == 0

    finally:
        cursor.execute("DROP TEMPORARY TABLE IF EXISTS sqli_demo")
        cursor.close()


def test_login_password_sqli_payload_does_not_bypass_auth(client, db_available):
    response = client.post(
        "/api/login",
        json={
            "email": "admin@example.com",
            "password": SQLI_TAUTOLOGY,
        },
    )

    assert response.status_code == 401

    body = response.get_json()
    assert body["status"] == "error"
    assert body["message"] == "Email atau password salah."
    assert "access_token" not in body


def test_user_lookup_treats_sqli_email_as_literal_data(db_available):
    from models import users

    user = users.get_by_email(f"admin@example.com{SQLI_TAUTOLOGY}")

    assert user is None


# ==========================================
# PEMERIKSAAN STATIS MODEL
# ==========================================

def _iter_execute_calls(tree):
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "execute"
            and node.args
        ):
            yield node


def _is_dynamic_sql(node):
    return (
        isinstance(node, (ast.JoinedStr, ast.BinOp))
        or (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "format"
        )
    )


def test_all_model_queries_are_parameterized_or_static_constants():
    dynamic_execute_files = []

    for model_file in sorted(MODELS_DIR.glob("*.py")):
        tree = ast.parse(model_file.read_text(encoding="utf-8"))

        for call in _iter_execute_calls(tree):
            if _is_dynamic_sql(call.args[0]):
                dynamic_execute_files.append(model_file.name)

    # Query dinamis hanya diizinkan pada:
    # 1. admin_data.py -> DELETE FROM {table}, nama tabel dari DELETE_ORDER.
    # 2. users.py -> SET {assignments}, nama kolom dari ALLOWED_FIELDS dan
    #    seluruh nilai dikirim lewat parameter tuple(values).
    assert sorted(set(dynamic_execute_files)) == ["admin_data.py", "users.py"]

    users_source = (MODELS_DIR / "users.py").read_text(encoding="utf-8")
    assert "ALLOWED_FIELDS" in users_source
    assert 'f"{field} = %s"' in users_source
    assert "tuple(values)" in users_source


def test_admin_data_uses_hardcoded_table_whitelist():
    assert set(admin_data.DELETE_ORDER) == {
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
    }
    assert all(
        table.replace("_", "").isalnum()
        for table in admin_data.DELETE_ORDER
    )


def test_users_model_uses_placeholder_for_email_lookup():
    source = (MODELS_DIR / "users.py").read_text(encoding="utf-8")

    assert "WHERE email = %s" in source
    assert "WHERE email = '{email}'" not in source
    assert "WHERE email = ' +" not in source
