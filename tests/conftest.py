import os
import sys
import time
from pathlib import Path

import jwt
import pytest
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

from app import app as flask_app  # noqa: E402
from extension import limiter  # noqa: E402


@pytest.fixture(scope="session")
def app():
    flask_app.config.update(TESTING=True)
    limiter.enabled = False
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def admin_headers():
    secret_key = os.getenv("JWT_SECRET_KEY")
    issuer = os.getenv("JWT_ISSUER")
    audience = os.getenv("JWT_AUDIENCE")

    if not secret_key or not issuer or not audience:
        pytest.skip("Konfigurasi JWT (.env) belum lengkap")

    now = int(time.time())
    token = jwt.encode(
        {
            "iss": issuer,
            "sub": "USR001",
            "aud": audience,
            "iat": now,
            "exp": now + 3600,
            "jti": "pytest-admin-token",
            "id_user": "USR001",
            "user_id": "USR001",
            "nama": "Admin Pengujian",
            "email": "admin@example.com",
            "role": "admin",
        },
        secret_key,
        algorithm="HS256",
    )

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def db_available():
    load_dotenv(PROJECT_ROOT / ".env")

    from db import get_connection

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        connection.close()
        return True
    except Exception as error:  # pragma: no cover - bergantung lingkungan
        pytest.skip(f"Database tidak tersedia untuk pengujian: {error}")


@pytest.fixture()
def db_connection():
    from db import get_connection

    try:
        connection = get_connection()
    except Exception as error:  # pragma: no cover - bergantung lingkungan
        pytest.skip(f"Database tidak tersedia untuk pengujian: {error}")

    try:
        yield connection
    finally:
        try:
            connection.rollback()
        except Exception:
            pass
        connection.close()
