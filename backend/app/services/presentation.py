from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Community, CommunityMembership, RequestEvent, ResidentProfile, ServiceRequest, User


def membership_view(db: Session, membership: CommunityMembership) -> dict:
    user = db.get(User, membership.user_id)
    community = db.get(Community, membership.community_id)
    profile = db.scalar(select(ResidentProfile).where(ResidentProfile.user_id == user.id))
    return {
        "id": membership.id, "user_id": user.id, "account_code": user.account_code,
        "display_name": user.display_name, "community_id": community.id, "community_name": community.name,
        "building": membership.building, "unit": membership.unit, "room": membership.room,
        "resident_type": membership.resident_type, "identity_status": profile.identity_status if profile else "unverified",
        "identity_provider": profile.identity_provider if profile else None, "review_status": membership.review_status,
        "reviewed_at": membership.reviewed_at, "created_at": membership.created_at,
    }


def request_view(db: Session, item: ServiceRequest, include_events: bool = False) -> dict:
    resident = db.get(User, item.resident_id)
    community = db.get(Community, item.community_id)
    result = {column.name: getattr(item, column.name) for column in ServiceRequest.__table__.columns}
    result.update(resident_name=resident.display_name, community_name=community.name, events=[])
    if include_events:
        events = db.scalars(select(RequestEvent).where(RequestEvent.request_id == item.id).order_by(RequestEvent.created_at, RequestEvent.id)).all()
        result["events"] = [
            {"id": e.id, "actor_id": e.actor_id, "actor_name": db.get(User, e.actor_id).display_name,
             "previous_status": e.previous_status, "new_status": e.new_status, "note": e.note, "created_at": e.created_at}
            for e in events
        ]
    return result
