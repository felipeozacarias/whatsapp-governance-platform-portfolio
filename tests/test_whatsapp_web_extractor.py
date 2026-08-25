import asyncio
import shutil
from datetime import UTC, datetime
from pathlib import Path

from playwright.async_api import async_playwright

from connectors.base import (
    ClassificationConfidence,
    ClassificationSource,
    ConversationType,
)
from connectors.whatsapp_web.extractor import (
    ConversationRowSnapshot,
    FilterCollection,
    WhatsAppWebExtractor,
)


def _row(
    title: str,
    fingerprint: str,
    *,
    group: bool | None = None,
    avatar: bool = True,
    ambiguous: bool = False,
) -> ConversationRowSnapshot:
    return ConversationRowSnapshot(
        title=title,
        unread_count=0,
        explicit_external_id=None,
        explicit_is_group=group,
        last_activity_at=datetime.now(UTC),
        identity_fingerprint=fingerprint,
        has_avatar_identity=avatar,
        ambiguous_identity=ambiguous,
    )


def test_readonly_extractor_against_deterministic_fixture() -> None:
    async def scenario() -> None:
        fixture = Path("tests/fixtures/whatsapp_web_readonly.html").read_text(encoding="utf-8")
        async with async_playwright() as playwright:
            executable_path = shutil.which("chromium") or shutil.which("google-chrome")
            launch_options: dict[str, object] = {"headless": True}
            if executable_path:
                launch_options["executable_path"] = executable_path
                launch_options["args"] = ["--no-sandbox"]
            browser = await playwright.chromium.launch(**launch_options)
            page = await browser.new_page()
            await page.set_content(fixture)
            extractor = WhatsAppWebExtractor()

            conversations = await extractor.extract_conversations(page)
            messages = await extractor.extract_visible_messages(page)
            await browser.close()

        assert [item.external_id for item in conversations] == [
            "chat-recruiter",
            "group-qa",
        ]
        assert conversations[0].conversation_type is ConversationType.INDIVIDUAL
        assert conversations[1].conversation_type is ConversationType.GROUP
        assert conversations[1].is_group is True
        assert len(messages) == 2

    asyncio.run(scenario())


def test_fingerprint_classifies_same_title_conversations_independently() -> None:
    extractor = WhatsAppWebExtractor()

    all_rows = [
        _row("Duplicado", "fp-a"),
        _row("Duplicado", "fp-b"),
    ]
    group_rows = [
        _row("Duplicado", "fp-b"),
    ]

    result = extractor.classify_rows(
        all_rows,
        group_rows,
        groups_filter_verified=True,
    )

    assert result[0].conversation_type is ConversationType.UNKNOWN
    assert result[1].conversation_type is ConversationType.GROUP


def test_unique_title_fallback_handles_avatar_identity_change() -> None:
    extractor = WhatsAppWebExtractor()

    all_rows = [_row("Grupo único", "all-avatar-fp")]
    group_rows = [_row("Grupo único", "group-avatar-fp")]

    result = extractor.classify_rows(
        all_rows,
        group_rows,
        groups_filter_verified=True,
    )

    assert result[0].conversation_type is ConversationType.GROUP
    assert (
        result[0].classification_source
        is ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER_TITLE_FALLBACK
    )
    assert result[0].classification_confidence is ClassificationConfidence.MEDIUM


def test_ambiguous_identity_stays_unknown() -> None:
    extractor = WhatsAppWebExtractor()

    result = extractor.classify_rows(
        [_row("Ambígua", "same-fp", ambiguous=True)],
        [],
        groups_filter_verified=True,
    )

    assert result[0].conversation_type is ConversationType.UNKNOWN
    assert result[0].classification_source is ClassificationSource.AMBIGUOUS_IDENTITY_RECONCILIATION


def test_merge_collections_deduplicates_by_fingerprint() -> None:
    extractor = WhatsAppWebExtractor()

    first = FilterCollection(
        rows=(
            _row("A", "fp-a"),
            _row("B", "fp-b"),
        ),
        stable=True,
        passes=2,
    )
    second = FilterCollection(
        rows=(
            _row("B", "fp-b"),
            _row("C", "fp-c"),
        ),
        stable=True,
        passes=2,
    )

    merged = extractor.merge_collections(first, second)

    assert len(merged.rows) == 3
    assert merged.fingerprints == {"fp-a", "fp-b", "fp-c"}
