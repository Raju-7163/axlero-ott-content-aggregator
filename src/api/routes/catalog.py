from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db, get_current_user
from src.models.user import User
from src.schemas.title import TitleCreate, TitleUpdate, TitleResponse
from src.services.catalog_service import (
    create_title,
    get_all_titles,
    get_title_by_id,
    update_title,
    delete_title,
)


router = APIRouter(
    prefix="/catalog",
    tags=["Catalog"],
)


@router.post(
    "",
    response_model=TitleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_catalog_title(
    title_data: TitleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await create_title(db, title_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.get("", response_model=list[TitleResponse])
async def read_all_titles(
    genre: str | None = None,
    release_year: int | None = None,
    platform: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await get_all_titles(
        db=db,
        genre=genre,
        release_year=release_year,
        platform=platform,
    )


@router.get("/{title_id}", response_model=TitleResponse)
async def read_title(
    title_id: int,
    db: AsyncSession = Depends(get_db),
):
    title = await get_title_by_id(db, title_id)

    if title is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Title not found",
        )

    return title


@router.put("/{title_id}", response_model=TitleResponse)
async def update_catalog_title(
    title_id: int,
    title_data: TitleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        title = await update_title(db, title_id, title_data)

        if title is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Title not found",
            )

        return title

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.delete("/{title_id}")
async def delete_catalog_title(
    title_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = await delete_title(db, title_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Title not found",
        )

    return {"message": "Title deleted successfully"}