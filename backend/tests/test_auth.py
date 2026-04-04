async def test_register_success(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123", "nickname": "Tester"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["username"] == "testuser"
    assert body["data"]["nickname"] == "Tester"
    assert body["data"]["status"] == "active"
    assert body["data"]["role"] == "user"


async def test_register_duplicate_username(client):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123"},
    )
    resp = await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass456"},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 40001


async def test_register_missing_fields(client):
    resp = await client.post("/api/v1/auth/register", json={})
    assert resp.status_code == 422


async def test_login_success(client):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123"},
    )
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "pass123"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


async def test_login_wrong_password(client):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123"},
    )
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "wrongpass"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 40002


async def test_login_nonexistent_user(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "nonexistent", "password": "pass123"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 40002


async def test_refresh_token_success(client):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123"},
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "pass123"},
    )
    refresh_token = login_resp.json()["data"]["refresh_token"]

    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert "refresh_token" in data


async def test_refresh_token_invalid(client):
    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token-string"},
    )
    assert resp.status_code == 401


async def test_refresh_token_with_access_token(client):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "testuser", "password": "pass123"},
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "pass123"},
    )
    access_token = login_resp.json()["data"]["access_token"]

    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": access_token},
    )
    assert resp.status_code == 401


async def test_login_inactive_account(client, db_session):
    from app.models import User
    from app.security import hash_password

    user = User(
        username="inactiveuser",
        password_hash=hash_password("pass123"),
        nickname="Inactive",
        status="deactivated",
    )
    db_session.add(user)
    await db_session.commit()

    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "inactiveuser", "password": "pass123"},
    )
    assert resp.status_code == 403
    assert resp.json()["code"] == 40003


async def test_refresh_token_user_not_found(client):
    from app.security import create_refresh_token

    token = create_refresh_token("nonexistent-user-id")
    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": token},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 40102


async def test_health_check(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["message"] == "ok"
