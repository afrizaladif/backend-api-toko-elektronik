import re
from pathlib import Path

import pytest

from controllers import produk_controller
from controllers.auth.auth_controller import validate_nama
from utils.sanitizer import sanitize_dict, sanitize_text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLIENT_DIR = PROJECT_ROOT / "website" / "client"

XSS_SCRIPT = "<script>alert(1)</script>"
XSS_IMG = "<img src=x onerror=alert(1)>"
XSS_SVG = "<svg/onload=alert(1)>"

REGISTER_BASE = {
    "nama_user": "Pengguna Aman",
    "email": "xss-test@example.com",
    "no_telepon": "081234567890",
    "password": "Rahasia123",
    "konfirmasi_password": "Rahasia123",
}


def register_payload(**overrides):
    payload = REGISTER_BASE.copy()
    payload.update(overrides)
    return payload


# ==========================================
# XSS PADA ENDPOINT REGISTER (PUBLIK)
# ==========================================

@pytest.mark.parametrize(
    "payload",
    [XSS_SCRIPT, XSS_IMG, XSS_SVG],
    ids=["script-tag", "img-onerror", "svg-onload"],
)
def test_register_rejects_xss_payload(client, payload):
    response = client.post(
        "/api/register",
        json=register_payload(nama_user=payload),
    )

    assert response.status_code == 400
    assert response.is_json

    body = response.get_json()
    assert body["status"] == "error"
    assert "tidak diperbolehkan" in body["message"]

    # Payload tidak boleh dipantulkan kembali (reflected) ke respons.
    raw = response.get_data(as_text=True)
    assert "<script" not in raw
    assert "<img" not in raw
    assert "<svg" not in raw


def test_register_accepts_safe_name_with_punctuation():
    # Huruf, angka, spasi, titik, apostrof, dan tanda hubung tetap diizinkan.
    assert validate_nama("Ahmad Ma'ruf - Toko 2") is True

    # Markup HTML dan karakter berbahaya tetap ditolak.
    assert validate_nama(XSS_SCRIPT) is False
    assert validate_nama(XSS_IMG) is False


# ==========================================
# XSS PADA ENDPOINT PRODUK (ADMIN)
# ==========================================

def produk_payload(nama_produk):
    return {
        "id_produk": "PRD-XSS1",
        "id_merk": "MRK-001",
        "id_kategori": "KAT-001",
        "nama_produk": nama_produk,
        "harga_produk": 1000,
        "stok": 1,
        "diskon_produk": 0,
    }


@pytest.mark.parametrize(
    "payload",
    [XSS_SCRIPT, XSS_IMG],
    ids=["script-tag", "img-onerror"],
)
def test_post_produk_rejects_xss_payload(client, admin_headers, payload):
    response = client.post(
        "/api/produk",
        headers=admin_headers,
        json=produk_payload(payload),
    )

    assert response.status_code == 400

    body = response.get_json()
    assert body["message"] == (
        "nama_produk mengandung karakter yang tidak diperbolehkan."
    )

    raw = response.get_data(as_text=True)
    assert "<script" not in raw
    assert "<img" not in raw


def test_validate_produk_rejects_markup_and_control_chars():
    error = produk_controller.validate(
        produk_payload(XSS_SCRIPT),
        allow_id=True,
    )
    assert error == "nama_produk mengandung karakter yang tidak diperbolehkan."

    error = produk_controller.validate(
        produk_payload("Keyboard\x00 Mekanik"),
        allow_id=True,
    )
    assert error == "nama_produk mengandung karakter yang tidak valid"


def test_validate_text_allows_safe_punctuation():
    assert produk_controller.validate_text(
        "nama_produk",
        'Speaker Bluetooth 2.1" - Hitam',
        255,
    ) is None


# ==========================================
# SANITASI INPUT
# ==========================================

def test_sanitize_text_normalizes_control_chars_and_spaces():
    assert sanitize_text("  halo\x00   dunia  ") == "halo dunia"


def test_sanitize_dict_keeps_password_untouched():
    data = {
        "nama_user": "  Budi   Santoso ",
        "password": "  Pa$$<word>  ",
    }

    result = sanitize_dict(data)

    assert result["nama_user"] == "Budi Santoso"
    # Password tidak boleh diubah agar hash tetap sesuai input pengguna.
    assert result["password"] == "  Pa$$<word>  "


# ==========================================
# HEADER KEAMANAN & CSP
# ==========================================

EXPECTED_CSP_PARTS = [
    "default-src 'self'",
    "script-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
]


@pytest.mark.parametrize("path", ["/", "/api/status"])
def test_csp_and_security_headers_on_frontend_and_api(client, path):
    response = client.get(path)

    assert response.status_code == 200

    csp = response.headers.get("Content-Security-Policy", "")
    for part in EXPECTED_CSP_PARTS:
        assert part in csp

    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("Referrer-Policy") == "no-referrer"


def test_docs_page_has_its_own_csp(client):
    response = client.get("/apidocs/")

    assert response.status_code == 200

    csp = response.headers.get("Content-Security-Policy", "")
    assert "default-src" in csp
    assert "script-src" in csp


# ==========================================
# OUTPUT ENCODING DI FRONTEND
# ==========================================

def test_activity_logs_uses_escape_html_for_inner_html_sink():
    source = (CLIENT_DIR / "js" / "activity-logs.js").read_text(
        encoding="utf-8"
    )

    assert "function escapeHtml" in source
    assert ".innerHTML = pageLogs" in source

    # Setiap field dinamis yang dirender ke tabel harus dibungkus escapeHtml.
    for field in (
        "error_message",
        "aktivitas",
        "endpoint",
        "id_user",
        "role",
    ):
        assert re.search(
            rf"escapeHtml\(\s*log\.{field}\b",
            source,
        ), f"log.{field} belum dibungkus escapeHtml"


def test_pages_have_no_inline_script_or_event_handlers():
    inline_script = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>", re.IGNORECASE)
    inline_handler = re.compile(
        r"\son(?:click|load|error|submit|change|input)\s*=",
        re.IGNORECASE,
    )

    for html_file in sorted(CLIENT_DIR.glob("*.html")):
        source = html_file.read_text(encoding="utf-8")
        assert not inline_script.search(source), (
            f"{html_file.name} masih memiliki inline script"
        )
        assert not inline_handler.search(source), (
            f"{html_file.name} masih memiliki inline event handler"
        )


def test_cors_testing_frontend_does_not_use_inner_html():
    for js_file in sorted((PROJECT_ROOT / "cors-testing" / "js").glob("*.js")):
        source = js_file.read_text(encoding="utf-8")
        assert "innerHTML" not in source, (
            f"{js_file.name} menggunakan innerHTML"
        )
