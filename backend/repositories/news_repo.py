from sqlalchemy import select
from sqlalchemy.orm import joinedload

from backend.models.news import News
from backend.repositories.base import BaseRepository


class NewsRepository(BaseRepository):
    def list_published(self, topic_slug: str | None = None, limit: int = 50, offset: int = 0) -> list[News]:
        stmt = (
            select(News)
            .options(joinedload(News.topic))
            .where(News.is_published.is_(True))
            .order_by(News.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        if topic_slug:
            stmt = stmt.join(News.topic).where(News.topic.has(slug=topic_slug))
        return list(self.db.execute(stmt).unique().scalars())

    def get_by_id(self, news_id: int) -> News | None:
        return self.db.get(News, news_id)