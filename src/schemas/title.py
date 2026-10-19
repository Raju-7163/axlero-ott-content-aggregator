from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TitleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    release_year: int | None = Field(default=None, ge=1888, le=2100)
    content_type: str = Field(pattern="^(movie|show)$")


class TitleResponse(BaseModel):
    id: int
    name: str
    description: str | None
    release_year: int | None
    content_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)