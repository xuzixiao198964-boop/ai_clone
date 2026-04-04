async def test_create_conversation(client, auth_headers):
    resp = await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Test Chat", "scene": "daily"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["title"] == "Test Chat"
    assert data["scene"] == "daily"
    assert data["is_active"] is True


async def test_list_conversations(client, auth_headers):
    await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Chat 1"},
    )
    await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Chat 2"},
    )
    resp = await client.get("/api/v1/conversations/", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 2


async def test_send_message(client, auth_headers):
    conv_resp = await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Test Chat"},
    )
    conv_id = conv_resp.json()["data"]["id"]

    resp = await client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        headers=auth_headers,
        json={"content": "Hello AI!"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["role"] == "assistant"
    assert data["content"] == "This is a mock response from the AI clone."


async def test_get_messages(client, auth_headers):
    conv_resp = await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Test Chat"},
    )
    conv_id = conv_resp.json()["data"]["id"]

    await client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        headers=auth_headers,
        json={"content": "Hello!"},
    )

    resp = await client.get(
        f"/api/v1/conversations/{conv_id}/messages", headers=auth_headers
    )
    assert resp.status_code == 200
    messages = resp.json()["data"]
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


async def test_send_message_to_nonexistent_conversation(client, auth_headers):
    resp = await client.post(
        "/api/v1/conversations/fake-conv-id/messages",
        headers=auth_headers,
        json={"content": "Hello!"},
    )
    assert resp.status_code == 404
    assert resp.json()["code"] == 40403


async def test_send_message_with_personality(client, auth_headers):
    await client.post(
        "/api/v1/personality/test",
        headers=auth_headers,
        json={
            "answers": [
                {"dimension": "openness", "score": 4},
                {"dimension": "extraversion", "score": 3},
            ]
        },
    )
    await client.put(
        "/api/v1/personality/profile",
        headers=auth_headers,
        json={"core_tags": "creative", "taboos": "violence"},
    )

    conv_resp = await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Personality Chat"},
    )
    conv_id = conv_resp.json()["data"]["id"]

    resp = await client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        headers=auth_headers,
        json={"content": "Tell me about yourself"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["role"] == "assistant"


async def test_get_messages_empty(client, auth_headers):
    conv_resp = await client.post(
        "/api/v1/conversations/",
        headers=auth_headers,
        json={"title": "Empty Chat"},
    )
    conv_id = conv_resp.json()["data"]["id"]

    resp = await client.get(
        f"/api/v1/conversations/{conv_id}/messages", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["data"] == []
