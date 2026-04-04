async def test_create_rule(client, auth_headers):
    resp = await client.post(
        "/api/v1/proactive/rules",
        headers=auth_headers,
        json={
            "rule_type": "greeting",
            "config": {"time": "09:00", "message": "Good morning!"},
            "is_active": True,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["rule_type"] == "greeting"
    assert data["is_active"] is True
    assert data["config"]["time"] == "09:00"


async def test_list_rules(client, auth_headers):
    await client.post(
        "/api/v1/proactive/rules",
        headers=auth_headers,
        json={"rule_type": "greeting", "config": {"time": "09:00"}},
    )
    resp = await client.get("/api/v1/proactive/rules", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_update_rule(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/proactive/rules",
        headers=auth_headers,
        json={"rule_type": "greeting", "config": {"time": "09:00"}},
    )
    rule_id = create_resp.json()["data"]["id"]

    resp = await client.put(
        f"/api/v1/proactive/rules/{rule_id}",
        headers=auth_headers,
        json={"rule_type": "reminder", "config": {"time": "18:00"}},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["rule_type"] == "reminder"


async def test_delete_rule(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/proactive/rules",
        headers=auth_headers,
        json={"rule_type": "greeting", "config": {"time": "09:00"}},
    )
    rule_id = create_resp.json()["data"]["id"]

    resp = await client.delete(
        f"/api/v1/proactive/rules/{rule_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Rule deleted"


async def test_delete_rule_not_found(client, auth_headers):
    resp = await client.delete(
        "/api/v1/proactive/rules/nonexistent-id", headers=auth_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_update_rule_not_found(client, auth_headers):
    resp = await client.put(
        "/api/v1/proactive/rules/nonexistent-id",
        headers=auth_headers,
        json={"rule_type": "test", "config": {}},
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_list_messages(client, auth_headers):
    resp = await client.get("/api/v1/proactive/messages", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == []
