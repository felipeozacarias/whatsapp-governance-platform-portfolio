from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WhatsAppDomSelectors:
    """Selector contract isolated because WhatsApp Web markup changes frequently."""

    app_ready: str = '[data-qa="whatsapp-ready"], #pane-side'
    qr_code: str = '[data-testid="qrcode"], canvas[aria-label*="QR"]'
    chat_list: str = '[data-testid="chat-list"]'
    filter_tab: str = '[data-testid="filter-button"] button[role="tab"]'

    conversation_row_fixture: str = '[data-qa="conversation-row"]'
    conversation_row_live: str = '[data-testid="chat-list"] [data-testid="cell-frame-container"]'
    conversation_row_fallback: str = '#pane-side [role="listitem"]'

    conversation_title: str = (
        '[data-qa="conversation-title"], [data-testid="cell-frame-title"], [title][dir="auto"]'
    )
    conversation_unread: str = '[data-qa="conversation-unread"], [data-testid="icon-unread-count"]'
    message_row: str = '[data-qa="message-row"], [data-id][role="row"]'
    message_content: str = '[data-qa="message-content"], [data-testid="msg-container"]'
    message_sender: str = '[data-qa="message-sender"]'
