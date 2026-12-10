from backend.repositories.news_repo import NewsRepository
from backend.repositories.reaction_repo import ReactionRepository
from backend.schemas.news import NewsOut


class NewsService:
    def __init__(self, news_repo: NewsRepository, reaction_repo: ReactionRepository):
        self.news_repo = news_repo
        self.reaction_repo = reaction_repo

    def list_for_user(self, user_id: int | None, topic_slug: str | None = None) -> list[NewsOut]:
        items = self.news_repo.list_published(topic_slug=topic_slug)
        result = []
        for news in items:
            my_reaction = None
            if user_id is not None:
                r = self.reaction_repo.get_user_reaction(news.id, user_id)
                if r:
                    my_reaction = r.reaction
            out = NewsOut.model_validate(news)
            out.my_reaction = my_reaction
            result.append(out)
        return result