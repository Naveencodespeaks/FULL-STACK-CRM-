from src.modules.users.repository import UserRepository
from src.modules.users.model import User
from src.core.security import get_password_hash

class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
    
    async def create_user(self, email: str, password: str, full_name: str) -> User:
        hashed_password = get_password_hash(password)
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name
        )
        return await self.repository.create(user)
    
    async def get_user_by_email(self, email: str) -> User:
        return await self.repository.get_by_email(email)