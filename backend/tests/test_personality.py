async def test_submit_personality_test_empty_answers(client, auth_headers):
    resp = await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={"answers": []},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["dimensions"]["openness"] == 0.5
    assert data["dimensions"]["extraversion"] == 0.5


async def test_submit_personality_test(client, auth_headers):
    resp = await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={
            "answers": [
                {"dimension": "openness", "score": 4},
                {"dimension": "extraversion", "score": 3},
            ]
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["dimensions"] is not None
    assert "openness" in data["dimensions"]
    assert data["version"] == 1


async def test_get_personality_profile(client, auth_headers):
    await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={"answers": [{"dimension": "openness", "score": 4}]},
    )
    resp = await client.get("/api/v1/personality/profile", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["dimensions"] is not None


async def test_get_personality_profile_not_found(client, auth_headers):
    resp = await client.get("/api/v1/personality/profile", headers=auth_headers)
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_update_personality_profile(client, auth_headers):
    await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={"answers": [{"dimension": "openness", "score": 4}]},
    )
    resp = await client.put(
        "/api/v1/personality/profile",
        headers=auth_headers,
        json={"core_tags": "creative,thoughtful", "taboos": "politics"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["core_tags"] == "creative,thoughtful"
    assert data["taboos"] == "politics"


async def test_create_scene(client, auth_headers):
    resp = await client.post(
        "/api/v1/personality/scenes",
        headers=auth_headers,
        json={"scene_name": "work", "config": {"tone": "professional"}},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["scene_name"] == "work"
    assert data["config"]["tone"] == "professional"


async def test_list_scenes(client, auth_headers):
    await client.post(
        "/api/v1/personality/scenes",
        headers=auth_headers,
        json={"scene_name": "work", "config": {"tone": "professional"}},
    )
    resp = await client.get("/api/v1/personality/scenes", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_update_scene(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/personality/scenes",
        headers=auth_headers,
        json={"scene_name": "work", "config": {"tone": "professional"}},
    )
    scene_id = create_resp.json()["data"]["id"]
    resp = await client.put(
        f"/api/v1/personality/scenes/{scene_id}",
        headers=auth_headers,
        json={"scene_name": "office"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["scene_name"] == "office"


async def test_delete_scene(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/personality/scenes",
        headers=auth_headers,
        json={"scene_name": "work", "config": {"tone": "professional"}},
    )
    scene_id = create_resp.json()["data"]["id"]
    resp = await client.delete(
        f"/api/v1/personality/scenes/{scene_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Scene deleted"


async def test_update_scene_not_found(client, auth_headers):
    resp = await client.put(
        "/api/v1/personality/scenes/nonexistent-id",
        headers=auth_headers,
        json={"scene_name": "new_name"},
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40402


async def test_delete_scene_not_found(client, auth_headers):
    resp = await client.delete(
        "/api/v1/personality/scenes/nonexistent-id", headers=auth_headers
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40402
