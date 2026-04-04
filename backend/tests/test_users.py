async def test_get_profile_success(client, auth_headers):
    resp = await client.get("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "testuser1"
    assert data["nickname"] == "TestUser"
    assert data["status"] == "active"


async def test_get_profile_unauthorized(client):
    resp = await client.get("/api/v1/users/me")
    assert resp.status_code in (401, 403)


async def test_get_profile_with_invalid_user_token(client):
    from app.security import create_access_token

    token = create_access_token("nonexistent-user-id", "user")
    resp = await client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 40102


async def test_get_profile_deactivated_user(client, auth_headers):
    await client.delete("/api/v1/users/me", headers=auth_headers)
    resp = await client.get("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 401
    assert resp.json()["code"] == 40103


async def test_update_profile_success(client, auth_headers):
    resp = await client.put(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"nickname": "UpdatedUser", "email": "test@example.com"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["nickname"] == "UpdatedUser"
    assert data["email"] == "test@example.com"


async def test_update_profile_partial(client, auth_headers):
    resp = await client.put(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"nickname": "OnlyNickname"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["nickname"] == "OnlyNickname"


async def test_change_password_success(client, auth_headers):
    resp = await client.put(
        "/api/v1/users/me/password",
        headers=auth_headers,
        json={"old_password": "testpass123", "new_password": "newpass456"},
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Password changed successfully"


async def test_change_password_wrong_old(client, auth_headers):
    resp = await client.put(
        "/api/v1/users/me/password",
        headers=auth_headers,
        json={"old_password": "wrongpassword", "new_password": "newpass456"},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 40004


async def test_get_profile_includes_onboarding_completed(client, auth_headers):
    resp = await client.get("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["onboarding_completed"] is False


async def test_get_onboarding_status(client, auth_headers):
    resp = await client.get("/api/v1/users/me/onboarding", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["onboarding_completed"] is False


async def test_complete_onboarding(client, auth_headers):
    resp = await client.put("/api/v1/users/me/onboarding", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["message"] == "Onboarding completed"

    resp2 = await client.get("/api/v1/users/me/onboarding", headers=auth_headers)
    assert resp2.json()["data"]["onboarding_completed"] is True


async def test_complete_onboarding_unauthorized(client):
    resp = await client.put("/api/v1/users/me/onboarding")
    assert resp.status_code in (401, 403)


async def test_deactivate_account(client, auth_headers):
    resp = await client.delete("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["message"] == "Account deactivated"
