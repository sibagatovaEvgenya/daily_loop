from pydantic import BaseModel, Field


class ReactionIn(BaseModel):
    reaction: int = Field(..., ge=-1, le=1)


class ReactionOut(BaseModel):
    news_id: int
    likes_count: int
    dislikes_count: int
    my_reaction: int | None