import hashlib
from collections.abc import Generator

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import utcnow
from app.models import AdminAssignment, DemoSession, User

bearer = HTTPBearer(auto_error=False)


def get_db(request: Request) -> Generator[Session, None, None]:
    db = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def require_demo(request: Request):
    if not request.app.state.settings.demo_enabled:
        raise HTTPException(status_code=404, detail="演示认证未启用")


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def current_user(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not request.app.state.settings.demo_enabled or not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="请先登录")
    session = db.scalar(select(DemoSession).where(DemoSession.token_hash == token_digest(credentials.credentials)))
    if not session or session.expires_at <= utcnow():
        raise HTTPException(status_code=401, detail="登录已过期或无效，请重新登录")
    user = db.get(User, session.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="账号不可用")
    return user


def resident_user(user: User = Depends(current_user)) -> User:
    if user.role != "resident":
        raise HTTPException(status_code=403, detail="该操作仅供居民使用")
    return user


def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="需要社区管理员权限")
    return user


def admin_community_ids(db: Session, user: User) -> list[int]:
    return list(db.scalars(select(AdminAssignment.community_id).where(AdminAssignment.user_id == user.id)).all())
