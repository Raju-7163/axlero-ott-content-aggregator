import logging

from pydantic import TypeAdapter, ValidationError
from redis.asyncio import Redis
from redis.exceptions import RedisError

from src.schemas.title import TitleResponse


logger = logging.getLogger(__name__)

CACHE_TTL_SECONDS = 300

title_list_adapter = TypeAdapter(list[TitleResponse])


def generate_catalog_cache_key(
    genre: str | None = None,
    release_year: int | None = None,
    platform: str | None = None,
) -> str:
    """
    Generate a unique Redis key for catalog filters.
    """

    normalized_genre = genre.lower() if genre else None
    normalized_platform = platform.lower() if platform else None

    return (
        f"catalog:v1:"
        f"genre={normalized_genre}:"
        f"year={release_year}:"
        f"platform={normalized_platform}"
    )


async def get_cached_catalog(
    redis: Redis,
    cache_key: str,
) -> list[TitleResponse] | None:
    """
    Retrieve catalog results from Redis.
    """

    try:
        cached_data = await redis.get(cache_key)

        if cached_data is None:
            return None

        return title_list_adapter.validate_json(cached_data)

    except RedisError:
        logger.warning("Redis read failed. Using database instead.")
        return None

    except ValidationError:
        logger.warning("Invalid cached catalog data. Removing cache entry.")

        try:
            await redis.delete(cache_key)
        except RedisError:
            logger.warning("Could not remove invalid catalog cache.")

        return None


async def cache_catalog_titles(
    redis: Redis,
    cache_key: str,
    titles: list,
) -> None:
    """
    Store catalog results in Redis.
    """

    try:
        serialized_data = title_list_adapter.dump_json(
            titles,
            warnings=False,
        ).decode("utf-8")

        await redis.set(
            cache_key,
            serialized_data,
            ex=CACHE_TTL_SECONDS,
        )

    except RedisError:
        logger.warning("Redis write failed. Returning database results.")


async def invalidate_catalog_cache(redis: Redis) -> None:
    """
    Remove all cached catalog queries.
    """

    try:
        cache_keys = [
            key async for key in redis.scan_iter(match="catalog:*")
        ]

        if cache_keys:
            await redis.delete(*cache_keys)

    except RedisError:
        logger.warning("Catalog cache invalidation failed.")