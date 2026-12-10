from datetime import datetime
from typing import Literal, Optional

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class RegisterIn(InputModel):
    display_name: str = Field(min_length=1, max_length=40)
    community_id: int = Field(gt=0)
    building: str = Field(min_length=1, max_length=40)
    unit: str = Field(min_length=1, max_length=40)
    room: str = Field(min_length=1, max_length=40)
    resident_type: Literal["owner", "tenant", "other"]


class SessionIn(InputModel):
    account_code: str = Field(min_length=1, max_length=60)


class CreateRequestIn(InputModel):
    membership_id: int = Field(gt=0)
    category: Literal["repair", "meal"]
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    repair_type: Optional[str] = Field(default=None, max_length=40)
    repair_location: Optional[str] = Field(default=None, max_length=200)
    meal_count: Optional[int] = Field(default=None, ge=1, le=100)
    preferred_time: Optional[AwareDatetime] = None
    delivery_details: Optional[str] = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def validate_category(self):
        if self.category == "repair" and (not self.repair_type or not self.repair_location):
            raise ValueError("报修需要填写报修类型和位置")
        if self.category == "meal" and (not self.meal_count or not self.preferred_time or not self.delivery_details):
            raise ValueError("送餐需要填写份数、送达时间和送餐地址")
        return self


class CancelIn(InputModel):
    note: str = Field(default="居民取消申请", max_length=500)


class StatusIn(InputModel):
    status: Literal["accepted", "in_progress", "completed"]
    note: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def completed_needs_note(self):
        if self.status == "completed" and not self.note:
            raise ValueError("完成工单时需要填写处理说明")
        return self


class ReviewIn(InputModel):
    review_status: Literal["approved", "rejected"]
    note: str = Field(default="", max_length=500)


class CommunityOut(BaseModel):
    id: int
    code: str
    name: str
    description: str
    status: str
    model_config = ConfigDict(from_attributes=True)


class UserOut(BaseModel):
    id: int
    account_code: str
    display_name: str
    role: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class SessionOut(BaseModel):
    token: str
    token_type: str = "bearer"
    expires_at: datetime
    user: UserOut


class HealthOut(BaseModel):
    status: Literal["ok"]
    service: str
    demo_enabled: bool


class VerifyIdentityOut(BaseModel):
    identity_status: Literal["unverified", "verified"]
    identity_provider: Optional[str]
    verified_at: Optional[datetime]


class RegisterOut(BaseModel):
    account_code: str
    user_id: int
    identity_status: str
    review_status: str


class MembershipOut(BaseModel):
    id: int
    user_id: int
    account_code: str
    display_name: str
    community_id: int
    community_name: str
    building: str
    unit: str
    room: str
    resident_type: str
    identity_status: str
    identity_provider: Optional[str]
    review_status: str
    reviewed_at: Optional[datetime]
    created_at: datetime


class MeOut(UserOut):
    identity_status: Optional[str]
    identity_provider: Optional[str]
    memberships: list[MembershipOut]
    communities: list[CommunityOut]


class EventOut(BaseModel):
    id: int
    actor_id: int
    actor_name: str
    previous_status: Optional[str]
    new_status: str
    note: str
    created_at: datetime


class RequestOut(BaseModel):
    id: int
    request_no: str
    resident_id: int
    resident_name: str
    community_id: int
    community_name: str
    membership_id: int
    category: str
    title: str
    description: str
    status: str
    repair_type: Optional[str]
    repair_location: Optional[str]
    meal_count: Optional[int]
    preferred_time: Optional[datetime]
    delivery_details: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    is_demo: bool
    events: list[EventOut] = []


class StatsOut(BaseModel):
    communities: list[CommunityOut]
    resident_count: int
    pending_memberships: int
    today_requests: int
    submitted: int
    in_progress: int
    completed: int
    recent_requests: list[RequestOut]
