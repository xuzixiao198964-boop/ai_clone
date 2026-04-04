async def test_analyze_text_positive(client, auth_headers):
    resp = await client.post(
        "/api/v1/emotions/analyze",
        headers=auth_headers,
        json={"text": "I am so happy and excited about this wonderful day!"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["emotion_type"] == "positive"
    assert data["intensity"] > 0
    assert data["confidence"] > 0


async def test_analyze_text_negative(client, auth_headers):
    resp = await client.post(
        "/api/v1/emotions/analyze",
        headers=auth_headers,
        json={"text": "I feel so sad and depressed today, everything is terrible"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["emotion_type"] == "negative"
    assert data["intensity"] > 0


async def test_analyze_text_neutral(client, auth_headers):
    resp = await client.post(
        "/api/v1/emotions/analyze",
        headers=auth_headers,
        json={"text": "The weather is cloudy today"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["emotion_type"] == "neutral"
    assert data["intensity"] == 0.3
    assert data["confidence"] == 0.5


async def test_get_emotion_trend(client, auth_headers):
    await client.post(
        "/api/v1/emotions/analyze",
        headers=auth_headers,
        json={"text": "I am happy!"},
    )
    resp = await client.get("/api/v1/emotions/trend?days=7", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["period"] == "7d"
    assert len(data["records"]) >= 1


async def test_list_emotion_records(client, auth_headers):
    await client.post(
        "/api/v1/emotions/analyze",
        headers=auth_headers,
        json={"text": "I am excited and joyful!"},
    )
    resp = await client.get("/api/v1/emotions/records", headers=auth_headers)
    assert resp.status_code == 200
    records = resp.json()["data"]
    assert len(records) >= 1
    assert records[0]["emotion_type"] == "positive"
