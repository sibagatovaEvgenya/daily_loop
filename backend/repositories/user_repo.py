from sqlalchemy import select

from backend.models.user import User
from backend.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_login(self, login: str) -> User | None:
        stmt = select(User).where(User.login == login)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, login: str, password_hash: str, display_name: str | None) -> User:
        user = User(login=login, password_hash=password_hash, display_name=display_name or login)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user