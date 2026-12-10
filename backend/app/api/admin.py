from datetime import datetime, time, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import distinct, func, select, update
from sqlalchemy.orm import Session

from app.api.dependencies import admin_community_ids, admin_user, get_db
from app.db.base import utcnow
from app.models import AuditLog, Community, CommunityMembership, RequestEvent, ServiceRequest, User
from app.schemas.contracts import MembershipOut, RequestOut, ReviewIn, StatsOut, StatusIn
from app.services.presentation import membership_view, request_view

router = APIRouter(prefix="/admin", tags=["社区管理"])


def visible_request(db: Session, user: User, request_id: int) -> ServiceRequest:
    item = db.scalar(select(ServiceRequest).where(ServiceRequest.id == request_id, ServiceRequest.community_id.in_(admin_community_ids(db, user))))
    if not item:
        raise HTTPException(404, "工单不存在或无权查看")
    return item


@router.get("/requests", response_model=list[RequestOut])
def requests(category: Literal["repair", "meal"] | None = None, status: str | None = None,
             user: User = Depends(admin_user), db: Session = Depends(get_db)):
    query = select(ServiceRequest).where(ServiceRequest.community_id.in_(admin_community_ids(db, user)))
    if category:
        query = query.where(ServiceRequest.category == category)
    if status:
        query = query.where(ServiceRequest.status == status)
    items = db.scalars(query.order_by(ServiceRequest.created_at.desc(), ServiceRequest.id.desc()).limit(200)).all()
    return [request_view(db, item) for item in items]


@router.get("/requests/{request_id}", response_model=RequestOut)
def request_detail(request_id: int, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return request_view(db, visible_request(db, user, request_id), True)


@router.patch("/requests/{request_id}/status", response_model=RequestOut)
def change_status(request_id: int, payload: StatusIn, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    item = visible_request(db, user, request_id)
    transitions = {"submitted": "accepted", "accepted": "in_progress", "in_progress": "completed"}
    old = item.status
    if transitions.get(old) != payload.status:
        raise HTTPException(409, "不允许此工单状态变更")
    now = utcnow()
    values = {"status": payload.status, "updated_at": now}
    if payload.status == "completed":
        values["completed_at"] = now
    result = db.execute(update(ServiceRequest).where(ServiceRequest.id == item.id, ServiceRequest.status == old,
                       ServiceRequest.community_id.in_(admin_community_ids(db, user))).values(**values))
    if result.rowcount != 1:
        raise HTTPException(409, "工单状态已改变，请刷新后重试")
    db.add(RequestEvent(request_id=item.id, actor_id=user.id, previous_status=old, new_status=payload.status, note=payload.note))
    db.add(AuditLog(actor_id=user.id, community_id=item.community_id, action="request_status", resource_type="request", resource_id=item.id))
    db.commit()
    db.refresh(item)
    return request_view(db, item, True)


@router.get("/memberships", response_model=list[MembershipOut])
def memberships(review_status: Literal["pending", "approved", "rejected"] | None = None,
                user: User = Depends(admin_user), db: Session = Depends(get_db)):
    query = select(CommunityMembership).where(CommunityMembership.community_id.in_(admin_community_ids(db, user)))
    if review_status:
        query = query.where(CommunityMembership.review_status == review_status)
    rows = db.scalars(query.order_by(CommunityMembership.created_at.desc(), CommunityMembership.id.desc()).limit(200)).all()
    return [membership_view(db, row) for row in rows]


@router.patch("/memberships/{membership_id}/review", response_model=MembershipOut)
def review_membership(membership_id: int, payload: ReviewIn, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    ids = admin_community_ids(db, user)
    membership = db.scalar(select(CommunityMembership).where(CommunityMembership.id == membership_id, CommunityMembership.community_id.in_(ids)))
    if not membership:
        raise HTTPException(404, "成员申请不存在或无权查看")
    if membership.review_status != "pending":
        raise HTTPException(409, "该成员申请已审核")
    result = db.execute(update(CommunityMembership).where(CommunityMembership.id == membership_id, CommunityMembership.review_status == "pending",
                        CommunityMembership.community_id.in_(ids)).values(review_status=payload.review_status, reviewed_by=user.id, reviewed_at=utcnow()))
    if result.rowcount != 1:
        raise HTTPException(409, "审核状态已改变，请刷新后重试")
    db.add(AuditLog(actor_id=user.id, community_id=membership.community_id, action="membership_" + payload.review_status,
                    resource_type="membership", resource_id=membership.id))
    db.commit()
    db.refresh(membership)
    return membership_view(db, membership)


@router.get("/stats", response_model=StatsOut)
def stats(user: User = Depends(admin_user), db: Session = Depends(get_db)):
    ids = admin_community_ids(db, user)
    communities = db.scalars(select(Community).where(Community.id.in_(ids)).order_by(Community.id)).all()
    china = timezone(timedelta(hours=8))
    local_day = utcnow().astimezone(china).date()
    start = datetime.combine(local_day, time.min, tzinfo=china).astimezone(timezone.utc)
    end = start + timedelta(days=1)
    count = lambda statement: db.scalar(statement) or 0
    resident_count = count(select(func.count(distinct(CommunityMembership.user_id))).where(CommunityMembership.community_id.in_(ids), CommunityMembership.review_status == "approved"))
    pending = count(select(func.count()).select_from(CommunityMembership).where(CommunityMembership.community_id.in_(ids), CommunityMembership.review_status == "pending"))
    today = count(select(func.count()).select_from(ServiceRequest).where(ServiceRequest.community_id.in_(ids), ServiceRequest.created_at >= start, ServiceRequest.created_at < end))
    by_status = dict(db.execute(select(ServiceRequest.status, func.count()).where(ServiceRequest.community_id.in_(ids)).group_by(ServiceRequest.status)).all())
    recent = db.scalars(select(ServiceRequest).where(ServiceRequest.community_id.in_(ids)).order_by(ServiceRequest.created_at.desc(), ServiceRequest.id.desc()).limit(8)).all()
    return {"communities": communities, "resident_count": resident_count, "pending_memberships": pending, "today_requests": today,
            "submitted": by_status.get("submitted", 0), "in_progress": by_status.get("in_progress", 0), "completed": by_status.get("completed", 0),
            "recent_requests": [request_view(db, item) for item in recent]}
