from pydantic import BaseModel, ConfigDict, Field


class PlatformCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class PlatformResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)