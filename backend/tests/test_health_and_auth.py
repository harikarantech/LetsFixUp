def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"


def test_register_and_login_flow(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ananya Raman",
            "email": "ananya@example.in",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    tokens = reg.json()
    assert "access_token" in tokens
    assert tokens["user"]["email"] == "ananya@example.in"

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["full_name"] == "Ananya Raman"
