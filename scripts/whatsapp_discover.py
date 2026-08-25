"""Discover WhatsApp Web conversation metadata without printing private titles."""

from __future__ import annotations

import asyncio
from collections import Counter

from connectors.base import ConversationType
from connectors.whatsapp_web import AuthenticationRequiredError, PlaywrightWhatsAppConnector


async def main() -> None:
    connector = PlaywrightWhatsAppConnector()

    try:
        conversations = await connector.discover_conversations()
    except AuthenticationRequiredError as exc:
        raise SystemExit(f"Autenticação necessária: {exc}") from exc

    type_counts = Counter(item.conversation_type for item in conversations)
    unread_conversations = sum(item.unread_count > 0 for item in conversations)
    total_unread = sum(item.unread_count for item in conversations)
    ambiguous = sum(item.conversation_type is ConversationType.UNKNOWN for item in conversations)

    print(f"Conversas descobertas: {len(conversations)}")
    print(f"Grupos: {type_counts[ConversationType.GROUP]}")
    print(f"Individuais: {type_counts[ConversationType.INDIVIDUAL]}")
    print(f"Desconhecidas: {type_counts[ConversationType.UNKNOWN]}")
    print(f"Com mensagens não lidas: {unread_conversations}")
    print(f"Total de mensagens não lidas: {total_unread}")
    print(f"Classificações ambíguas: {ambiguous}")
    print("Nenhum título, número ou conteúdo de mensagem foi exibido.")


if __name__ == "__main__":
    asyncio.run(main())
