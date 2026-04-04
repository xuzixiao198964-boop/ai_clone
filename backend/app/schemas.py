from datetime import datetime
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):
    code: int = 200
    message: str = "success"
    data: Optional[T] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


class AppException(Exception):
    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


# ── Auth ──────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: Optional[str] = ""


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


# ── User ──────────────────────────────────────────────────────────────

class UserResponse(BaseModel):
    id: str
    username: str
    email: Optional[str] = None
    nickname: str
    avatar: Optional[str] = None
    status: str
    role: str
    onboarding_completed: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserUpdateRequest(BaseModel):
    nickname: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


# ── Personality ───────────────────────────────────────────────────────

class PersonalityTestSubmit(BaseModel):
    answers: list[dict]


class PersonalityProfileResponse(BaseModel):
    id: str
    user_id: str
    dimensions: Optional[dict] = None
    core_tags: str
    taboos: str
    version: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PersonalityProfileUpdate(BaseModel):
    dimensions: Optional[dict] = None
    core_tags: Optional[str] = None
    taboos: Optional[str] = None


class PersonalitySceneCreate(BaseModel):
    scene_name: str
    config: dict


class PersonalitySceneUpdate(BaseModel):
    scene_name: Optional[str] = None
    config: Optional[dict] = None


class PersonalitySceneResponse(BaseModel):
    id: str
    scene_name: str
    config: Optional[dict] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Conversation ──────────────────────────────────────────────────────

class ConversationCreate(BaseModel):
    title: Optional[str] = "New Chat"
    scene: Optional[str] = "daily"


class ConversationResponse(BaseModel):
    id: str
    title: str
    scene: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageCreate(BaseModel):
    content: str


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    emotion: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Memory ────────────────────────────────────────────────────────────

class MemoryCreate(BaseModel):
    memory_type: str
    content: str
    importance: Optional[int] = 3
    source: Optional[str] = "manual"
    is_private: Optional[bool] = False


class MemoryUpdate(BaseModel):
    content: Optional[str] = None
    importance: Optional[int] = None
    is_private: Optional[bool] = None


class MemoryResponse(BaseModel):
    id: str
    user_id: str
    memory_type: str
    content: str
    importance: int
    source: str
    is_private: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MemorySearch(BaseModel):
    query: str
    memory_type: Optional[str] = None
    limit: int = 10


# ── Knowledge: Person ─────────────────────────────────────────────────

class PersonCreate(BaseModel):
    name: str
    relation_type: str
    closeness: Optional[int] = 3
    description: Optional[str] = None
    interaction_style: Optional[str] = None


class PersonUpdate(BaseModel):
    name: Optional[str] = None
    relation_type: Optional[str] = None
    closeness: Optional[int] = None
    description: Optional[str] = None
    interaction_style: Optional[str] = None


class PersonResponse(BaseModel):
    id: str
    user_id: str
    name: str
    relation_type: str
    closeness: int
    description: Optional[str] = None
    interaction_style: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Knowledge: Event ──────────────────────────────────────────────────

class EventCreate(BaseModel):
    title: str
    event_date: Optional[str] = None
    category: str
    description: Optional[str] = None
    significance: Optional[int] = 3


class EventUpdate(BaseModel):
    title: Optional[str] = None
    event_date: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    significance: Optional[int] = None


class EventResponse(BaseModel):
    id: str
    user_id: str
    title: str
    event_date: Optional[str] = None
    category: str
    description: Optional[str] = None
    significance: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Knowledge: Preference ────────────────────────────────────────────

class PreferenceCreate(BaseModel):
    category: str
    item: str
    attitude: Optional[str] = "neutral"
    reason: Optional[str] = None


class PreferenceUpdate(BaseModel):
    category: Optional[str] = None
    item: Optional[str] = None
    attitude: Optional[str] = None
    reason: Optional[str] = None


class PreferenceResponse(BaseModel):
    id: str
    user_id: str
    category: str
    item: str
    attitude: str
    reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Knowledge: Opinion ───────────────────────────────────────────────

class OpinionCreate(BaseModel):
    topic: str
    domain: Optional[str] = None
    stance: str
    arguments: Optional[str] = None
    sensitivity: Optional[str] = "public"


class OpinionUpdate(BaseModel):
    topic: Optional[str] = None
    domain: Optional[str] = None
    stance: Optional[str] = None
    arguments: Optional[str] = None
    sensitivity: Optional[str] = None


class OpinionResponse(BaseModel):
    id: str
    user_id: str
    topic: str
    domain: Optional[str] = None
    stance: str
    arguments: Optional[str] = None
    sensitivity: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Emotion ───────────────────────────────────────────────────────────

class EmotionAnalyzeRequest(BaseModel):
    text: str


class EmotionResponse(BaseModel):
    emotion_type: str
    intensity: float
    confidence: float
    trigger: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class EmotionRecordResponse(BaseModel):
    id: str
    user_id: str
    emotion_type: str
    intensity: float
    confidence: float
    trigger: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmotionTrendResponse(BaseModel):
    records: list[EmotionRecordResponse]
    period: str


# ── Proactive ─────────────────────────────────────────────────────────

class ProactiveSettingsUpdate(BaseModel):
    rule_type: str
    config: dict
    is_active: Optional[bool] = True


class ProactiveRuleResponse(BaseModel):
    id: str
    rule_type: str
    config: Optional[dict] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ProactiveMessageResponse(BaseModel):
    id: str
    content: str
    status: str
    scheduled_at: datetime
    sent_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ── Growth ────────────────────────────────────────────────────────────

class SnapshotCreate(BaseModel):
    label: str


class SnapshotResponse(BaseModel):
    id: str
    label: str
    personality_data: Optional[dict] = None
    memory_count: int
    knowledge_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CapsuleCreate(BaseModel):
    content: str
    capsule_type: Optional[str] = "self"
    target_person: Optional[str] = None
    unlock_date: datetime


class CapsuleResponse(BaseModel):
    id: str
    content: str
    capsule_type: str
    target_person: Optional[str] = None
    unlock_date: datetime
    is_unlocked: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GrowthArchiveResponse(BaseModel):
    snapshots: list[SnapshotResponse]
    personality_changes: list[dict]


# ── Ethics ────────────────────────────────────────────────────────────

class WillUpdate(BaseModel):
    action: str
    trigger_type: str
    trigger_days: Optional[int] = 365
    is_active: Optional[bool] = False
    legal_notice_accepted: Optional[bool] = False


class WillResponse(BaseModel):
    id: str
    action: str
    trigger_type: str
    trigger_days: int
    is_active: bool
    legal_notice_accepted: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HeirCreate(BaseModel):
    name: str
    contact: str
    access_level: Optional[str] = "normal"
    priority: Optional[int] = 1


class HeirUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None
    access_level: Optional[str] = None
    priority: Optional[int] = None


class HeirResponse(BaseModel):
    id: str
    name: str
    contact: str
    access_level: str
    priority: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Data ──────────────────────────────────────────────────────────────

class DataImportResponse(BaseModel):
    id: str
    file_name: str
    file_type: str
    file_size: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ── Admin ─────────────────────────────────────────────────────────────

class AdminUserResponse(BaseModel):
    id: str
    username: str
    email: Optional[str] = None
    nickname: str
    status: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminUserStatusUpdate(BaseModel):
    status: str


class ApiKeyCreate(BaseModel):
    name: str
    permissions: Optional[dict] = None
    expires_at: Optional[datetime] = None


class ApiKeyResponse(BaseModel):
    id: str
    name: str
    is_active: bool
    permissions: Optional[dict] = None
    created_at: datetime
    expires_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ApiKeyCreateResponse(BaseModel):
    id: str
    name: str
    raw_key: str
    is_active: bool
    permissions: Optional[dict] = None
    created_at: datetime
    expires_at: Optional[datetime] = None


class AuditLogResponse(BaseModel):
    id: str
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    detail: Optional[dict] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ── System Config ────────────────────────────────────────────────────

class SystemConfigResponse(BaseModel):
    id: str
    key: str
    value: str
    category: str
    label: str
    description: str
    is_secret: bool
    sort_order: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SystemConfigUpdateItem(BaseModel):
    key: str
    value: str


class SystemConfigBatchUpdate(BaseModel):
    items: list[SystemConfigUpdateItem]
