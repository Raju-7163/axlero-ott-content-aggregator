from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.title import Title
from src.models.genre import Genre
from src.models.platform import Platform
from src.schemas.title import TitleCreate, TitleUpdate

async def create_title(
    db: AsyncSession,
    title_data: TitleCreate,
) -> Title:
    """
    Create a new movie or TV show.
    """

    # Get the requested genre IDs
    genre_ids = title_data.genre_ids

    # Get the requested platform IDs
    platform_ids = title_data.platform_ids

    # Find the requested genres
    genres = []

    if genre_ids:
        result = await db.execute(
            select(Genre).where(Genre.id.in_(genre_ids))
        )

        genres = list(result.scalars().all())

        found_genre_ids = {genre.id for genre in genres}
        missing_genre_ids = set(genre_ids) - found_genre_ids

        if missing_genre_ids:
            raise ValueError(
                f"Genres not found: {sorted(missing_genre_ids)}"
            )

    # Find the requested platforms
    platforms = []

    if platform_ids:
        result = await db.execute(
            select(Platform).where(Platform.id.in_(platform_ids))
        )

        platforms = list(result.scalars().all())

        found_platform_ids = {platform.id for platform in platforms}
        missing_platform_ids = set(platform_ids) - found_platform_ids

        if missing_platform_ids:
            raise ValueError(
                f"Platforms not found: {sorted(missing_platform_ids)}"
            )

    # Create the title object
    new_title = Title(
        name=title_data.name,
        description=title_data.description,
        release_year=title_data.release_year,
        content_type=title_data.content_type,
    )

    # Connect genres and platforms
    new_title.genres = genres
    new_title.platforms = platforms

    # Save the title
    db.add(new_title)

    await db.commit()

    result = await db.execute(
        select(Title)
        .options(
            selectinload(Title.genres),
            selectinload(Title.platforms),
        )
        .where(Title.id == new_title.id)
    )

    return result.scalar_one()

async def get_all_titles(
    db: AsyncSession,
    genre: str | None = None,
    release_year: int | None = None,
    platform: str | None = None,
) -> list[Title]:
    """
    Retrieve all titles with optional genre, year,
    and platform filters.
    """

    query = (
        select(Title)
        .options(
            selectinload(Title.genres),
            selectinload(Title.platforms),
        )
    )

    # Filter by genre
    if genre:
        query = query.where(
            Title.genres.any(Genre.name.ilike(genre))
        )

    # Filter by release year
    if release_year is not None:
        query = query.where(
            Title.release_year == release_year
        )

    # Filter by streaming platform
    if platform:
        query = query.where(
            Title.platforms.any(Platform.name.ilike(platform))
        )

    # Sort results by title ID
    query = query.order_by(Title.id)

    result = await db.execute(query)

    return result.scalars().all()

async def get_title_by_id(db: AsyncSession, title_id: int) -> Title | None:
    result = await db.execute(
        select(Title)
        .options(
            selectinload(Title.genres),
            selectinload(Title.platforms),
        )
        .where(Title.id == title_id)
    )

    return result.scalar_one_or_none()
async def update_title(
    db: AsyncSession,
    title_id: int,
    title_data: TitleUpdate,
) -> Title | None:
    """
    Update an existing movie or TV show.
    """

    # Find the existing title
    title = await get_title_by_id(db, title_id)

    if title is None:
        return None

    # Get only the fields supplied by the client
    update_data = title_data.model_dump(exclude_unset=True)

    # Extract genre and platform IDs
    genre_ids = update_data.pop("genre_ids", None)
    platform_ids = update_data.pop("platform_ids", None)

    # Validate genre IDs if supplied
    if genre_ids is not None:
        result = await db.execute(
            select(Genre).where(Genre.id.in_(genre_ids))
        )

        genres = list(result.scalars().all())

        found_genre_ids = {genre.id for genre in genres}
        missing_genre_ids = set(genre_ids) - found_genre_ids

        if missing_genre_ids:
            raise ValueError(
                f"Genres not found: {sorted(missing_genre_ids)}"
            )

        title.genres = genres

    # Validate platform IDs if supplied
    if platform_ids is not None:
        result = await db.execute(
            select(Platform).where(Platform.id.in_(platform_ids))
        )

        platforms = list(result.scalars().all())

        found_platform_ids = {platform.id for platform in platforms}
        missing_platform_ids = set(platform_ids) - found_platform_ids

        if missing_platform_ids:
            raise ValueError(
                f"Platforms not found: {sorted(missing_platform_ids)}"
            )

        title.platforms = platforms

    # Update the remaining fields
    for field, value in update_data.items():
        if field in {"name", "content_type"} and value is None:
            raise ValueError(f"{field} cannot be null")

        setattr(title, field, value)

    # Save changes
    await db.commit()
    await db.refresh(title)

    return title

async def delete_title(
    db: AsyncSession,
    title_id: int,
) -> bool:
    """
    Delete a movie or TV show using its ID.
    """

    # Find the title
    title = await get_title_by_id(db, title_id)

    if title is None:
        return False

    # Delete the title
    await db.delete(title)

    # Save changes
    await db.commit()

    return True