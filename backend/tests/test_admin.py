async def test_list_users_as_admin(client, admin_headers):
    resp = await client.get("/api/v1/admin/users", headers=admin_headers)
    assert resp.status_code == 200
    users = resp.json()["data"]
    assert isinstance(users, list)
    assert len(users) >= 1


async def test_list_users_as_regular_user(client, auth_headers):
    resp = await client.get("/api/v1/admin/users", headers=auth_headers)
    assert resp.status_code == 403
    assert resp.json()["code"] == 40301


async def test_get_user_detail(client, admin_headers, auth_headers):
    list_resp = await client.get("/api/v1/admin/users", headers=admin_headers)
    users = list_resp.json()["data"]
    target = [u for u in users if u["role"] == "user"][0]

    resp = await client.get(
        f"/api/v1/admin/users/{target['id']}", headers=admin_headers
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == target["id"]
    assert resp.json()["data"]["role"] == "user"


async def test_toggle_user_status(client, admin_headers, auth_headers):
    list_resp = await client.get("/api/v1/admin/users", headers=admin_headers)
    users = list_resp.json()["data"]
    target = [u for u in users if u["role"] == "user"][0]

    resp = await client.put(
        f"/api/v1/admin/users/{target['id']}/status",
        headers=admin_headers,
        json={"status": "suspended"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "suspended"


async def test_create_api_key(client, admin_headers):
    resp = await client.post(
        "/api/v1/admin/api-keys",
        headers=admin_headers,
        json={"name": "Test Key", "permissions": {"read": True}},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "Test Key"
    assert "raw_key" in data
    assert data["is_active"] is True


async def test_list_api_keys(client, admin_headers):
    await client.post(
        "/api/v1/admin/api-keys",
        headers=admin_headers,
        json={"name": "Key 1"},
    )
    resp = await client.get("/api/v1/admin/api-keys", headers=admin_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_revoke_api_key(client, admin_headers):
    create_resp = await client.post(
        "/api/v1/admin/api-keys",
        headers=admin_headers,
        json={"name": "To Revoke"},
    )
    key_id = create_resp.json()["data"]["id"]

    resp = await client.delete(
        f"/api/v1/admin/api-keys/{key_id}", headers=admin_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "API key revoked"


async def test_get_user_detail_not_found(client, admin_headers):
    resp = await client.get(
        "/api/v1/admin/users/nonexistent-user-id", headers=admin_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_revoke_api_key_not_found(client, admin_headers):
    resp = await client.delete(
        "/api/v1/admin/api-keys/nonexistent-key-id", headers=admin_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_list_audit_logs(client, admin_headers, auth_headers):
    list_resp = await client.get("/api/v1/admin/users", headers=admin_headers)
    users = list_resp.json()["data"]
    target = [u for u in users if u["role"] == "user"][0]
    await client.put(
        f"/api/v1/admin/users/{target['id']}/status",
        headers=admin_headers,
        json={"status": "suspended"},
    )

    resp = await client.get("/api/v1/admin/audit-logs", headers=admin_headers)
    assert resp.status_code == 200
    logs = resp.json()["data"]
    assert isinstance(logs, list)
    assert len(logs) >= 1
    assert logs[0]["action"] == "toggle_user_status"


# ── Settings endpoints ──────────────────────────────────────────────


async def test_list_settings_requires_admin(client, auth_headers):
    resp = await client.get("/api/v1/admin/settings", headers=auth_headers)
    assert resp.status_code == 403
    assert resp.json()["code"] == 40301


async def test_list_settings_success(client, admin_headers, db_session):
    from app.services.config import ConfigService, DEFAULT_CONFIGS

    await ConfigService.seed_defaults(db_session)
    resp = await client.get("/api/v1/admin/settings", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == len(DEFAULT_CONFIGS)


async def test_list_settings_filter_by_category(client, admin_headers, db_session):
    from app.services.config import ConfigService, DEFAULT_CONFIGS

    await ConfigService.seed_defaults(db_session)
    resp = await client.get(
        "/api/v1/admin/settings?category=llm", headers=admin_headers
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    expected = [d for d in DEFAULT_CONFIGS if d["category"] == "llm"]
    assert len(data) == len(expected)
    assert all(item["category"] == "llm" for item in data)


async def test_list_settings_masks_secrets(client, admin_headers, db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    await ConfigService.batch_update(
        db_session, [{"key": "llm.api_key", "value": "sk-test-secret-key-12345"}]
    )
    resp = await client.get("/api/v1/admin/settings", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    secret_items = [d for d in data if d["is_secret"] and d["value"]]
    for item in secret_items:
        assert item["value"].startswith("••••••")
        assert "sk-test-secret-key-12345" not in item["value"]


async def test_update_settings_success(client, admin_headers, db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    resp = await client.put(
        "/api/v1/admin/settings",
        headers=admin_headers,
        json={"items": [{"key": "llm.provider", "value": "openai"}]},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 1
    assert data[0]["key"] == "llm.provider"
    assert data[0]["value"] == "openai"


async def test_update_settings_masks_secret_in_response(client, admin_headers, db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    resp = await client.put(
        "/api/v1/admin/settings",
        headers=admin_headers,
        json={"items": [{"key": "llm.api_key", "value": "sk-abc123456789"}]},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 1
    assert data[0]["key"] == "llm.api_key"
    assert data[0]["value"].startswith("••••••")
    assert "sk-abc123456789" not in data[0]["value"]
    assert data[0]["value"].endswith("6789")


async def test_update_settings_masks_short_secret(client, admin_headers, db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    resp = await client.put(
        "/api/v1/admin/settings",
        headers=admin_headers,
        json={"items": [{"key": "llm.api_key", "value": "abc"}]},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data[0]["value"] == "••••••"


async def test_update_settings_creates_audit_log(client, admin_headers, db_session):
    from app.services.config import ConfigService

    await ConfigService.seed_defaults(db_session)
    await client.put(
        "/api/v1/admin/settings",
        headers=admin_headers,
        json={"items": [{"key": "llm.model", "value": "gpt-4o"}]},
    )
    resp = await client.get("/api/v1/admin/audit-logs", headers=admin_headers)
    assert resp.status_code == 200
    logs = resp.json()["data"]
    setting_logs = [lg for lg in logs if lg["action"] == "update_system_settings"]
    assert len(setting_logs) >= 1
