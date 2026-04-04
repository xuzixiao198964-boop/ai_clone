async def test_get_will_not_found(client, auth_headers):
    resp = await client.get("/api/v1/ethics/will", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] is None


async def test_create_will(client, auth_headers):
    resp = await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={
            "action": "freeze",
            "trigger_type": "inactivity",
            "trigger_days": 365,
            "is_active": True,
            "legal_notice_accepted": True,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["action"] == "freeze"
    assert data["trigger_type"] == "inactivity"
    assert data["trigger_days"] == 365
    assert data["is_active"] is True
    assert data["legal_notice_accepted"] is True


async def test_update_will(client, auth_headers):
    await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "freeze", "trigger_type": "inactivity"},
    )
    resp = await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "delete", "trigger_type": "manual", "trigger_days": 180},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["action"] == "delete"
    assert data["trigger_type"] == "manual"
    assert data["trigger_days"] == 180


async def test_add_heir(client, auth_headers):
    await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "freeze", "trigger_type": "inactivity"},
    )
    resp = await client.post(
        "/api/v1/ethics/heirs",
        headers=auth_headers,
        json={
            "name": "John",
            "contact": "john@example.com",
            "access_level": "full",
            "priority": 1,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "John"
    assert data["contact"] == "john@example.com"
    assert data["access_level"] == "full"


async def test_list_heirs(client, auth_headers):
    await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "freeze", "trigger_type": "inactivity"},
    )
    await client.post(
        "/api/v1/ethics/heirs",
        headers=auth_headers,
        json={"name": "John", "contact": "john@example.com"},
    )
    resp = await client.get("/api/v1/ethics/heirs", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_update_heir(client, auth_headers):
    await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "freeze", "trigger_type": "inactivity"},
    )
    create_resp = await client.post(
        "/api/v1/ethics/heirs",
        headers=auth_headers,
        json={"name": "John", "contact": "john@example.com"},
    )
    heir_id = create_resp.json()["data"]["id"]

    resp = await client.put(
        f"/api/v1/ethics/heirs/{heir_id}",
        headers=auth_headers,
        json={"name": "John Doe", "access_level": "full"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "John Doe"
    assert resp.json()["data"]["access_level"] == "full"


async def test_remove_heir(client, auth_headers):
    await client.put(
        "/api/v1/ethics/will",
        headers=auth_headers,
        json={"action": "freeze", "trigger_type": "inactivity"},
    )
    create_resp = await client.post(
        "/api/v1/ethics/heirs",
        headers=auth_headers,
        json={"name": "John", "contact": "john@example.com"},
    )
    heir_id = create_resp.json()["data"]["id"]

    resp = await client.delete(
        f"/api/v1/ethics/heirs/{heir_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Heir removed"


async def test_add_heir_without_will(client, auth_headers):
    resp = await client.post(
        "/api/v1/ethics/heirs",
        headers=auth_headers,
        json={"name": "John", "contact": "john@example.com"},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 40007


async def test_remove_heir_not_found(client, auth_headers):
    resp = await client.delete(
        "/api/v1/ethics/heirs/nonexistent-id", headers=auth_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401
