from sqlalchemy import select

from backend.models.news_reaction import NewsReaction
from backend.repositories.base import BaseRepository


class ReactionRepository(BaseRepository):
    def get_user_reaction(self, news_id: int, user_id: int) -> NewsReaction | None:
        stmt = select(NewsReaction).where(
            NewsReaction.news_id == news_id, NewsReaction.user_id == user_id
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def upsert(self, news_id: int, user_id: int, reaction: int) -> NewsReaction:
        existing = self.get_user_reaction(news_id, user_id)
        if existing:
            existing.reaction = reaction
            self.db.commit()
            self.db.refresh(existing)
            return existing
        row = NewsReaction(news_id=news_id, user_id=user_id, reaction=reaction)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row