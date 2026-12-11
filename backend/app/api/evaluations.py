from datetime import timedelta, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, resident_user
from app.db.base import utcnow
from app.models import Community, CommunityEvaluation, CommunityMembership, ResidentProfile, User

router = APIRouter(prefix="/community-evaluations", tags=["社区评价"])
QUESTIONNAIRE_VERSION = 1
CHINA_TIME = timezone(timedelta(hours=8))
QUESTIONS = {
    "overall": "社区日常运行的总体满意度",
    "environment": "环境卫生与绿化（如保洁、垃圾清运）",
    "facilities": "公共设施维护（如照明、健身设施、无障碍设施）",
    "safety": "社区安全与秩序（如门禁、停车、消防通道）",
    "property": "物业日常服务（如报修接待、服务态度）",
    "services": "便民服务（如助餐、养老、托育）",
    "activities": "社区文体活动与公共活动空间",
    "response": "居民诉求的响应速度与处理反馈",
    "participation": "社区事务公开与居民参与渠道",
}
Rating = Annotated[int, Field(strict=True, ge=1, le=5)]


class EvaluationIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    community_id: Annotated[int, Field(strict=True, gt=0)]
    month: Annotated[str, Field(pattern=r"^\d{4}-\d{2}$")]
    questionnaire_version: Literal[1]
    ratings: dict[str, Rating | None]
    suggestion: Annotated[str, Field(max_length=500)] = ""


def eligible_communities(user: User, db: Session):
    return (
        select(Community)
        .join(CommunityMembership, CommunityMembership.community_id == Community.id)
        .join(ResidentProfile, ResidentProfile.user_id == CommunityMembership.user_id)
        .where(
            CommunityMembership.user_id == user.id,
            CommunityMembership.review_status == "approved",
            Community.status == "active",
            ResidentProfile.identity_status == "verified",
            ResidentProfile.identity_provider == "demo",
        )
        .distinct()
    )


def monthly_evaluation(db: Session, resident_id: int, month: str):
    return db.scalar(select(CommunityEvaluation).where(
        CommunityEvaluation.resident_id == resident_id,
        CommunityEvaluation.month == month,
        CommunityEvaluation.monthly_slot == 1,
    ))


def evaluation_result(item: CommunityEvaluation, community: Community):
    return {
        "id": item.id, "month": item.month, "community_name": community.name,
        "ratings": item.ratings, "suggestion": item.suggestion,
    }


@router.get("")
def questionnaire(user: User = Depends(resident_user), db: Session = Depends(get_db)):
    month = utcnow().astimezone(CHINA_TIME).strftime("%Y-%m")
    communities = db.scalars(eligible_communities(user, db).order_by(Community.id)).all()
    submitted = monthly_evaluation(db, user.id, month)
    return {
        "month": month,
        "questionnaire_version": QUESTIONNAIRE_VERSION,
        "questions": [{"id": key, "label": label, "allow_unrated": key != "overall"} for key, label in QUESTIONS.items()],
        "communities": [{"id": c.id, "name": c.name} for c in communities],
        "evaluation": evaluation_result(submitted, db.get(Community, submitted.community_id)) if submitted else None,
    }


@router.post("", status_code=201)
def submit_evaluation(payload: EvaluationIn, user: User = Depends(resident_user), db: Session = Depends(get_db)):
    now = utcnow()
    month = now.astimezone(CHINA_TIME).strftime("%Y-%m")
    if payload.month != month:
        raise HTTPException(409, "评价月份已更新，请刷新问卷")
    community = db.scalar(eligible_communities(user, db).where(Community.id == payload.community_id))
    if community is None:
        raise HTTPException(403, "仅可评价已核验且归属审核通过的社区")
    if payload.ratings.keys() != QUESTIONS.keys() or payload.ratings["overall"] is None:
        raise HTTPException(422, "请完成所有题目并填写总体满意度")

    evaluation = CommunityEvaluation(
        resident_id=user.id,
        community_id=community.id,
        month=month,
        monthly_slot=1,
        questionnaire_version=payload.questionnaire_version,
        ratings=payload.ratings,
        suggestion=payload.suggestion.strip(),
        created_at=now,
    )
    db.add(evaluation)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if monthly_evaluation(db, user.id, month) is None:
            raise
        raise HTTPException(409, "本月已评价，每月只能提交一次") from None
    return evaluation_result(evaluation, community)
