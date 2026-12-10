from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.dependencies import get_db, get_current_user
from backend.models.user import User
from backend.repositories.news_repo import NewsRepository
from backend.repositories.reaction_repo import ReactionRepository
from backend.schemas.reaction import ReactionIn, ReactionOut
from backend.services.reaction_service import ReactionService

router = APIRouter()


@router.post("/{news_id}", response_model=ReactionOut)
def set_reaction(
    news_id: int,
    payload: ReactionIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if payload.reaction not in (1, -1):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "reaction must be 1 or -1")
    service = ReactionService(NewsRepository(db), ReactionRepository(db))
    return service.set_reaction(news_id, user.id, payload.reaction)