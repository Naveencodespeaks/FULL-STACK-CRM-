from fastapi import APIRouter
from src.modules.tickets.router import router as tickets_router
from src.api.health import router as health_router

api_router = APIRouter()

# Include all module routers
api_router.include_router(health_router)
api_router.include_router(tickets_router)