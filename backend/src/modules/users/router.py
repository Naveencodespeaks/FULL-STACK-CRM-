from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.users.service import UserService
from src.modules.users.repository import UserRepository
from src.modules.users.schema import UserCreate, UserResponse
from src.core.dependencies import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    repository = UserRepository(db)
    service = UserService(repository)
    return await service.create_user(
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name
    )