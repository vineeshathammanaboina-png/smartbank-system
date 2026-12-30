import re

import pytest
from werkzeug.security import generate_password_hash

from app import ALLOWED_SERVICES, app, create_table, get_db


@pytest.fixture
def client(tmp_path):
    app.config.update(
        TESTING=True,
        DATABASE=str(tmp_path / "test.db"),
        ADMIN_USERNAME="admin",
        ADMIN_PASSWORD_HASH=generate_password_hash("test-password"),
    )
    create_table()
    return app.test_client()


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="(\w+)"', html)[1]


def login(client, password="test-password"):
    return client.post("/login", data={
        "username": "admin", "password": password,
        "csrf_token": token(client, "/login")})


def submit(client, service="New Bank Account", name="Test User"):
    return client.post("/submit", json={"customer_name": name, "service_type": service})


def status():
    conn = get_db()
    value = conn.execute("SELECT status FROM requests").fetchone()[0]
    conn.close()
    return value


@pytest.mark.parametrize("service", ALLOWED_SERVICES)
def test_submit_accepts_each_service(client, service):
    assert submit(client, service).status_code == 200


def test_submit_rejects_unknown_service(client):
    assert submit(client, "Loan").status_code == 400


def test_submit_requires_name(client):
    assert submit(client, name="  ").status_code == 400


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.location


def test_update_requires_login(client):
    submit(client)
    client.post("/update_status/1/Approved")
    assert status() == "Pending"


def test_wrong_password_is_refused(client):
    assert login(client, "wrong").status_code == 401
    assert client.get("/dashboard").status_code == 302


def test_admin_can_approve(client):
    submit(client)
    login(client)
    client.post("/update_status/1/Approved",
                data={"csrf_token": token(client, "/dashboard")})
    assert status() == "Approved"


def test_update_requires_csrf_token(client):
    submit(client)
    login(client)
    assert client.post("/update_status/1/Approved").status_code == 400
    assert status() == "Pending"


def test_logout_ends_session(client):
    login(client)
    client.post("/logout", data={"csrf_token": token(client, "/dashboard")})
    assert client.get("/dashboard").status_code == 302


@pytest.mark.parametrize("path", ["/static/style.css", "/static/script.js"])
def test_static_files_load(client, path):
    assert client.get(path).status_code == 200
