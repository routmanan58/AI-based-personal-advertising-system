import sqlite3

import pytest

import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "test_ads.db"))
    app_module.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="test-only-secret",
        DB_READY=False,
    )
    with app_module.app.test_client() as test_client:
        yield test_client


def register(client, username="dibyo", password="correct-horse-123", interest="technology"):
    return client.post(
        "/register",
        data={"name": username, "password": password, "interest": interest},
        follow_redirects=True,
    )


def test_registration_hashes_password_and_shows_recommendations(client):
    response = register(client)
    assert response.status_code == 200
    assert b"Buy the latest laptop" in response.data

    connection = app_module.get_db()
    try:
        row = connection.execute(
            "SELECT password_hash FROM users WHERE username = ?", ("dibyo",)
        ).fetchone()
    finally:
        connection.close()

    assert row is not None
    assert row[0] != "correct-horse-123"
    assert app_module.check_password_hash(row[0], "correct-horse-123")


def test_login_rejects_wrong_password_and_accepts_correct_password(client):
    register(client)

    wrong = client.post(
        "/login",
        data={"name": "dibyo", "password": "wrong-password"},
    )
    assert wrong.status_code == 401

    correct = client.post(
        "/login",
        data={"name": "dibyo", "password": "correct-horse-123"},
        follow_redirects=True,
    )
    assert correct.status_code == 200
    assert b"Welcome, dibyo!" in correct.data


def test_dashboard_requires_a_session(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_duplicate_username_is_rejected(client):
    register(client)
    duplicate = client.post(
        "/register",
        data={
            "name": "dibyo",
            "password": "another-password-123",
            "interest": "gaming",
        },
    )
    assert duplicate.status_code == 409


def test_invalid_interest_is_rejected(client):
    response = client.post(
        "/register",
        data={
            "name": "another-user",
            "password": "correct-horse-123",
            "interest": "unknown",
        },
    )
    assert response.status_code == 400
