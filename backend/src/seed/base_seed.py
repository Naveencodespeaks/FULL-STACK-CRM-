from sqlalchemy.ext.asyncio import AsyncSession

class BaseSeed:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def run(self):
        pass