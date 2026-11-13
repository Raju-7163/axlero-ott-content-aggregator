from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.routes.auth import router as auth_router
from src.api.routes.catalog import router as catalog_router
from src.core.redis import close_redis_connection
from fastapi import Depends
from redis.asyncio import Redis

from src.api.dependencies import get_redis

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown.
    """

    yield

    await close_redis_connection()


app = FastAPI(
    title="OTT Content Aggregator API",
    description="An API for discovering movies and TV shows across streaming platforms.",
    version="0.1.0",
    lifespan=lifespan,
)


# Register authentication routes
app.include_router(auth_router)

# Register catalog routes
app.include_router(catalog_router)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "OTT Content Aggregator API is running"
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/redis-health")
async def redis_health(
    redis: Redis = Depends(get_redis),
) -> dict[str, str]:

    try:
        await redis.ping()

        return {
            "status": "healthy",
            "redis": "connected",
        }

    except Exception:
        return {
            "status": "unavailable",
            "redis": "disconnected",
        }