import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import admin_community_ids, bearer, current_user, get_db, require_demo, resident_user, token_digest
from app.db.base import utcnow
from app.models import AuditLog, Community, CommunityMembership, DemoSession, ResidentProfile, User
from app.schemas.contracts import CommunityOut, MeOut, RegisterIn, RegisterOut, SessionIn, SessionOut, UserOut, VerifyIdentityOut
from app.services.presentation import membership_view

router = APIRouter()


@router.get("/communities", response_model=list[CommunityOut])
def communities(db: Session = Depends(get_db)):
    return db.scalars(select(Community).where(Community.status == "active").order_by(Community.id)).all()


@router.post("/dev/register", response_model=RegisterOut, status_code=201, dependencies=[Depends(require_demo)])
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    community = db.get(Community, payload.community_id)
    if not community or community.status != "active":
        raise HTTPException(404, "社区不存在或不可用")
    user = User(account_code="resident_" + secrets.token_hex(6), display_name=payload.display_name, role="resident", is_active=True)
    db.add(user)
    db.flush()
    profile = ResidentProfile(user_id=user.id, identity_status="unverified")
    membership = CommunityMembership(user_id=user.id, community_id=community.id, building=payload.building,
                                    unit=payload.unit, room=payload.room, resident_type=payload.resident_type, review_status="pending")
    db.add_all([profile, membership])
    db.flush()
    db.add(AuditLog(actor_id=user.id, community_id=community.id, action="demo_register", resource_type="membership", resource_id=membership.id))
    db.commit()
    return {"account_code": user.account_code, "user_id": user.id, "identity_status": profile.identity_status, "review_status": membership.review_status}


@router.post("/dev/session", response_model=SessionOut, dependencies=[Depends(require_demo)])
def create_session(payload: SessionIn, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.account_code == payload.account_code, User.is_active.is_(True)))
    if not user:
        raise HTTPException(401, "演示账号不存在或不可用")
    token = secrets.token_urlsafe(32)
    expires_at = utcnow() + timedelta(hours=request.app.state.settings.session_hours)
    db.add(DemoSession(user_id=user.id, token_hash=token_digest(token), expires_at=expires_at))
    db.add(AuditLog(actor_id=user.id, action="demo_login", resource_type="session"))
    db.commit()
    return {"token": token, "token_type": "bearer", "expires_at": expires_at, "user": user}


@router.post("/dev/verify-identity", response_model=VerifyIdentityOut, dependencies=[Depends(require_demo)])
def verify_identity(user: User = Depends(resident_user), db: Session = Depends(get_db)):
    profile = db.scalar(select(ResidentProfile).where(ResidentProfile.user_id == user.id))
    if not profile:
        raise HTTPException(404, "居民资料不存在")
    if profile.identity_status != "verified":
        profile.identity_status = "verified"
        profile.identity_provider = "demo"
        profile.verified_at = utcnow()
        db.add(AuditLog(actor_id=user.id, action="demo_verify_identity", resource_type="profile", resource_id=profile.id))
        db.commit()
    return {"identity_status": profile.identity_status, "identity_provider": profile.identity_provider, "verified_at": profile.verified_at}


@router.delete("/session", status_code=204)
def logout(user: User = Depends(current_user), credentials: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    session = db.scalar(select(DemoSession).where(DemoSession.token_hash == token_digest(credentials.credentials), DemoSession.user_id == user.id))
    if session:
        db.delete(session)
        db.add(AuditLog(actor_id=user.id, action="logout", resource_type="session"))
        db.commit()


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    profile = db.scalar(select(ResidentProfile).where(ResidentProfile.user_id == user.id))
    memberships = db.scalars(select(CommunityMembership).where(CommunityMembership.user_id == user.id).order_by(CommunityMembership.id)).all()
    ids = admin_community_ids(db, user) if user.role == "admin" else [m.community_id for m in memberships]
    assigned = db.scalars(select(Community).where(Community.id.in_(ids)).order_by(Community.id)).all()
    return {**UserOut.model_validate(user).model_dump(), "identity_status": profile.identity_status if profile else None,
            "identity_provider": profile.identity_provider if profile else None,
            "memberships": [membership_view(db, m) for m in memberships], "communities": assigned}
