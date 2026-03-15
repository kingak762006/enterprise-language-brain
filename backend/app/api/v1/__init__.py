from fastapi import APIRouter
from app.api.v1.endpoints import auth, query, admin, analytics, websocket

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(query.router)
api_router.include_router(admin.router)
api_router.include_router(analytics.router)
api_router.include_router(websocket.router)
