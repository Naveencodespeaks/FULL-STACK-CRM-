from sqlalchemy.ext.asyncio import AsyncSession

class AssetRepository:
    def __init__(self, session: AsyncSession):
        self.session = session