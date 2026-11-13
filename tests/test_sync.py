from sqlalchemy import select, func

from src.models.title import Title
from src.models.genre import Genre
from src.models.platform import Platform

from conftest import TestSessionLocal


def test_sync_endpoint_requires_authentication(client):
    response = client.post("/catalog/sync")

    assert response.status_code == 401


def test_sync_endpoint_accepts_request(client, auth_headers):
    response = client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    assert response.status_code == 202

    data = response.json()

    assert data["status"] == "accepted"
    assert "scheduled successfully" in data["message"]


def test_background_sync_adds_movies(client, auth_headers):
    response = client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    assert response.status_code == 202

    async def check_database():
        async with TestSessionLocal() as db:

            result = await db.execute(
                select(Title).order_by(Title.id)
            )

            titles = result.scalars().all()

            assert len(titles) == 2

            names = {title.name for title in titles}

            assert "The Last Horizon" in names
            assert "City of Echoes" in names

    import asyncio
    asyncio.run(check_database())


def test_background_sync_does_not_create_duplicates(
    client,
    auth_headers,
):
    # First synchronization
    client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    # Second synchronization
    response = client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    assert response.status_code == 202

    async def check_database():
        async with TestSessionLocal() as db:

            result = await db.execute(
                select(func.count()).select_from(Title)
            )

            assert result.scalar_one() == 2

    import asyncio
    asyncio.run(check_database())


def test_background_sync_creates_genres_and_platforms(
    client,
    auth_headers,
):
    client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    async def check_database():
        async with TestSessionLocal() as db:

            genre_result = await db.execute(
                select(func.count()).select_from(Genre)
            )

            platform_result = await db.execute(
                select(func.count()).select_from(Platform)
            )

            assert genre_result.scalar_one() == 4
            assert platform_result.scalar_one() == 2

    import asyncio
    asyncio.run(check_database())


def test_background_sync_invalidates_catalog_cache(
    client,
    auth_headers,
    fake_redis,
):
    import asyncio

    cache_key = "catalog:v1:genre=None:year=None:platform=None"

    # Insert old cached data.
    asyncio.run(
        fake_redis.set(cache_key, "old cached data")
    )

    # Trigger background synchronization.
    response = client.post(
        "/catalog/sync",
        headers=auth_headers,
    )

    assert response.status_code == 202

    # Verify that old cached data was removed.
    cached_data = asyncio.run(
        fake_redis.get(cache_key)
    )

    assert cached_data is None