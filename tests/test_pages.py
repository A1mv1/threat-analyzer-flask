"""Smoke-тесты ключевых страниц."""


def test_index_ok(client):
    rv = client.get("/")
    assert rv.status_code == 200
    assert "Threat Analyzer".encode() in rv.data


def test_threats_list_ok(client):
    rv = client.get("/threats/")
    assert rv.status_code == 200
    assert "Тестовая угроза".encode("utf-8") in rv.data


def test_threat_detail_ok(client):
    rv = client.get("/threats/1")
    assert rv.status_code == 200
    assert "Тестовая угроза".encode("utf-8") in rv.data


def test_measures_ok(client):
    rv = client.get("/measures/")
    assert rv.status_code == 200
    assert b"\xd0\x98\xd0\x90\xd0\xa4.1" in rv.data  # "ИАФ.1" в utf-8


def test_tactics_ok(client):
    rv = client.get("/tactics/")
    assert rv.status_code == 200


def test_analytics_ok(client):
    rv = client.get("/analytics/")
    assert rv.status_code == 200


def test_export_csv(client):
    rv = client.get("/threats/export.csv")
    assert rv.status_code == 200
    assert "text/csv" in rv.headers["Content-Type"]


def test_export_json(client):
    rv = client.get("/threats/export.json")
    assert rv.status_code == 200
    assert "application/json" in rv.headers["Content-Type"]
