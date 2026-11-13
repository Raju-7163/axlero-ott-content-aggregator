import asyncio
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from fastapi.testclient import TestClient

from src.core.security import create_access_token, hash_password

load_dotenv()

from src.api.dependencies import get_db, get_redis
from src.main import app
from src.models import Genre, Platform, Title, User
from src.models.base import Base

import fakeredis.aioredis
from src.services import sync_service

# Get the test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not configured")


# Safety check: never allow tests to use the production database
database_name = make_url(TEST_DATABASE_URL).database

if database_name != "ott_content_test_db":
    raise RuntimeError(
        "Tests must use ott_content_test_db. "
        f"Found database: {database_name}"
    )


# Create a separate database engine for testing
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    expire_on_commit=False,
)


# Create tables before each test
async def create_test_tables():
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


# Remove tables after each test
async def drop_test_tables():
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()


@pytest.fixture
def test_db():
    asyncio.run(create_test_tables())

    yield

    asyncio.run(drop_test_tables())


@pytest.fixture
def client(test_db, fake_redis):
    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    async def override_get_redis():
        return fake_redis

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)
    app.dependency_overrides.pop(get_redis, None)


@pytest.fixture
def auth_headers(client):
    async def create_test_user():
        async with TestSessionLocal() as session:
            user = User(
                email="test@example.com",
                hashed_password=hash_password("TestPassword123"),
            )

            session.add(user)
            await session.commit()
            await session.refresh(user)

            token = create_access_token({"sub": str(user.id)})

            return {"Authorization": f"Bearer {token}"}

    return asyncio.run(create_test_user())


@pytest.fixture
def catalog_data(test_db):
    """
    Insert sample genres, platforms, and titles
    for advanced catalog filtering tests.
    """

    async def create_sample_data():
        async with TestSessionLocal() as session:

            # Create genres
            action = Genre(name="Action")
            drama = Genre(name="Drama")
            comedy = Genre(name="Comedy")

            # Create platforms
            netflix = Platform(name="Netflix")
            prime = Platform(name="Prime Video")
            disney = Platform(name="Disney+")

            session.add_all([
                action,
                drama,
                comedy,
                netflix,
                prime,
                disney,
            ])

            await session.flush()

            # Create titles with relationships
            titles = [
                Title(
                    name="Action Movie",
                    description="An action movie.",
                    release_year=2024,
                    content_type="movie",
                    genres=[action, drama],
                    platforms=[netflix, prime],
                ),
                Title(
                    name="Comedy Show",
                    description="A comedy show.",
                    release_year=2023,
                    content_type="show",
                    genres=[comedy],
                    platforms=[netflix],
                ),
                Title(
                    name="Drama Movie",
                    description="A drama movie.",
                    release_year=2024,
                    content_type="movie",
                    genres=[drama],
                    platforms=[disney],
                ),
            ]

            session.add_all(titles)

            await session.commit()

    asyncio.run(create_sample_data())

    return {
        "action_movie": "Action Movie",
        "comedy_show": "Comedy Show",
        "drama_movie": "Drama Movie",
    }

@pytest.fixture
def fake_redis():
    redis = fakeredis.aioredis.FakeRedis(
        decode_responses=True,
    )

    yield redis

    asyncio.run(redis.aclose())


@pytest.fixture(autouse=True)
def override_background_database(monkeypatch):
    """
    Make background tasks use the test database.
    """

    monkeypatch.setattr(
        sync_service,
        "AsyncSessionLocal",
        TestSessionLocal,
    )