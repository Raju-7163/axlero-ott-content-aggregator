def create_test_title(client, auth_headers):
    response = client.post(
        "/catalog",
        headers=auth_headers,
        json={
            "name": "Inception",
            "description": "A science fiction thriller.",
            "release_year": 2010,
            "content_type": "movie",
            "genre_ids": [],
            "platform_ids": [],
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_get_all_titles(client):
    response = client.get("/catalog")

    assert response.status_code == 200
    assert response.json() == []


def test_create_title_without_auth(client):
    response = client.post(
        "/catalog",
        json={
            "name": "Inception",
            "release_year": 2010,
            "content_type": "movie",
        },
    )

    assert response.status_code == 401


def test_create_title_with_auth(client, auth_headers):
    response = client.post(
        "/catalog",
        headers=auth_headers,
        json={
            "name": "Inception",
            "description": "A science fiction thriller.",
            "release_year": 2010,
            "content_type": "movie",
            "genre_ids": [],
            "platform_ids": [],
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Inception"


def test_get_title_by_id(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.get(f"/catalog/{title_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Inception"


def test_get_missing_title(client):
    response = client.get("/catalog/99999")

    assert response.status_code == 404


def test_update_title(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.put(
        f"/catalog/{title_id}",
        headers=auth_headers,
        json={"description": "Updated description."},
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated description."


def test_update_missing_title(client, auth_headers):
    response = client.put(
        "/catalog/99999",
        headers=auth_headers,
        json={"description": "Updated description."},
    )

    assert response.status_code == 404


def test_delete_title(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.delete(
        f"/catalog/{title_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    get_response = client.get(f"/catalog/{title_id}")

    assert get_response.status_code == 404


def test_update_title_without_auth(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.put(
        f"/catalog/{title_id}",
        json={"description": "Unauthorized update."},
    )

    assert response.status_code == 401


def test_delete_title_without_auth(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.delete(f"/catalog/{title_id}")

    assert response.status_code == 401


def test_create_title_with_invalid_genre_id(client, auth_headers):
    response = client.post(
        "/catalog",
        headers=auth_headers,
        json={
            "name": "Inception",
            "content_type": "movie",
            "genre_ids": [99999],
            "platform_ids": [],
        },
    )

    assert response.status_code == 400


def test_create_title_with_invalid_platform_id(client, auth_headers):
    response = client.post(
        "/catalog",
        headers=auth_headers,
        json={
            "name": "Inception",
            "content_type": "movie",
            "genre_ids": [],
            "platform_ids": [99999],
        },
    )

    assert response.status_code == 400


def test_update_title_with_invalid_genre_id(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.put(
        f"/catalog/{title_id}",
        headers=auth_headers,
        json={"genre_ids": [99999]},
    )

    assert response.status_code == 400


def test_update_title_with_invalid_platform_id(client, auth_headers):
    title_id = create_test_title(client, auth_headers)

    response = client.put(
        f"/catalog/{title_id}",
        headers=auth_headers,
        json={"platform_ids": [99999]},
    )

    assert response.status_code == 400