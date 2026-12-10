from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.models.user import User
from backend.repositories.news_repo import NewsRepository
from backend.repositories.reaction_repo import ReactionRepository
from backend.schemas.news import NewsOut
from backend.services.news_service import NewsService
from backend.dependencies import oauth2_scheme
from jose import JWTError, jwt
from backend.config import settings

router = APIRouter()


def _optional_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User | None:
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        uid = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        return None
    return db.get(User, uid)


@router.get("", response_model=list[NewsOut])
def list_news(
    topic: str | None = Query(None),
    db: Session = Depends(get_db),
    user: User | None = Depends(_optional_user),
):
    service = NewsService(NewsRepository(db), ReactionRepository(db))
    return service.list_for_user(user.id if user else None, topic_slug=topic)