from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, SmallInteger, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class NewsReaction(Base):
    __tablename__ = "news_reactions"
    __table_args__ = (
        CheckConstraint("reaction IN (1, -1)", name="ck_reaction_value"),
        UniqueConstraint("news_id", "user_id", name="uq_news_user_reaction"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    news_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("news.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    reaction: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    news = relationship("News", back_populates="reactions")
    user = relationship("User", back_populates="reactions")