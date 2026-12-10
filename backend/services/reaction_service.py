from fastapi import HTTPException, status

from backend.repositories.news_repo import NewsRepository
from backend.repositories.reaction_repo import ReactionRepository
from backend.schemas.reaction import ReactionOut


class ReactionService:
    def __init__(self, news_repo: NewsRepository, reaction_repo: ReactionRepository):
        self.news_repo = news_repo
        self.reaction_repo = reaction_repo

    def set_reaction(self, news_id: int, user_id: int, reaction: int) -> ReactionOut:
        news = self.news_repo.get_by_id(news_id)
        if not news:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="News not found")

        existing = self.reaction_repo.get_user_reaction(news_id, user_id)
        old = existing.reaction if existing else 0

        # обновляем счётчики (с учётом смены/отмены реакции)
        if old == reaction:
            # отмена: повторный клик
            news.likes_count += -1 if reaction == 1 else 0
            news.dislikes_count += -1 if reaction == -1 else 0
            self.reaction_repo.db.delete(existing)
            self.reaction_repo.commit()
            my = None
        else:
            if old == 1:
                news.likes_count -= 1
            if old == -1:
                news.dislikes_count -= 1
            if reaction == 1:
                news.likes_count += 1
            if reaction == -1:
                news.dislikes_count += 1
            self.reaction_repo.upsert(news_id, user_id, reaction)
            my = reaction

        news.likes_count = max(news.likes_count, 0)
        news.dislikes_count = max(news.dislikes_count, 0)
        self.news_repo.commit()
        self.news_repo.db.refresh(news)

        return ReactionOut(
            news_id=news.id,
            likes_count=news.likes_count,
            dislikes_count=news.dislikes_count,
            my_reaction=my,
        )