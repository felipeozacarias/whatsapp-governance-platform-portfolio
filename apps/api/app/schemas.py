from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .models import (
    AuthorizationState,
    ClassificationConfidence,
    ClassificationSource,
    ConversationType,
    DomainType,
    PriorityLevel,
    SubjectStatus,
)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ContactCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=160)
    phone_number: str | None = Field(default=None, max_length=32)
    authorization_state: AuthorizationState = AuthorizationState.NOT_EVALUATED
    is_blocked: bool = False


class ContactRead(ORMModel):
    id: str
    display_name: str
    phone_number: str | None
    authorization_state: AuthorizationState
    is_blocked: bool
    created_at: datetime
    updated_at: datetime


class ConversationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

    # Both fields are accepted during the compatibility period.
    # New clients should prefer conversation_type.
    is_group: bool | None = None
    conversation_type: ConversationType | None = None

    authorization_state: AuthorizationState = AuthorizationState.METADATA_ONLY
    participant_ids: list[str] = Field(default_factory=list)


class ConversationRead(ORMModel):
    id: str
    source_channel: str
    external_id: str | None
    title: str
    is_group: bool
    conversation_type: ConversationType
    classification_source: ClassificationSource
    classification_confidence: ClassificationConfidence
    authorization_state: AuthorizationState
    unread_count: int
    last_activity_at: datetime
    created_at: datetime
    updated_at: datetime


class SubjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=220)
    domain: DomainType
    status: SubjectStatus = SubjectStatus.NEW
    priority: PriorityLevel = PriorityLevel.MEDIUM
    summary: str | None = None
    due_at: datetime | None = None
    conversation_id: str | None = None


class SubjectRead(ORMModel):
    id: str
    title: str
    domain: DomainType
    status: SubjectStatus
    priority: PriorityLevel
    summary: str | None
    due_at: datetime | None
    conversation_id: str | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class DashboardSummary(BaseModel):
    contacts: int
    conversations: int
    messages: int
    active_subjects: int
    high_priority_subjects: int
    domains: dict[str, int]


class ConversationAuthorizationUpdate(BaseModel):
    authorization_state: AuthorizationState


class IngestionRunRead(BaseModel):
    run_id: str
    discovered_conversations: int
    imported_messages: int
    duplicate_messages: int
    updated_messages: int
    skipped_messages: int
    errors: list[str]


class ConnectorStatusRead(BaseModel):
    name: str
    read_only: bool
    configured_profile_dir: str
    live_connection_attempted: bool = False
