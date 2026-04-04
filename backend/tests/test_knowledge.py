# ── Persons ────────────────────────────────────────────────────────────


async def test_create_person(client, auth_headers):
    resp = await client.post(
        "/api/v1/knowledge/persons",
        headers=auth_headers,
        json={
            "name": "Alice",
            "relation_type": "friend",
            "closeness": 4,
            "description": "College friend",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "Alice"
    assert data["relation_type"] == "friend"
    assert data["closeness"] == 4


async def test_list_persons(client, auth_headers):
    await client.post(
        "/api/v1/knowledge/persons",
        headers=auth_headers,
        json={"name": "Alice", "relation_type": "friend"},
    )
    resp = await client.get("/api/v1/knowledge/persons", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_get_person(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/persons",
        headers=auth_headers,
        json={"name": "Alice", "relation_type": "friend"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.get(f"/api/v1/knowledge/persons/{pid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "Alice"


async def test_get_person_not_found(client, auth_headers):
    resp = await client.get("/api/v1/knowledge/persons/fake-id", headers=auth_headers)
    assert resp.status_code == 404
    assert resp.json()["code"] == 40401


async def test_update_person(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/persons",
        headers=auth_headers,
        json={"name": "Alice", "relation_type": "friend"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.put(
        f"/api/v1/knowledge/persons/{pid}",
        headers=auth_headers,
        json={"closeness": 5, "description": "Best friend"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["closeness"] == 5
    assert resp.json()["data"]["description"] == "Best friend"


async def test_delete_person(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/persons",
        headers=auth_headers,
        json={"name": "Alice", "relation_type": "friend"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.delete(
        f"/api/v1/knowledge/persons/{pid}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Person deleted"


# ── Events ─────────────────────────────────────────────────────────────


async def test_create_event(client, auth_headers):
    resp = await client.post(
        "/api/v1/knowledge/events",
        headers=auth_headers,
        json={
            "title": "Graduation",
            "event_date": "2024-06-15",
            "category": "education",
            "description": "University graduation",
            "significance": 5,
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["title"] == "Graduation"
    assert data["category"] == "education"
    assert data["significance"] == 5


async def test_list_events(client, auth_headers):
    await client.post(
        "/api/v1/knowledge/events",
        headers=auth_headers,
        json={"title": "Event 1", "category": "life"},
    )
    resp = await client.get("/api/v1/knowledge/events", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_get_event(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/events",
        headers=auth_headers,
        json={"title": "Graduation", "category": "education"},
    )
    eid = create_resp.json()["data"]["id"]
    resp = await client.get(f"/api/v1/knowledge/events/{eid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "Graduation"


async def test_get_event_not_found(client, auth_headers):
    resp = await client.get("/api/v1/knowledge/events/fake-id", headers=auth_headers)
    assert resp.status_code == 404


async def test_update_event(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/events",
        headers=auth_headers,
        json={"title": "Graduation", "category": "education"},
    )
    eid = create_resp.json()["data"]["id"]
    resp = await client.put(
        f"/api/v1/knowledge/events/{eid}",
        headers=auth_headers,
        json={"title": "College Graduation", "significance": 5},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "College Graduation"


async def test_delete_event(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/events",
        headers=auth_headers,
        json={"title": "Temp Event", "category": "temp"},
    )
    eid = create_resp.json()["data"]["id"]
    resp = await client.delete(
        f"/api/v1/knowledge/events/{eid}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Event deleted"


# ── Preferences ────────────────────────────────────────────────────────


async def test_create_preference(client, auth_headers):
    resp = await client.post(
        "/api/v1/knowledge/preferences",
        headers=auth_headers,
        json={
            "category": "food",
            "item": "Sushi",
            "attitude": "like",
            "reason": "Fresh and delicious",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["category"] == "food"
    assert data["item"] == "Sushi"
    assert data["attitude"] == "like"


async def test_list_preferences(client, auth_headers):
    await client.post(
        "/api/v1/knowledge/preferences",
        headers=auth_headers,
        json={"category": "food", "item": "Sushi", "attitude": "like"},
    )
    resp = await client.get("/api/v1/knowledge/preferences", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_get_preference(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/preferences",
        headers=auth_headers,
        json={"category": "food", "item": "Sushi", "attitude": "like"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.get(
        f"/api/v1/knowledge/preferences/{pid}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["item"] == "Sushi"


async def test_get_preference_not_found(client, auth_headers):
    resp = await client.get(
        "/api/v1/knowledge/preferences/fake-id", headers=auth_headers
    )
    assert resp.status_code == 404


async def test_update_preference(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/preferences",
        headers=auth_headers,
        json={"category": "food", "item": "Sushi", "attitude": "like"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.put(
        f"/api/v1/knowledge/preferences/{pid}",
        headers=auth_headers,
        json={"attitude": "love", "reason": "My absolute favorite"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["attitude"] == "love"


async def test_delete_preference(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/preferences",
        headers=auth_headers,
        json={"category": "food", "item": "Temp", "attitude": "neutral"},
    )
    pid = create_resp.json()["data"]["id"]
    resp = await client.delete(
        f"/api/v1/knowledge/preferences/{pid}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Preference deleted"


# ── Opinions ───────────────────────────────────────────────────────────


async def test_create_opinion(client, auth_headers):
    resp = await client.post(
        "/api/v1/knowledge/opinions",
        headers=auth_headers,
        json={
            "topic": "Remote Work",
            "domain": "career",
            "stance": "Strongly support",
            "arguments": "Better work-life balance",
            "sensitivity": "public",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["topic"] == "Remote Work"
    assert data["stance"] == "Strongly support"


async def test_list_opinions(client, auth_headers):
    await client.post(
        "/api/v1/knowledge/opinions",
        headers=auth_headers,
        json={"topic": "AI Ethics", "stance": "Important"},
    )
    resp = await client.get("/api/v1/knowledge/opinions", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_get_opinion(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/opinions",
        headers=auth_headers,
        json={"topic": "Climate", "stance": "Urgent action needed"},
    )
    oid = create_resp.json()["data"]["id"]
    resp = await client.get(f"/api/v1/knowledge/opinions/{oid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["topic"] == "Climate"


async def test_get_opinion_not_found(client, auth_headers):
    resp = await client.get(
        "/api/v1/knowledge/opinions/fake-id", headers=auth_headers
    )
    assert resp.status_code == 404


async def test_update_opinion(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/opinions",
        headers=auth_headers,
        json={"topic": "AI Ethics", "stance": "Important"},
    )
    oid = create_resp.json()["data"]["id"]
    resp = await client.put(
        f"/api/v1/knowledge/opinions/{oid}",
        headers=auth_headers,
        json={"stance": "Critical", "arguments": "Must be regulated"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["stance"] == "Critical"


async def test_delete_opinion(client, auth_headers):
    create_resp = await client.post(
        "/api/v1/knowledge/opinions",
        headers=auth_headers,
        json={"topic": "Temp Topic", "stance": "No opinion"},
    )
    oid = create_resp.json()["data"]["id"]
    resp = await client.delete(
        f"/api/v1/knowledge/opinions/{oid}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Opinion deleted"
