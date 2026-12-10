from fastapi import HTTPException, status

from backend.repositories.user_repo import UserRepository
from backend.services.security import create_access_token, verify_password


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def login(self, login: str, password: str) -> tuple[str, dict]:
        user = self.user_repo.get_by_login(login)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid login or password")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
        token = create_access_token(user.id)
        return token, {"id": user.id, "login": user.login, "display_name": user.display_name}