from sqlalchemy import select

from backend.models.topic import Topic
from backend.repositories.base import BaseRepository


class TopicRepository(BaseRepository):
    def list_all(self) -> list[Topic]:
        return list(self.db.execute(select(Topic).order_by(Topic.id)).scalars())

    def get_by_slug(self, slug: str) -> Topic | None:
        return self.db.execute(select(Topic).where(Topic.slug == slug)).scalar_one_or_none()