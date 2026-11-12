from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.genre import GenreResponse
from src.schemas.platform import PlatformResponse


class TitleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    release_year: int | None = Field(default=None, ge=1888, le=2100)
    content_type: str = Field(pattern="^(movie|show)$")

    genre_ids: list[int] = Field(default_factory=list)
    platform_ids: list[int] = Field(default_factory=list)


class TitleUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    release_year: int | None = Field(default=None, ge=1888, le=2100)
    content_type: str | None = Field(
        default=None,
        pattern="^(movie|show)$",
    )

    genre_ids: list[int] | None = None
    platform_ids: list[int] | None = None


class TitleResponse(BaseModel):
    id: int
    name: str
    description: str | None
    release_year: int | None
    content_type: str
    created_at: datetime

    genres: list[GenreResponse]
    platforms: list[PlatformResponse]

    model_config = ConfigDict(from_attributes=True)