from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.config import settings
from src.db.engine import get_session
from src.modules.tickets.model import Ticket

from typing import Optional

security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token.credentials, settings.secret_key, algorithms=[settings.algorithm])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return user_id

async def get_db() -> AsyncSession:
    """Database dependency"""
    async for session in get_session():
        yield session

def get_pagination_params(
    page: int = 1,
    size: int = settings.default_page_size
) -> tuple[int, int]:
    """Get pagination parameters with validation"""
    if page < 1:
        page = 1
    if size < 1 or size > settings.max_page_size:
        size = settings.default_page_size
    
    offset = (page - 1) * size
    return offset, size