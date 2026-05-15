"""Тесты REST API."""


def test_threats_list(client):
    rv = client.get("/api/v1/threats")
    assert rv.status_code == 200
    data = rv.get_json()
    assert "items" in data
    assert data["total"] >= 1
    assert data["items"][0]["fstec_id"] == "999"


def test_threat_detail(client):
    rv = client.get("/api/v1/threats/1")
    assert rv.status_code == 200
    data = rv.get_json()
    assert data["name"] == "Тестовая угроза"
    assert isinstance(data["measures"], list)


def test_threat_detail_404(client):
    rv = client.get("/api/v1/threats/9999")
    assert rv.status_code == 404


def test_tactics_list(client):
    rv = client.get("/api/v1/tactics")
    assert rv.status_code == 200
    items = rv.get_json()["items"]
    assert len(items) >= 1


def test_measures_list(client):
    rv = client.get("/api/v1/measures")
    assert rv.status_code == 200
    items = rv.get_json()["items"]
    assert len(items) >= 1


def test_stats(client):
    rv = client.get("/api/v1/stats")
    assert rv.status_code == 200
    data = rv.get_json()
    assert "cia" in data
    assert "by_tactic" in data


def test_token_flow(client):
    client.post(
        "/auth/register",
        data={
            "name": "API User",
            "email": "api@test.com",
            "password": "secret123",
            "password_confirm": "secret123",
        },
        follow_redirects=True,
    )
    client.get("/auth/logout", follow_redirects=True)

    rv = client.post(
        "/api/v1/auth/token",
        json={"email": "api@test.com", "password": "secret123"},
    )
    assert rv.status_code == 200
    token = rv.get_json()["token"]
    assert token

    rv = client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
    assert rv.status_code == 200
    assert rv.get_json()["email"] == "api@test.com"


def test_token_invalid(client):
    rv = client.post(
        "/api/v1/auth/token",
        json={"email": "nobody@x.com", "password": "x"},
    )
    assert rv.status_code == 401
