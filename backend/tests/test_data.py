async def test_upload_file(client, auth_headers):
    resp = await client.post(
        "/api/v1/data/upload",
        headers=auth_headers,
        files={"file": ("test.txt", b"Hello World Content", "text/plain")},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["file_name"] == "test.txt"
    assert data["file_type"] == "text/plain"
    assert data["file_size"] == len(b"Hello World Content")
    assert data["status"] == "pending"


async def test_list_imports(client, auth_headers):
    await client.post(
        "/api/v1/data/upload",
        headers=auth_headers,
        files={"file": ("data.csv", b"a,b,c\n1,2,3", "text/csv")},
    )
    resp = await client.get("/api/v1/data/imports", headers=auth_headers)
    assert resp.status_code == 200
    imports = resp.json()["data"]
    assert len(imports) == 1
    assert imports[0]["file_name"] == "data.csv"


async def test_list_imports_empty(client, auth_headers):
    resp = await client.get("/api/v1/data/imports", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == []
