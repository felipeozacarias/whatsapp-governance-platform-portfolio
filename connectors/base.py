from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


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
    UNRESOLVED = "unresolved"


class ClassificationConfidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class NormalizedConversation:
    source: str
    external_id: str
    title: str
    is_group: bool | None
    last_activity_at: datetime
    unread_count: int = 0
    conversation_type: ConversationType = ConversationType.UNKNOWN
    classification_source: ClassificationSource = ClassificationSource.UNRESOLVED
    classification_confidence: ClassificationConfidence = ClassificationConfidence.NONE
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.conversation_type is ConversationType.GROUP:
            if self.is_group is False:
                raise ValueError("GROUP conversation cannot have is_group=False.")
            if self.is_group is None:
                object.__setattr__(self, "is_group", True)
            return

        if self.conversation_type is ConversationType.INDIVIDUAL:
            if self.is_group is True:
                raise ValueError("INDIVIDUAL conversation cannot have is_group=True.")
            if self.is_group is None:
                object.__setattr__(self, "is_group", False)
            return

        if self.is_group is None:
            return

        inferred_type = ConversationType.GROUP if self.is_group else ConversationType.INDIVIDUAL
        object.__setattr__(self, "conversation_type", inferred_type)

        if self.classification_source is ClassificationSource.UNRESOLVED:
            object.__setattr__(
                self,
                "classification_source",
                ClassificationSource.LEGACY_BOOLEAN_COMPATIBILITY,
            )

        if self.classification_confidence is ClassificationConfidence.NONE:
            object.__setattr__(
                self,
                "classification_confidence",
                ClassificationConfidence.MEDIUM,
            )


@dataclass(frozen=True, slots=True)
class NormalizedMessage:
    source: str
    external_id: str
    conversation_external_id: str
    sender_external_id: str | None
    sender_display_name: str | None
    message_type: str
    content: str | None
    sent_at: datetime
    observed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    is_deleted: bool = False
    edited_at: datetime | None = None
    metadata: dict[str, str] = field(default_factory=dict)


class ConversationConnector(ABC):
    name: str
    read_only: bool = True

    @abstractmethod
    async def discover_conversations(self) -> list[NormalizedConversation]:
        raise NotImplementedError

    @abstractmethod
    def stream_messages(self) -> AsyncIterator[NormalizedMessage]:
        raise NotImplementedError

    @abstractmethod
    async def healthcheck(self) -> bool:
        raise NotImplementedError
