from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from src.models.user import User
from src.schemas.user import UserCreate


async def register_user(
    db: AsyncSession,
    user_data: UserCreate,
) -> User:
    """
    Register a new user.
    """

    # Check whether the email already exists
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise ValueError("Email already registered")

    # Hash the password
    hashed_password = hash_password(user_data.password)

    # Create a new user
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
    )

    db.add(new_user)

    await db.commit()
    await db.refresh(new_user)

    return new_user


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
) -> tuple[User, str] | None:
    """
    Authenticate a user and generate an access token.
    """

    # Find the user by email
    result = await db.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    # Check whether the user exists
    if not user:
        return None

    # Verify the password
    if not verify_password(password, user.hashed_password):
        return None

    # Generate JWT access token
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return user, access_token