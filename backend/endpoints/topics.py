from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from backend.repositories.topic_repo import TopicRepository
from backend.schemas.topic import TopicOut

router = APIRouter()


@router.get("", response_model=list[TopicOut])
def list_topics(db: Session = Depends(get_db)):
    return TopicRepository(db).list_all()