from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.modules.rbac.model import Role, Permission

class RBACRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_role_by_name(self, name: str) -> Role:
        result = await self.session.execute(select(Role).where(Role.name == name))
        return result.scalar_one_or_none()