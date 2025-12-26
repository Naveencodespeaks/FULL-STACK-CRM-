from src.modules.rbac.repository import RBACRepository

class RBACService:
    def __init__(self, repository: RBACRepository):
        self.repository = repository
    
    async def check_permission(self, user_id: int, resource: str, action: str) -> bool:
        # Permission checking logic
        return True