from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class AuthorizationState(StrEnum):
    NOT_EVALUATED = "not_evaluated"
    METADATA_ONLY = "metadata_only"
    AUTHORIZED = "authorized"
    RESTRICTED = "restricted"
    IGNORED = "ignored"
    BLOCKED = "blocked"
    ARCHIVED = "archived"


class ConversationType(StrEnum):
    INDIVIDUAL = "individual"
    GROUP = "group"
    UNKNOWN = "unknown"


class ClassificationSource(StrEnum):
    WHATSAPP_NATIVE_GROUPS_FILTER = "whatsapp_native_groups_filter"
    WHATSAPP_NATIVE_GROUPS_FILTER_TITLE_FALLBACK = "whatsapp_native_groups_filter_title_fallback"
    EXPLICIT_DOM_ATTRIBUTE = "explicit_dom_attribute"
    AMBIGUOUS_IDENTITY_RECONCILIATION = "ambiguous_identity_reconciliation"
    LEGACY_BOOLEAN_COMPATIBILITY = "legacy_boolean_compatibility"
    MANUAL_DECLARATION = "manual_declaration"
    UNRESOLVED = "unresolved"


class ClassificationConfidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    NONE = "none"


class DomainType(StrEnum):
    RECRUITMENT = "recruitment"
    LEGAL = "legal"
    FISCAL = "fiscal"
    PERSONAL = "personal"
    OTHER = "other"


class SubjectStatus(StrEnum):
    NEW = "new"
    TRIAGE = "triage"
    ANALYSIS = "analysis"
    WAITING_APPROVAL = "waiting_approval"
    WAITING_RESPONSE = "waiting_response"
    FOLLOW_UP_SCHEDULED = "follow_up_scheduled"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    CANCELLED = "cancelled"


class PriorityLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IngestionStatus(StrEnum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


conversation_participants = Table(
    "conversation_participants",
    Base.metadata,
    Column("conversation_id", ForeignKey("conversations.id"), primary_key=True),
    Column("contact_id", ForeignKey("contacts.id"), primary_key=True),
)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
    )


class Contact(TimestampMixin, Base):
    __tablename__ = "contacts"
    __table_args__ = (
        UniqueConstraint(
            "source_channel",
            "external_id",
            name="uq_contact_source_external",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    display_name: Mapped[str] = mapped_column(String(160), index=True)
    phone_number: Mapped[str | None] = mapped_column(
        String(32),
        unique=True,
        nullable=True,
    )
    source_channel: Mapped[str] = mapped_column(
        String(40),
        default="manual",
        index=True,
    )
    external_id: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        index=True,
    )
    authorization_state: Mapped[AuthorizationState] = mapped_column(
        Enum(AuthorizationState),
        default=AuthorizationState.NOT_EVALUATED,
    )
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False)

    conversations: Mapped[list[Conversation]] = relationship(
        secondary=conversation_participants,
        back_populates="participants",
    )
    sent_messages: Mapped[list[Message]] = relationship(back_populates="sender")


class Conversation(TimestampMixin, Base):
    __tablename__ = "conversations"
    __table_args__ = (
        UniqueConstraint(
            "source_channel",
            "external_id",
            name="uq_conversation_source_external",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    source_channel: Mapped[str] = mapped_column(
        String(40),
        default="manual",
        index=True,
    )
    external_id: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), index=True)

    # Legacy compatibility field. It remains until the dedicated migration
    # and deprecation cycle are completed.
    is_group: Mapped[bool] = mapped_column(Boolean, default=False)

    conversation_type: Mapped[ConversationType] = mapped_column(
        Enum(ConversationType),
        default=ConversationType.UNKNOWN,
        index=True,
    )
    classification_source: Mapped[ClassificationSource] = mapped_column(
        Enum(ClassificationSource),
        default=ClassificationSource.UNRESOLVED,
        index=True,
    )
    classification_confidence: Mapped[ClassificationConfidence] = mapped_column(
        Enum(ClassificationConfidence),
        default=ClassificationConfidence.NONE,
        index=True,
    )

    authorization_state: Mapped[AuthorizationState] = mapped_column(
        Enum(AuthorizationState),
        default=AuthorizationState.METADATA_ONLY,
    )
    unread_count: Mapped[int] = mapped_column(Integer, default=0)
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        index=True,
    )
    discovered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
    )

    participants: Mapped[list[Contact]] = relationship(
        secondary=conversation_participants,
        back_populates="conversations",
    )
    messages: Mapped[list[Message]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
    )
    subjects: Mapped[list[Subject]] = relationship(back_populates="conversation")


class Message(TimestampMixin, Base):
    __tablename__ = "messages"
    __table_args__ = (
        UniqueConstraint(
            "source_channel",
            "external_id",
            name="uq_message_source_external",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    source_channel: Mapped[str] = mapped_column(
        String(40),
        default="manual",
        index=True,
    )
    external_id: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        index=True,
    )
    conversation_id: Mapped[str] = mapped_column(
        ForeignKey("conversations.id"),
        index=True,
    )
    sender_contact_id: Mapped[str | None] = mapped_column(
        ForeignKey("contacts.id"),
        nullable=True,
        index=True,
    )
    message_type: Mapped[str] = mapped_column(String(40), default="text")
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), default="", index=True)
    revision: Mapped[int] = mapped_column(Integer, default=1)
    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        index=True,
    )
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
    )
    edited_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)

    conversation: Mapped[Conversation] = relationship(back_populates="messages")
    sender: Mapped[Contact | None] = relationship(back_populates="sent_messages")
    versions: Mapped[list[MessageVersion]] = relationship(
        back_populates="message",
        cascade="all, delete-orphan",
        order_by="MessageVersion.revision",
    )


class MessageVersion(Base):
    __tablename__ = "message_versions"
    __table_args__ = (
        UniqueConstraint(
            "message_id",
            "revision",
            name="uq_message_revision",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    message_id: Mapped[str] = mapped_column(
        ForeignKey("messages.id"),
        index=True,
    )
    revision: Mapped[int] = mapped_column(Integer)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), index=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
    )

    message: Mapped[Message] = relationship(back_populates="versions")


class Subject(TimestampMixin, Base):
    __tablename__ = "subjects"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    title: Mapped[str] = mapped_column(String(220), index=True)
    domain: Mapped[DomainType] = mapped_column(Enum(DomainType), index=True)
    status: Mapped[SubjectStatus] = mapped_column(
        Enum(SubjectStatus),
        default=SubjectStatus.NEW,
        index=True,
    )
    priority: Mapped[PriorityLevel] = mapped_column(
        Enum(PriorityLevel),
        default=PriorityLevel.MEDIUM,
        index=True,
    )
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )
    conversation_id: Mapped[str | None] = mapped_column(
        ForeignKey("conversations.id"),
        nullable=True,
        index=True,
    )
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)

    conversation: Mapped[Conversation | None] = relationship(back_populates="subjects")


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    connector_name: Mapped[str] = mapped_column(String(80), index=True)
    status: Mapped[IngestionStatus] = mapped_column(
        Enum(IngestionStatus),
        default=IngestionStatus.RUNNING,
        index=True,
    )
    discovered_conversations: Mapped[int] = mapped_column(Integer, default=0)
    imported_messages: Mapped[int] = mapped_column(Integer, default=0)
    duplicate_messages: Mapped[int] = mapped_column(Integer, default=0)
    updated_messages: Mapped[int] = mapped_column(Integer, default=0)
    skipped_messages: Mapped[int] = mapped_column(Integer, default=0)
    error_count: Mapped[int] = mapped_column(Integer, default=0)
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    entity_type: Mapped[str] = mapped_column(String(80), index=True)
    entity_id: Mapped[str] = mapped_column(String(36), index=True)
    action: Mapped[str] = mapped_column(String(80), index=True)
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        index=True,
    )
