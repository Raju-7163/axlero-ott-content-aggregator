from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Column,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


title_genres = Table(
    "title_genres",
    Base.metadata,
    Column("title_id", ForeignKey("titles.id"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id"), primary_key=True),
)

title_platforms = Table(
    "title_platforms",
    Base.metadata,
    Column("title_id", ForeignKey("titles.id"), primary_key=True),
    Column("platform_id", ForeignKey("platforms.id"), primary_key=True),
)


class Title(Base):
    __tablename__ = "titles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    content_type: Mapped[str] = mapped_column(String(20), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    genres: Mapped[list["Genre"]] = relationship(
        secondary=title_genres,
        back_populates="titles",
    )

    platforms: Mapped[list["Platform"]] = relationship(
        secondary=title_platforms,
        back_populates="titles",
    )