import logging

from sqlalchemy import select
from src.core.database import AsyncSessionLocal
from src.models.title import Title
from src.models.genre import Genre
from src.models.platform import Platform
from src.services.catalog_cache_service import invalidate_catalog_cache

from redis.asyncio import Redis


logger = logging.getLogger(__name__)


# Mock data representing movies received from external platforms.
MOCK_MOVIES = [
    {
        "name": "The Last Horizon",
        "description": "A science fiction adventure movie.",
        "release_year": 2025,
        "content_type": "movie",
        "genres": ["Action", "Science Fiction"],
        "platforms": ["Netflix"],
    },
    {
        "name": "City of Echoes",
        "description": "A mystery drama movie.",
        "release_year": 2024,
        "content_type": "movie",
        "genres": ["Drama", "Mystery"],
        "platforms": ["Prime Video"],
    },
]


async def sync_catalog_from_platforms(redis: Redis) -> dict:
    """
    Synchronize mock movies from external platforms
    into the local database.
    """

    added_count = 0
    skipped_count = 0

    # Create an independent database session.
    async with AsyncSessionLocal() as db:

        for movie_data in MOCK_MOVIES:

            # Check whether the movie already exists.
            result = await db.execute(
                select(Title).where(
                    Title.name.ilike(movie_data["name"]),
                    Title.content_type == movie_data["content_type"],
                )
            )

            existing_title = result.scalar_one_or_none()

            if existing_title:
                skipped_count += 1
                continue

            # Find or create genres.
            genres = []

            for genre_name in movie_data["genres"]:

                result = await db.execute(
                    select(Genre).where(
                        Genre.name.ilike(genre_name)
                    )
                )

                genre = result.scalar_one_or_none()

                if genre is None:
                    genre = Genre(name=genre_name)
                    db.add(genre)

                genres.append(genre)

            # Find or create streaming platforms.
            platforms = []

            for platform_name in movie_data["platforms"]:

                result = await db.execute(
                    select(Platform).where(
                        Platform.name.ilike(platform_name)
                    )
                )

                platform = result.scalar_one_or_none()

                if platform is None:
                    platform = Platform(name=platform_name)
                    db.add(platform)

                platforms.append(platform)

            # Create the movie.
            new_title = Title(
                name=movie_data["name"],
                description=movie_data["description"],
                release_year=movie_data["release_year"],
                content_type=movie_data["content_type"],
                genres=genres,
                platforms=platforms,
            )

            db.add(new_title)
            added_count += 1

        # Save all newly synchronized movies.
        await db.commit()

    # Clear cached catalog results if new movies were added.
    if added_count > 0:
        await invalidate_catalog_cache(redis)

    logger.info(
        "Catalog synchronization completed. Added: %s, Skipped: %s",
        added_count,
        skipped_count,
    )

    return {
        "added": added_count,
        "skipped": skipped_count,
    }