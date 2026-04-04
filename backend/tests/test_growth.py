from datetime import datetime, timedelta


async def test_create_snapshot(client, auth_headers):
    resp = await client.post(
        "/api/v1/growth/snapshots",
        headers=auth_headers,
        json={"label": "Week 1"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["label"] == "Week 1"
    assert data["memory_count"] == 0
    assert data["knowledge_count"] == 0


async def test_list_snapshots(client, auth_headers):
    await client.post(
        "/api/v1/growth/snapshots",
        headers=auth_headers,
        json={"label": "S1"},
    )
    await client.post(
        "/api/v1/growth/snapshots",
        headers=auth_headers,
        json={"label": "S2"},
    )
    resp = await client.get("/api/v1/growth/snapshots", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 2


async def test_create_capsule(client, auth_headers):
    unlock = (datetime.utcnow() + timedelta(days=30)).isoformat()
    resp = await client.post(
        "/api/v1/growth/capsules",
        headers=auth_headers,
        json={
            "content": "Future message to myself",
            "capsule_type": "self",
            "unlock_date": unlock,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["content"] == "Future message to myself"
    assert data["capsule_type"] == "self"
    assert data["is_unlocked"] is False


async def test_list_capsules(client, auth_headers):
    unlock = (datetime.utcnow() + timedelta(days=30)).isoformat()
    await client.post(
        "/api/v1/growth/capsules",
        headers=auth_headers,
        json={"content": "Capsule 1", "unlock_date": unlock},
    )
    resp = await client.get("/api/v1/growth/capsules", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_unlock_capsule_success(client, auth_headers):
    unlock = (datetime.utcnow() - timedelta(days=1)).isoformat()
    create_resp = await client.post(
        "/api/v1/growth/capsules",
        headers=auth_headers,
        json={"content": "Past capsule", "unlock_date": unlock},
    )
    capsule_id = create_resp.json()["data"]["id"]

    resp = await client.post(
        f"/api/v1/growth/capsules/{capsule_id}/unlock", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["is_unlocked"] is True


async def test_unlock_capsule_too_early(client, auth_headers):
    unlock = (datetime.utcnow() + timedelta(days=30)).isoformat()
    create_resp = await client.post(
        "/api/v1/growth/capsules",
        headers=auth_headers,
        json={"content": "Future capsule", "unlock_date": unlock},
    )
    capsule_id = create_resp.json()["data"]["id"]

    resp = await client.post(
        f"/api/v1/growth/capsules/{capsule_id}/unlock", headers=auth_headers
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 40006


async def test_unlock_capsule_not_found(client, auth_headers):
    resp = await client.post(
        "/api/v1/growth/capsules/nonexistent-id/unlock", headers=auth_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_unlock_capsule_already_unlocked(client, auth_headers):
    unlock = (datetime.utcnow() - timedelta(days=1)).isoformat()
    create_resp = await client.post(
        "/api/v1/growth/capsules",
        headers=auth_headers,
        json={"content": "Past capsule", "unlock_date": unlock},
    )
    capsule_id = create_resp.json()["data"]["id"]

    await client.post(
        f"/api/v1/growth/capsules/{capsule_id}/unlock", headers=auth_headers
    )
    resp = await client.post(
        f"/api/v1/growth/capsules/{capsule_id}/unlock", headers=auth_headers
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 40005


async def test_get_archive(client, auth_headers):
    # Submit personality test and create two snapshots to cover change-tracking
    await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={"answers": [{"dimension": "openness", "score": 3}]},
    )
    await client.post(
        "/api/v1/growth/snapshots",
        headers=auth_headers,
        json={"label": "Snapshot A"},
    )

    await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={"answers": [{"dimension": "openness", "score": 5}]},
    )
    await client.post(
        "/api/v1/growth/snapshots",
        headers=auth_headers,
        json={"label": "Snapshot B"},
    )

    resp = await client.get("/api/v1/growth/archive", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "snapshots" in data
    assert "personality_changes" in data
    assert len(data["snapshots"]) == 2
