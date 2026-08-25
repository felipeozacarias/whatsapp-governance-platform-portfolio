from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from connectors.base import (
    ConversationConnector,
    NormalizedConversation,
    NormalizedMessage,
)

from ..models import (
    AuthorizationState,
    ClassificationConfidence,
    ClassificationSource,
    Contact,
    Conversation,
    ConversationType,
    IngestionRun,
    IngestionStatus,
    Message,
    MessageVersion,
)
from .audit import write_audit


@dataclass(frozen=True, slots=True)
class IngestionPolicy:
    allowlist: frozenset[str] = field(default_factory=frozenset)
    blocklist: frozenset[str] = field(default_factory=frozenset)
    default_state: AuthorizationState = AuthorizationState.METADATA_ONLY

    def state_for(self, item: NormalizedConversation) -> AuthorizationState:
        if item.external_id in self.blocklist or item.title in self.blocklist:
            return AuthorizationState.BLOCKED
        if item.external_id in self.allowlist or item.title in self.allowlist:
            return AuthorizationState.AUTHORIZED
        return self.default_state


@dataclass(frozen=True, slots=True)
class IngestionResult:
    run_id: str
    discovered_conversations: int
    imported_messages: int
    duplicate_messages: int
    updated_messages: int
    skipped_messages: int
    errors: tuple[str, ...]


def _message_hash(item: NormalizedMessage) -> str:
    payload = json.dumps(
        {
            "content": item.content,
            "deleted": item.is_deleted,
            "message_type": item.message_type,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _conversation_classification(
    item: NormalizedConversation,
) -> tuple[
    ConversationType,
    ClassificationSource,
    ClassificationConfidence,
]:
    return (
        ConversationType(item.conversation_type.value),
        ClassificationSource(item.classification_source.value),
        ClassificationConfidence(item.classification_confidence.value),
    )


def _upsert_conversation(
    db: Session,
    item: NormalizedConversation,
    policy: IngestionPolicy,
) -> Conversation:
    conversation = db.scalar(
        select(Conversation).where(
            Conversation.source_channel == item.source,
            Conversation.external_id == item.external_id,
        )
    )
    policy_state = policy.state_for(item)
    (
        conversation_type,
        classification_source,
        classification_confidence,
    ) = _conversation_classification(item)

    if conversation is None:
        conversation = Conversation(
            source_channel=item.source,
            external_id=item.external_id,
            title=item.title,
            is_group=item.is_group is True,
            conversation_type=conversation_type,
            classification_source=classification_source,
            classification_confidence=classification_confidence,
            authorization_state=policy_state,
            unread_count=item.unread_count,
            last_activity_at=item.last_activity_at,
        )
        db.add(conversation)
        db.flush()
        write_audit(
            db,
            entity_type="conversation",
            entity_id=conversation.id,
            action="discovered",
            details={
                "source": item.source,
                "external_id": item.external_id,
                "conversation_type": conversation_type.value,
                "classification_source": classification_source.value,
                "classification_confidence": classification_confidence.value,
            },
        )
        return conversation

    conversation.title = item.title

    # Legacy compatibility bridge: UNKNOWN must not erase a previously
    # known boolean value before the dedicated schema migration/deprecation.
    if item.is_group is not None:
        conversation.is_group = item.is_group

    conversation.conversation_type = conversation_type
    conversation.classification_source = classification_source
    conversation.classification_confidence = classification_confidence
    conversation.unread_count = item.unread_count
    conversation.last_activity_at = item.last_activity_at

    if policy_state in {
        AuthorizationState.AUTHORIZED,
        AuthorizationState.BLOCKED,
    }:
        conversation.authorization_state = policy_state

    return conversation


def _upsert_sender(
    db: Session,
    item: NormalizedMessage,
) -> Contact | None:
    if not item.sender_external_id:
        return None

    contact = db.scalar(
        select(Contact).where(
            Contact.source_channel == item.source,
            Contact.external_id == item.sender_external_id,
        )
    )

    if contact is None:
        contact = Contact(
            source_channel=item.source,
            external_id=item.sender_external_id,
            display_name=(item.sender_display_name or "Contato não identificado"),
            authorization_state=AuthorizationState.NOT_EVALUATED,
        )
        db.add(contact)
        db.flush()
    elif item.sender_display_name:
        contact.display_name = item.sender_display_name

    return contact


def _ingest_message(
    db: Session,
    item: NormalizedMessage,
    conversation: Conversation,
) -> str:
    content_hash = _message_hash(item)
    message = db.scalar(
        select(Message).where(
            Message.source_channel == item.source,
            Message.external_id == item.external_id,
        )
    )
    sender = _upsert_sender(db, item)

    if message is None:
        message = Message(
            source_channel=item.source,
            external_id=item.external_id,
            conversation=conversation,
            sender=sender,
            message_type=item.message_type,
            content=item.content,
            content_hash=content_hash,
            revision=1,
            sent_at=item.sent_at,
            observed_at=item.observed_at,
            edited_at=item.edited_at,
            is_deleted=item.is_deleted,
        )
        db.add(message)
        db.flush()
        db.add(
            MessageVersion(
                message_id=message.id,
                revision=1,
                content=item.content,
                content_hash=content_hash,
                is_deleted=item.is_deleted,
                observed_at=item.observed_at,
            )
        )
        write_audit(
            db,
            entity_type="message",
            entity_id=message.id,
            action="imported",
            details={
                "source": item.source,
                "external_id": item.external_id,
            },
        )
        return "imported"

    if message.content_hash == content_hash:
        message.observed_at = item.observed_at
        return "duplicate"

    message.revision += 1
    message.content = item.content
    message.content_hash = content_hash
    message.message_type = item.message_type
    message.observed_at = item.observed_at
    message.edited_at = item.edited_at
    message.is_deleted = item.is_deleted
    message.sender = sender

    db.add(
        MessageVersion(
            message_id=message.id,
            revision=message.revision,
            content=item.content,
            content_hash=content_hash,
            is_deleted=item.is_deleted,
            observed_at=item.observed_at,
        )
    )
    write_audit(
        db,
        entity_type="message",
        entity_id=message.id,
        action="version_created",
        details={
            "revision": message.revision,
            "deleted": item.is_deleted,
        },
    )
    return "updated"


async def ingest_connector_snapshot(
    db: Session,
    connector: ConversationConnector,
    policy: IngestionPolicy,
) -> IngestionResult:
    run = IngestionRun(connector_name=connector.name)
    db.add(run)
    db.flush()

    errors: list[str] = []
    imported = duplicates = updated = skipped = 0

    try:
        discovered_items = await connector.discover_conversations()
        conversations = {
            item.external_id: _upsert_conversation(
                db,
                item,
                policy,
            )
            for item in discovered_items
        }
        run.discovered_conversations = len(discovered_items)

        async for item in connector.stream_messages():
            conversation = conversations.get(item.conversation_external_id)

            if conversation is None:
                errors.append(f"Unknown conversation: {item.conversation_external_id}")
                skipped += 1
                continue

            if conversation.authorization_state != AuthorizationState.AUTHORIZED:
                skipped += 1
                continue

            outcome = _ingest_message(
                db,
                item,
                conversation,
            )

            if outcome == "imported":
                imported += 1
            elif outcome == "duplicate":
                duplicates += 1
            else:
                updated += 1

        run.status = IngestionStatus.COMPLETED

    except Exception as exc:
        run.status = IngestionStatus.FAILED
        errors.append(f"{type(exc).__name__}: {exc}")

    finally:
        run.imported_messages = imported
        run.duplicate_messages = duplicates
        run.updated_messages = updated
        run.skipped_messages = skipped
        run.error_count = len(errors)
        run.details_json = json.dumps(
            {"errors": errors},
            ensure_ascii=False,
        )
        run.finished_at = datetime.now(UTC)
        db.commit()

    return IngestionResult(
        run_id=run.id,
        discovered_conversations=run.discovered_conversations,
        imported_messages=imported,
        duplicate_messages=duplicates,
        updated_messages=updated,
        skipped_messages=skipped,
        errors=tuple(errors),
    )
