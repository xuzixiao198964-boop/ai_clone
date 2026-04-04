async def test_create_memory(client, auth_headers):
    resp = await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={
            "memory_type": "episodic",
            "content": "Had lunch with friends",
            "importance": 4,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["memory_type"] == "episodic"
    assert data["content"] == "Had lunch with friends"
    assert data["importance"] == 4
    assert data["source"] == "manual"
    assert data["is_private"] is False


async def test_list_memories(client, auth_headers):
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Memory 1"},
    )
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "semantic", "content": "Memory 2"},
    )
    resp = await client.get("/api/v1/memories/", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 2


async def test_get_memory(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Specific memory"},
    )
    memory_id = create_resp.json()["data"]["id"]

    resp = await client.get(f"/api/v1/memories/{memory_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["content"] == "Specific memory"


async def test_get_memory_not_found(client, auth_headers):
    resp = await client.get("/api/v1/memories/nonexistent-id", headers=auth_headers)
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_update_memory(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Original content"},
    )
    memory_id = create_resp.json()["data"]["id"]

    resp = await client.put(
        f"/api/v1/memories/{memory_id}",
        headers=auth_headers,
        json={"content": "Updated content", "importance": 5},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["content"] == "Updated content"
    assert data["importance"] == 5


async def test_delete_memory(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "To be deleted"},
    )
    memory_id = create_resp.json()["data"]["id"]

    resp = await client.delete(f"/api/v1/memories/{memory_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["message"] == "Memory deleted"

    verify = await client.get(f"/api/v1/memories/{memory_id}", headers=auth_headers)
    assert verify.status_code == 404


async def test_search_memories(client, auth_headers):
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Went to the beach yesterday"},
    )
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Had dinner at home"},
    )

    resp = await client.post(
        "/api/v1/memories/search",
        headers=auth_headers,
        json={"query": "beach"},
    )
    assert resp.status_code == 200
    results = resp.json()["data"]
    assert len(results) == 1
    assert "beach" in results[0]["content"]


async def test_search_memories_with_type_filter(client, auth_headers):
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "episodic", "content": "Beach trip"},
    )
    await client.post(
        "/api/v1/memories/",
        headers=auth_headers,
        json={"memory_type": "semantic", "content": "Beach facts"},
    )

    resp = await client.post(
        "/api/v1/memories/search",
        headers=auth_headers,
        json={"query": "Beach", "memory_type": "semantic"},
    )
    assert resp.status_code == 200
    results = resp.json()["data"]
    assert len(results) == 1
    assert results[0]["memory_type"] == "semantic"


async def test_search_memories_no_results(client, auth_headers):
    resp = await client.post(
        "/api/v1/memories/search",
        headers=auth_headers,
        json={"query": "nonexistent-xyz-content"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"] == []
