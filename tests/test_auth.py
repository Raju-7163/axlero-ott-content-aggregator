# --------------------------------------------------
# User Registration Tests
# --------------------------------------------------

def test_register_user_success(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "Password123",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newuser@example.com"
    assert "id" in response.json()


def test_register_duplicate_email(client, auth_headers):
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "password": "Password123",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_register_with_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "Password123",
        },
    )

    assert response.status_code == 422


def test_register_with_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "short@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# User Login Tests
# --------------------------------------------------

def test_login_success(client, auth_headers):
    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_with_wrong_password(client, auth_headers):
    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_with_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "Password123",
        },
    )

    assert response.status_code == 401


# --------------------------------------------------
# User Profile Tests
# --------------------------------------------------

def test_get_my_profile(client, auth_headers):
    response = client.get(
        "/auth/me",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_get_my_profile_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401