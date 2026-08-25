import asyncio
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import func, select

from apps.api.app.database import Database
from apps.api.app.models import (
    AuthorizationState,
    Conversation,
    Message,
    MessageVersion,
)
from apps.api.app.models import (
    ClassificationConfidence as DbClassificationConfidence,
)
from apps.api.app.models import (
    ClassificationSource as DbClassificationSource,
)
from apps.api.app.models import (
    ConversationType as DbConversationType,
)
from apps.api.app.services.ingestion import (
    IngestionPolicy,
    ingest_connector_snapshot,
)
from connectors.base import (
    ClassificationConfidence,
    ClassificationSource,
    ConversationConnector,
    ConversationType,
    NormalizedConversation,
    NormalizedMessage,
)


class SnapshotConnector(ConversationConnector):
    name = "snapshot"

    def __init__(
        self,
        content: str | None = "Mensagem original",
        deleted: bool = False,
        conversation_type: ConversationType = ConversationType.INDIVIDUAL,
        classification_source: ClassificationSource = (
            ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER
        ),
        classification_confidence: ClassificationConfidence = (ClassificationConfidence.HIGH),
    ) -> None:
        self.content = content
        self.deleted = deleted
        self.conversation_type = conversation_type
        self.classification_source = classification_source
        self.classification_confidence = classification_confidence

    async def discover_conversations(
        self,
    ) -> list[NormalizedConversation]:
        return [
            NormalizedConversation(
                source=self.name,
                external_id="conversation-1",
                title="Recrutadora QA",
                is_group=None,
                last_activity_at=datetime(
                    2026,
                    8,
                    6,
                    12,
                    tzinfo=UTC,
                ),
                conversation_type=self.conversation_type,
                classification_source=self.classification_source,
                classification_confidence=(self.classification_confidence),
            )
        ]

    async def stream_messages(
        self,
    ) -> AsyncIterator[NormalizedMessage]:
        yield NormalizedMessage(
            source=self.name,
            external_id="message-1",
            conversation_external_id="conversation-1",
            sender_external_id="contact-1",
            sender_display_name="Recrutadora QA",
            message_type="text",
            content=self.content,
            sent_at=datetime(
                2026,
                8,
                6,
                12,
                tzinfo=UTC,
            ),
            is_deleted=self.deleted,
        )

    async def healthcheck(self) -> bool:
        return True


def _database(
    tmp_path: Path,
) -> Database:
    database = Database(f"sqlite:///{tmp_path / 'ingestion.db'}")
    database.create_all()
    return database


def test_ingestion_is_idempotent_and_preserves_versions(
    tmp_path: Path,
) -> None:
    async def scenario() -> None:
        database = _database(tmp_path)

        with database.session_factory() as db:
            policy = IngestionPolicy(allowlist=frozenset({"conversation-1"}))

            first = await ingest_connector_snapshot(
                db,
                SnapshotConnector(),
                policy,
            )
            second = await ingest_connector_snapshot(
                db,
                SnapshotConnector(),
                policy,
            )
            edited = await ingest_connector_snapshot(
                db,
                SnapshotConnector(content="Mensagem corrigida"),
                policy,
            )
            deleted = await ingest_connector_snapshot(
                db,
                SnapshotConnector(
                    content=None,
                    deleted=True,
                ),
                policy,
            )

            assert first.imported_messages == 1
            assert second.duplicate_messages == 1
            assert edited.updated_messages == 1
            assert deleted.updated_messages == 1

            message = db.scalar(select(Message).where(Message.external_id == "message-1"))

            assert message is not None
            assert message.revision == 3
            assert message.is_deleted is True

            version_count = db.scalar(
                select(func.count())
                .select_from(MessageVersion)
                .where(MessageVersion.message_id == message.id)
            )

            assert version_count == 3

        database.engine.dispose()

    asyncio.run(scenario())


def test_ingestion_persists_explicit_classification(
    tmp_path: Path,
) -> None:
    async def scenario() -> None:
        database = _database(tmp_path)

        with database.session_factory() as db:
            policy = IngestionPolicy()

            result = await ingest_connector_snapshot(
                db,
                SnapshotConnector(
                    conversation_type=ConversationType.GROUP,
                    classification_source=(ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER),
                    classification_confidence=(ClassificationConfidence.HIGH),
                ),
                policy,
            )

            conversation = db.scalar(
                select(Conversation).where(Conversation.external_id == "conversation-1")
            )

            assert result.discovered_conversations == 1
            assert conversation is not None
            assert conversation.is_group is True
            assert conversation.conversation_type is DbConversationType.GROUP
            assert (
                conversation.classification_source
                is DbClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER
            )
            assert conversation.classification_confidence is DbClassificationConfidence.HIGH

        database.engine.dispose()

    asyncio.run(scenario())


def test_unknown_classification_does_not_overwrite_legacy_boolean(
    tmp_path: Path,
) -> None:
    async def scenario() -> None:
        database = _database(tmp_path)

        with database.session_factory() as db:
            policy = IngestionPolicy()

            await ingest_connector_snapshot(
                db,
                SnapshotConnector(
                    conversation_type=ConversationType.GROUP,
                ),
                policy,
            )

            await ingest_connector_snapshot(
                db,
                SnapshotConnector(
                    conversation_type=ConversationType.UNKNOWN,
                    classification_source=(ClassificationSource.UNRESOLVED),
                    classification_confidence=(ClassificationConfidence.NONE),
                ),
                policy,
            )

            conversation = db.scalar(
                select(Conversation).where(Conversation.external_id == "conversation-1")
            )

            assert conversation is not None
            assert conversation.is_group is True
            assert conversation.conversation_type is DbConversationType.UNKNOWN
            assert conversation.classification_source is DbClassificationSource.UNRESOLVED

        database.engine.dispose()

    asyncio.run(scenario())


def test_metadata_only_and_blocked_conversations_do_not_import_content(
    tmp_path: Path,
) -> None:
    async def scenario() -> None:
        database = _database(tmp_path)

        with database.session_factory() as db:
            policy = IngestionPolicy(blocklist=frozenset({"conversation-1"}))

            result = await ingest_connector_snapshot(
                db,
                SnapshotConnector(),
                policy,
            )

            conversation = db.scalar(
                select(Conversation).where(Conversation.external_id == "conversation-1")
            )
            message_count = db.scalar(select(func.count()).select_from(Message))

            assert conversation is not None
            assert conversation.authorization_state == AuthorizationState.BLOCKED
            assert result.skipped_messages == 1
            assert message_count == 0

        database.engine.dispose()

    asyncio.run(scenario())
