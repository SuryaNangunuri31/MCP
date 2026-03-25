from datetime import timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import verify_password, get_password_hash, create_access_token
from app.models.models import User


async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    result = await db.execute(select(User).filter(User.username == username))
    return result.scalars().first()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).filter(User.email == email))
    return result.scalars().first()


async def create_user(db: AsyncSession, username: str, email: str, password: str, role: str = "user") -> User:
    hashed_pwd = get_password_hash(password)
    user = User(username=username, email=email, hashed_password=hashed_pwd, role=role)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, username: str, password: str) -> Optional[User]:
    user = await get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def create_user_token(user: User) -> str:
    token_data = {"sub": user.username, "role": user.role}
    to_expire = timedelta(minutes=settings.access_token_expire_minutes)
    return create_access_token(data=token_data, expires_delta=to_expire)
