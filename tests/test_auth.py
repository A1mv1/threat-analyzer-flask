"""Тесты регистрации/логина."""


def test_register_and_login(client):
    rv = client.post(
        "/auth/register",
        data={
            "name": "Иван Тестов",
            "email": "ivan@test.com",
            "password": "secret123",
            "password_confirm": "secret123",
        },
        follow_redirects=True,
    )
    assert rv.status_code == 200
    assert "Регистрация прошла успешно".encode("utf-8") in rv.data or "Иван Тестов".encode("utf-8") in rv.data

    client.get("/auth/logout", follow_redirects=True)

    rv = client.post(
        "/auth/login",
        data={"email": "ivan@test.com", "password": "secret123"},
        follow_redirects=True,
    )
    assert rv.status_code == 200
    assert "Добро пожаловать".encode("utf-8") in rv.data


def test_login_wrong_password(client):
    rv = client.post(
        "/auth/login",
        data={"email": "no@no.com", "password": "wrong"},
        follow_redirects=True,
    )
    assert rv.status_code == 200
    assert "Неверный email или пароль".encode("utf-8") in rv.data
