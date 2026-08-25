from collections.abc import AsyncIterator
from datetime import UTC, datetime

from .base import ConversationConnector, NormalizedConversation, NormalizedMessage


class MockConnector(ConversationConnector):
    name = "mock"

    async def discover_conversations(self) -> list[NormalizedConversation]:
        return [
            NormalizedConversation(
                source=self.name,
                external_id="mock-conversation-1",
                title="Conversa fictícia",
                is_group=False,
                last_activity_at=datetime.now(UTC),
            )
        ]

    async def stream_messages(self) -> AsyncIterator[NormalizedMessage]:
        yield NormalizedMessage(
            source=self.name,
            external_id="mock-message-1",
            conversation_external_id="mock-conversation-1",
            sender_external_id="mock-contact-1",
            sender_display_name="Contato fictício",
            message_type="text",
            content="Mensagem fictícia para teste do contrato do conector.",
            sent_at=datetime.now(UTC),
        )

    async def healthcheck(self) -> bool:
        return True
