import secrets
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, resident_user
from app.db.base import utcnow
from app.models import AuditLog, Community, CommunityMembership, RequestEvent, ResidentProfile, ServiceRequest, User
from app.schemas.contracts import CancelIn, CreateRequestIn, RequestOut
from app.services.presentation import request_view

router = APIRouter(prefix="/requests", tags=["居民工单"])


@router.post("", response_model=RequestOut, status_code=201)
def create_request(payload: CreateRequestIn, user: User = Depends(resident_user), db: Session = Depends(get_db)):
    profile = db.scalar(select(ResidentProfile).where(ResidentProfile.user_id == user.id))
    membership = db.scalar(select(CommunityMembership).where(CommunityMembership.id == payload.membership_id, CommunityMembership.user_id == user.id))
    if not profile or profile.identity_status != "verified" or profile.identity_provider != "demo":
        raise HTTPException(403, "请先完成演示身份核验")
    if not membership or membership.review_status != "approved":
        raise HTTPException(403, "社区归属尚未审核通过")
    community = db.get(Community, membership.community_id)
    if not community or community.status != "active":
        raise HTTPException(403, "所属社区当前不可用")
    item = ServiceRequest(**payload.model_dump(), request_no="DEMO-" + utcnow().strftime("%Y%m%d") + "-" + secrets.token_hex(5).upper(),
                          resident_id=user.id, community_id=membership.community_id, status="submitted", is_demo=True)
    db.add(item)
    db.flush()
    db.add(RequestEvent(request_id=item.id, actor_id=user.id, previous_status=None, new_status="submitted", note="居民提交演示申请"))
    db.add(AuditLog(actor_id=user.id, community_id=membership.community_id, action="request_create", resource_type="request", resource_id=item.id))
    db.commit()
    return request_view(db, item, True)


@router.get("", response_model=list[RequestOut])
def list_requests(category: Literal["repair", "meal"] | None = None, status: str | None = None,
                  user: User = Depends(resident_user), db: Session = Depends(get_db)):
    query = select(ServiceRequest).where(ServiceRequest.resident_id == user.id)
    if category:
        query = query.where(ServiceRequest.category == category)
    if status:
        query = query.where(ServiceRequest.status == status)
    items = db.scalars(query.order_by(ServiceRequest.created_at.desc(), ServiceRequest.id.desc()).limit(200)).all()
    return [request_view(db, item) for item in items]


@router.get("/{request_id}", response_model=RequestOut)
def request_detail(request_id: int, user: User = Depends(resident_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ServiceRequest).where(ServiceRequest.id == request_id, ServiceRequest.resident_id == user.id))
    if not item:
        raise HTTPException(404, "工单不存在或无权查看")
    return request_view(db, item, True)


@router.post("/{request_id}/cancel", response_model=RequestOut)
def cancel_request(request_id: int, payload: CancelIn | None = None, user: User = Depends(resident_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ServiceRequest).where(ServiceRequest.id == request_id, ServiceRequest.resident_id == user.id))
    if not item:
        raise HTTPException(404, "工单不存在或无权查看")
    if item.status != "submitted":
        raise HTTPException(409, "只有待接单的申请可以取消")
    now = utcnow()
    result = db.execute(update(ServiceRequest).where(ServiceRequest.id == item.id, ServiceRequest.status == "submitted").values(status="cancelled", updated_at=now))
    if result.rowcount != 1:
        raise HTTPException(409, "工单状态已改变，请刷新后重试")
    db.add(RequestEvent(request_id=item.id, actor_id=user.id, previous_status="submitted", new_status="cancelled", note=payload.note if payload else "居民取消申请"))
    db.add(AuditLog(actor_id=user.id, community_id=item.community_id, action="request_cancel", resource_type="request", resource_id=item.id))
    db.commit()
    db.refresh(item)
    return request_view(db, item, True)
