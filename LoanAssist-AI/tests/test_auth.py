def test_login_profile(api, headers):
    profile = api.get("/api/auth/me", headers=headers()).json()
    assert profile == {"id": "C-001", "name": "Asha Demo", "email": "asha@example.test"}
    assert api.post("/api/auth/login", json={"email": profile["email"], "password": "wrong"}).status_code == 401


def test_docs_and_health(api):
    assert api.get("/health").json() == {"status": "ok"}
    assert api.get("/docs").status_code == 200
    assert "/api/chat" in api.get("/openapi.json").json()["paths"]
