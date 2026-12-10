from fastapi import APIRouter
from backend.endpoints import auth, topics, news, reactions, habits, stats

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(topics.router, prefix="/topics", tags=["topics"])
api_router.include_router(news.router, prefix="/news", tags=["news"])
api_router.include_router(reactions.router, prefix="/reactions", tags=["reactions"])
api_router.include_router(habits.router, prefix="/habits", tags=["habits"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])