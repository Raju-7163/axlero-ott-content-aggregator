import asyncio

from src.core.security import create_access_token
from src.models.user import User
from conftest import TestSessionLocal


def test_invalid_jwt_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_token_with_invalid_subject(client):
    token = create_access_token({"sub": "invalid_user_id"})

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token subject"


def test_token_with_missing_subject(client):
    token = create_access_token({})

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token subject"


def test_token_for_nonexistent_user(client):
    async def create_nonexistent_user_token():
        async with TestSessionLocal() as db:
            result = await db.execute(
                User.__table__.select().where(User.id == 99999)
            )

            assert result.first() is None

        return create_access_token({"sub": "99999"})

    token = asyncio.run(create_nonexistent_user_token())

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "User not found"

def test_get_redis_returns_redis_client():
    import asyncio

    from src.api.dependencies import get_redis
    from src.core.redis import redis_client

    result = asyncio.run(get_redis())

    assert result is redis_client

def test_get_db_provides_database_session():
    import asyncio

    from src.api.dependencies import get_db

    async def check_database_session():
        generator = get_db()

        session = await anext(generator)

        assert session is not None

        await generator.aclose()

    asyncio.run(check_database_session())