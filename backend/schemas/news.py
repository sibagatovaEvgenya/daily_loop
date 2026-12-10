from datetime import datetime

from pydantic import BaseModel, ConfigDict

from backend.schemas.topic import TopicOut


class NewsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    topic_id: int
    title: str
    image_url: str | None
    content: str
    created_at: datetime
    likes_count: int
    dislikes_count: int
    is_published: bool
    topic: TopicOut | None = None
    my_reaction: int | None = None