"""Idempotent, explicitly invoked local demonstration data."""
from datetime import timedelta

from sqlalchemy import select

from app.core.config import get_settings
from app.db.base import utcnow
from app.db.session import create_db_engine, create_session_factory
from app.models import AdminAssignment, Community, CommunityMembership, RequestEvent, ResidentProfile, ServiceRequest, User


def seed(db):
    def community(code, name):
        row = db.scalar(select(Community).where(Community.code == code))
        if not row:
            row = Community(code=code, name=name, description="虚构社区，仅用于本地功能演示。", status="active")
            db.add(row)
            db.flush()
        return row

    def user(code, name, role):
        row = db.scalar(select(User).where(User.account_code == code))
        if not row:
            row = User(account_code=code, display_name=name, role=role, is_active=True)
            db.add(row)
            db.flush()
        return row

    a = community("demo-community-a", "演示一社区")
    b = community("demo-community-b", "演示二社区")
    manager_a = user("manager_a", "演示管理员甲", "admin")
    manager_b = user("manager_b", "演示管理员乙", "admin")
    for manager, area in [(manager_a, a), (manager_b, b)]:
        if not db.scalar(select(AdminAssignment).where(AdminAssignment.user_id == manager.id, AdminAssignment.community_id == area.id)):
            db.add(AdminAssignment(user_id=manager.id, community_id=area.id, role="manager"))

    residents = [
        ("resident_a", "演示居民甲", a, manager_a, "approved", "1", "1", "101"),
        ("resident_pending", "待审核居民", a, manager_a, "pending", "2", "1", "201"),
        ("resident_b", "演示居民乙", b, manager_b, "approved", "3", "1", "301"),
    ]
    memberships = {}
    for code, name, area, reviewer, review_status, building, unit, room in residents:
        person = user(code, name, "resident")
        if not db.scalar(select(ResidentProfile).where(ResidentProfile.user_id == person.id)):
            db.add(ResidentProfile(user_id=person.id, identity_status="verified", identity_provider="demo", verified_at=utcnow()))
        membership = db.scalar(select(CommunityMembership).where(CommunityMembership.user_id == person.id, CommunityMembership.community_id == area.id,
                                                                  CommunityMembership.building == building, CommunityMembership.unit == unit, CommunityMembership.room == room))
        if not membership:
            membership = CommunityMembership(user_id=person.id, community_id=area.id, building=building, unit=unit, room=room,
                                             resident_type="owner", review_status=review_status,
                                             reviewed_by=reviewer.id if review_status == "approved" else None,
                                             reviewed_at=utcnow() if review_status == "approved" else None)
            db.add(membership)
            db.flush()
        memberships[code] = (person, area, membership)

    sample_requests = [
        ("DEMO-SEED-REPAIR-001", "resident_a", "repair", "演示：门窗维修", "虚构演示工单，窗户把手松动。", {"repair_type": "门窗维修", "repair_location": "客厅窗户"}),
        ("DEMO-SEED-MEAL-002", "resident_b", "meal", "演示：送餐申请", "虚构演示工单，需要一份午餐。", {"meal_count": 1, "preferred_time": utcnow() + timedelta(days=1), "delivery_details": "演示三栋一单元301室"}),
    ]
    for number, code, category, title, description, fields in sample_requests:
        if not db.scalar(select(ServiceRequest).where(ServiceRequest.request_no == number)):
            person, area, membership = memberships[code]
            item = ServiceRequest(request_no=number, resident_id=person.id, community_id=area.id, membership_id=membership.id,
                                  category=category, title=title, description=description, status="submitted", is_demo=True, **fields)
            db.add(item)
            db.flush()
            db.add(RequestEvent(request_id=item.id, actor_id=person.id, previous_status=None, new_status="submitted", note="初始化的虚构演示工单"))
    db.commit()


def main():
    settings = get_settings()
    if not settings.demo_enabled:
        raise SystemExit("必须同时设置 APP_ENV=development 和 ENABLE_DEMO_AUTH=true 才能初始化演示数据。")
    engine = create_db_engine(settings.database_url)
    factory = create_session_factory(engine)
    with factory() as db:
        seed(db)
    engine.dispose()
    print("演示数据已初始化；重复运行不会重建现有记录。")


if __name__ == "__main__":
    main()
