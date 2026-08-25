from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import cast

from playwright.async_api import Locator, Page

from connectors.base import (
    ClassificationConfidence,
    ClassificationSource,
    ConversationType,
    NormalizedConversation,
    NormalizedMessage,
)

from .config import WhatsAppWebSettings
from .selectors import WhatsAppDomSelectors


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _stable_fallback_id(prefix: str, *parts: str) -> str:
    payload = "|".join(part.strip().casefold() for part in parts)
    return f"{prefix}-{_digest(payload)[:24]}"


def _normalize_title(value: str) -> str:
    return " ".join(value.casefold().strip().split())


def _parse_unread_count(value: str | None) -> int:
    if not value:
        return 0
    digits = re.sub(r"\D", "", value)
    return int(digits) if digits else 0


async def _first_text(locator: Locator) -> str | None:
    if await locator.count() == 0:
        return None
    value = (await locator.first.inner_text()).strip()
    return value or None


async def _attribute(locator: Locator, name: str) -> str | None:
    value = await locator.get_attribute(name)
    return value.strip() if value else None


@dataclass(frozen=True, slots=True)
class ConversationRowSnapshot:
    title: str
    unread_count: int
    explicit_external_id: str | None
    explicit_is_group: bool | None
    last_activity_at: datetime
    identity_fingerprint: str = ""
    has_avatar_identity: bool = False
    ambiguous_identity: bool = False

    @property
    def normalized_title(self) -> str:
        return _normalize_title(self.title)


@dataclass(frozen=True, slots=True)
class FilterTabSnapshot:
    index: int
    kind: str | None
    label: str
    selected: bool


@dataclass(frozen=True, slots=True)
class FilterCollection:
    rows: tuple[ConversationRowSnapshot, ...]
    stable: bool
    passes: int

    @property
    def fingerprints(self) -> set[str]:
        return {row.identity_fingerprint for row in self.rows}


class WhatsAppWebExtractor:
    source = "whatsapp_web"

    def __init__(self, selectors: WhatsAppDomSelectors | None = None) -> None:
        self.selectors = selectors or WhatsAppDomSelectors()

    async def is_authenticated(self, page: Page) -> bool:
        return await page.locator(self.selectors.app_ready).count() > 0

    async def has_qr_code(self, page: Page) -> bool:
        return await page.locator(self.selectors.qr_code).count() > 0

    async def is_syncing(self, page: Page) -> bool:
        body = page.locator("body")
        if await body.count() == 0:
            return False
        text = await body.inner_text()
        return "suas mensagens estão sendo baixadas" in text.casefold()

    async def _conversation_rows(self, page: Page) -> Locator:
        fixture_rows = page.locator(self.selectors.conversation_row_fixture)
        if await fixture_rows.count() > 0:
            return fixture_rows

        live_rows = page.locator(self.selectors.conversation_row_live)
        if await live_rows.count() > 0:
            return live_rows

        return page.locator(self.selectors.conversation_row_fallback)

    async def filter_tabs(self, page: Page) -> list[FilterTabSnapshot]:
        if await page.locator(self.selectors.filter_tab).count() == 0:
            return []

        raw = cast(
            list[dict[str, object]],
            await page.locator(self.selectors.filter_tab).evaluate_all(
                """
                (tabs) => {
                    const normalize = (value) =>
                        String(value || "")
                            .normalize("NFD")
                            .replace(/[\\u0300-\\u036f]/g, "")
                            .replace(/\\s+/g, " ")
                            .trim()
                            .toLowerCase();

                    const classify = (tab) => {
                        const values = [
                            tab.innerText,
                            tab.textContent,
                            tab.getAttribute("aria-label"),
                            tab.getAttribute("title")
                        ];

                        for (const node of tab.querySelectorAll("*")) {
                            values.push(node.innerText);
                            values.push(node.textContent);
                            values.push(node.getAttribute?.("aria-label"));
                            values.push(node.getAttribute?.("title"));
                        }

                        const normalized = values.map(normalize).filter(Boolean);

                        if (
                            normalized.some(
                                (value) =>
                                    value === "grupos"
                                    || value === "groups"
                                    || value.startsWith("grupos ")
                                    || value.startsWith("groups ")
                            )
                        ) {
                            return "groups";
                        }

                        if (
                            normalized.some(
                                (value) =>
                                    value === "tudo"
                                    || value === "todas"
                                    || value === "todos"
                                    || value === "all"
                                    || value.startsWith("tudo ")
                                    || value.startsWith("todas ")
                                    || value.startsWith("todos ")
                                    || value.startsWith("all ")
                            )
                        ) {
                            return "all";
                        }

                        if (
                            normalized.some(
                                (value) =>
                                    value === "nao lidas"
                                    || value === "nao lidos"
                                    || value === "unread"
                                    || value.startsWith("nao lidas ")
                                    || value.startsWith("nao lidos ")
                                    || value.startsWith("unread ")
                            )
                        ) {
                            return "unread";
                        }

                        if (
                            normalized.some(
                                (value) =>
                                    value === "favoritos"
                                    || value === "favorites"
                                    || value.startsWith("favoritos ")
                                    || value.startsWith("favorites ")
                            )
                        ) {
                            return "favorites";
                        }

                        return null;
                    };

                    return tabs.map((tab, index) => ({
                        index,
                        kind: classify(tab),
                        label: normalize(
                            tab.innerText
                            || tab.textContent
                            || tab.getAttribute("aria-label")
                            || tab.getAttribute("title")
                            || ""
                        ),
                        selected: tab.getAttribute("aria-selected") === "true"
                    }));
                }
                """
            ),
        )

        snapshots: list[FilterTabSnapshot] = []
        for item in raw:
            index_value = item["index"]
            if not isinstance(index_value, int):
                raise TypeError("WhatsApp filter index must be an integer.")

            snapshots.append(
                FilterTabSnapshot(
                    index=index_value,
                    kind=str(item["kind"]) if item["kind"] is not None else None,
                    label=str(item["label"]),
                    selected=bool(item["selected"]),
                )
            )
        return snapshots

    async def snapshot_conversation_rows(
        self,
        page: Page,
    ) -> list[ConversationRowSnapshot]:
        rows = await self._conversation_rows(page)
        raw = cast(
            list[dict[str, object]],
            await rows.evaluate_all(
                """
                (rows) => rows.map((row) => {
                    const titleNode =
                        row.querySelector('[data-qa="conversation-title"]')
                        || row.querySelector('[data-testid="cell-frame-title"]')
                        || row.querySelector('[title][dir="auto"]');

                    const unreadNode =
                        row.querySelector('[data-qa="conversation-unread"]')
                        || row.querySelector('[data-testid="icon-unread-count"]');

                    const image = row.querySelector("img[src]");

                    return {
                        title: String(titleNode?.textContent || "").trim(),
                        unread: String(unreadNode?.textContent || "").trim(),
                        externalId:
                            row.getAttribute("data-conversation-id")
                            || row.getAttribute("data-id"),
                        isGroup: row.getAttribute("data-is-group"),
                        activity: row.getAttribute("data-last-activity"),
                        avatar: String(image?.getAttribute("src") || "")
                    };
                })
                """
            ),
        )

        snapshots: list[ConversationRowSnapshot] = []
        fingerprint_counts: Counter[str] = Counter()

        for item in raw:
            title = str(item["title"]).strip()
            if not title:
                continue

            raw_group = item["isGroup"]
            explicit_is_group: bool | None
            if raw_group == "true":
                explicit_is_group = True
            elif raw_group == "false":
                explicit_is_group = False
            else:
                explicit_is_group = None

            activity_raw = str(item["activity"]) if item["activity"] else None
            try:
                activity = (
                    datetime.fromisoformat(activity_raw) if activity_raw else datetime.now(UTC)
                )
            except ValueError:
                activity = datetime.now(UTC)

            if activity.tzinfo is None:
                activity = activity.replace(tzinfo=UTC)

            avatar = str(item["avatar"]).strip()
            normalized_title = _normalize_title(title)

            if item["externalId"]:
                identity_fingerprint = _digest(f"external:{str(item['externalId'])}")
            else:
                identity_fingerprint = _digest(f"title:{normalized_title}|avatar:{avatar}")

            fingerprint_counts[identity_fingerprint] += 1

            snapshots.append(
                ConversationRowSnapshot(
                    title=title,
                    unread_count=_parse_unread_count(str(item["unread"])),
                    explicit_external_id=(str(item["externalId"]) if item["externalId"] else None),
                    explicit_is_group=explicit_is_group,
                    last_activity_at=activity,
                    identity_fingerprint=identity_fingerprint,
                    has_avatar_identity=bool(avatar),
                )
            )

        return [
            replace(
                row,
                ambiguous_identity=(fingerprint_counts[row.identity_fingerprint] > 1),
            )
            for row in snapshots
        ]

    async def _scroll_metrics(self, page: Page) -> tuple[float, float, float]:
        raw = cast(
            dict[str, float | int],
            await page.evaluate(
                """
                () => {
                    const chatList =
                        document.querySelector('[data-testid="chat-list"]');

                    let element = chatList;

                    while (element) {
                        if (element.scrollHeight > element.clientHeight + 5) {
                            return {
                                top: element.scrollTop,
                                height: element.clientHeight,
                                scrollHeight: element.scrollHeight
                            };
                        }
                        element = element.parentElement;
                    }

                    return {top: 0, height: 0, scrollHeight: 0};
                }
                """
            ),
        )
        return float(raw["top"]), float(raw["height"]), float(raw["scrollHeight"])

    async def _set_scroll_top(self, page: Page, value: float) -> None:
        await page.evaluate(
            """
            (value) => {
                const chatList =
                    document.querySelector('[data-testid="chat-list"]');

                let element = chatList;

                while (element) {
                    if (element.scrollHeight > element.clientHeight + 5) {
                        element.scrollTop = value;
                        return;
                    }
                    element = element.parentElement;
                }
            }
            """,
            value,
        )

    @staticmethod
    def merge_collections(
        first: FilterCollection,
        second: FilterCollection,
    ) -> FilterCollection:
        merged: dict[str, ConversationRowSnapshot] = {
            row.identity_fingerprint: row for row in first.rows
        }
        for row in second.rows:
            existing = merged.get(row.identity_fingerprint)
            if existing is None:
                merged[row.identity_fingerprint] = row
                continue

            merged[row.identity_fingerprint] = replace(
                existing,
                unread_count=max(existing.unread_count, row.unread_count),
                last_activity_at=max(
                    existing.last_activity_at,
                    row.last_activity_at,
                ),
                ambiguous_identity=(existing.ambiguous_identity or row.ambiguous_identity),
            )

        return FilterCollection(
            rows=tuple(merged.values()),
            stable=first.stable or second.stable,
            passes=first.passes + second.passes,
        )

    async def collect_current_filter_rows(
        self,
        page: Page,
        settings: WhatsAppWebSettings,
    ) -> FilterCollection:
        accumulated: dict[str, ConversationRowSnapshot] = {}
        previous_size = -1
        stable_passes = 0
        passes_completed = 0

        for pass_number in range(1, 6):
            passes_completed = pass_number
            await self._set_scroll_top(page, 0)
            await page.wait_for_timeout(settings.list_scroll_pause_ms)

            bottom_checks = 0

            for _ in range(settings.list_max_scroll_steps):
                current = await self.snapshot_conversation_rows(page)

                for row in current:
                    existing = accumulated.get(row.identity_fingerprint)

                    if existing is None:
                        accumulated[row.identity_fingerprint] = row
                        continue

                    accumulated[row.identity_fingerprint] = replace(
                        existing,
                        unread_count=max(
                            existing.unread_count,
                            row.unread_count,
                        ),
                        last_activity_at=max(
                            existing.last_activity_at,
                            row.last_activity_at,
                        ),
                        ambiguous_identity=(existing.ambiguous_identity or row.ambiguous_identity),
                    )

                top, height, scroll_height = await self._scroll_metrics(page)
                if height <= 0 or scroll_height <= 0:
                    break

                at_bottom = top + height >= scroll_height - 5

                if at_bottom:
                    bottom_checks += 1
                    if bottom_checks >= 4:
                        break
                else:
                    bottom_checks = 0

                step = max(
                    height * settings.list_scroll_step_ratio,
                    250,
                )
                next_top = min(top + step, scroll_height)
                await self._set_scroll_top(page, next_top)
                await page.wait_for_timeout(settings.list_scroll_pause_ms)

            current_size = len(accumulated)

            if current_size == previous_size:
                stable_passes += 1
            else:
                stable_passes = 0

            previous_size = current_size

            if stable_passes >= 1:
                break

            await page.wait_for_timeout(settings.list_scroll_pause_ms)

        return FilterCollection(
            rows=tuple(accumulated.values()),
            stable=stable_passes >= 1,
            passes=passes_completed,
        )

    async def wait_for_selected_filter(self, page: Page, index: int) -> None:
        for _ in range(30):
            tabs = await self.filter_tabs(page)
            if index < len(tabs) and tabs[index].selected:
                return
            await page.wait_for_timeout(300)
        raise RuntimeError(f"WhatsApp filter index {index} was not selected.")

    async def select_filter(self, page: Page, index: int) -> None:
        tabs = page.locator(self.selectors.filter_tab)
        await tabs.nth(index).click()
        await self.wait_for_selected_filter(page, index)
        await page.wait_for_timeout(700)

    def classify_rows(
        self,
        all_rows: list[ConversationRowSnapshot],
        group_rows: list[ConversationRowSnapshot],
        *,
        groups_filter_verified: bool = False,
    ) -> list[NormalizedConversation]:
        group_fingerprints = {row.identity_fingerprint for row in group_rows}

        full_title_fingerprints: dict[str, set[str]] = defaultdict(set)
        group_title_fingerprints: dict[str, set[str]] = defaultdict(set)

        for row in all_rows:
            full_title_fingerprints[row.normalized_title].add(row.identity_fingerprint)

        for row in group_rows:
            group_title_fingerprints[row.normalized_title].add(row.identity_fingerprint)

        conversations: list[NormalizedConversation] = []

        for row in all_rows:
            if row.explicit_is_group is not None:
                conversation_type = (
                    ConversationType.GROUP if row.explicit_is_group else ConversationType.INDIVIDUAL
                )
                source = ClassificationSource.EXPLICIT_DOM_ATTRIBUTE
                confidence = ClassificationConfidence.HIGH

            elif row.ambiguous_identity:
                conversation_type = ConversationType.UNKNOWN
                source = ClassificationSource.AMBIGUOUS_IDENTITY_RECONCILIATION
                confidence = ClassificationConfidence.NONE

            elif groups_filter_verified and row.identity_fingerprint in group_fingerprints:
                conversation_type = ConversationType.GROUP
                source = ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER
                confidence = ClassificationConfidence.HIGH

            elif (
                groups_filter_verified
                and len(full_title_fingerprints[row.normalized_title]) == 1
                and len(
                    group_title_fingerprints.get(
                        row.normalized_title,
                        set(),
                    )
                )
                == 1
            ):
                conversation_type = ConversationType.GROUP
                source = ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER_TITLE_FALLBACK
                confidence = ClassificationConfidence.MEDIUM

            elif groups_filter_verified and row.normalized_title not in group_title_fingerprints:
                conversation_type = ConversationType.INDIVIDUAL
                source = ClassificationSource.WHATSAPP_NATIVE_GROUPS_FILTER
                confidence = ClassificationConfidence.HIGH

            elif groups_filter_verified:
                conversation_type = ConversationType.UNKNOWN
                source = ClassificationSource.AMBIGUOUS_IDENTITY_RECONCILIATION
                confidence = ClassificationConfidence.NONE

            else:
                conversation_type = ConversationType.UNKNOWN
                source = ClassificationSource.UNRESOLVED
                confidence = ClassificationConfidence.NONE

            external_id = (
                row.explicit_external_id or f"conversation-{row.identity_fingerprint[:24]}"
            )

            conversations.append(
                NormalizedConversation(
                    source=self.source,
                    external_id=external_id,
                    title=row.title,
                    is_group=None,
                    last_activity_at=row.last_activity_at,
                    unread_count=row.unread_count,
                    conversation_type=conversation_type,
                    classification_source=source,
                    classification_confidence=confidence,
                    metadata={
                        "identity_source": (
                            "dom_external_id"
                            if row.explicit_external_id
                            else (
                                "title_avatar_fingerprint"
                                if row.has_avatar_identity
                                else "title_fingerprint"
                            )
                        )
                    },
                )
            )

        return conversations

    async def extract_conversations(self, page: Page) -> list[NormalizedConversation]:
        rows = await self.snapshot_conversation_rows(page)
        return self.classify_rows(
            rows,
            [],
            groups_filter_verified=False,
        )

    async def extract_visible_messages(self, page: Page) -> list[NormalizedMessage]:
        rows = page.locator(self.selectors.message_row)
        messages: list[NormalizedMessage] = []

        for index in range(await rows.count()):
            row = rows.nth(index)
            conversation_external_id = await _attribute(row, "data-conversation-id")
            if not conversation_external_id:
                continue

            content = await _first_text(row.locator(self.selectors.message_content))
            sender_display_name = await _first_text(row.locator(self.selectors.message_sender))
            sent_at_raw = await _attribute(row, "data-sent-at")

            try:
                sent_at = datetime.fromisoformat(sent_at_raw) if sent_at_raw else datetime.now(UTC)
            except ValueError:
                sent_at = datetime.now(UTC)

            if sent_at.tzinfo is None:
                sent_at = sent_at.replace(tzinfo=UTC)

            external_id = (
                await _attribute(row, "data-message-id")
                or await _attribute(row, "data-id")
                or _stable_fallback_id(
                    "message",
                    conversation_external_id,
                    content or "",
                    sent_at.isoformat(),
                )
            )

            sender_external_id = await _attribute(row, "data-sender-id")
            message_type = await _attribute(row, "data-message-type") or "text"
            is_deleted = (await _attribute(row, "data-deleted")) == "true"
            edited_at_raw = await _attribute(row, "data-edited-at")
            edited_at = datetime.fromisoformat(edited_at_raw) if edited_at_raw else None

            if edited_at and edited_at.tzinfo is None:
                edited_at = edited_at.replace(tzinfo=UTC)

            messages.append(
                NormalizedMessage(
                    source=self.source,
                    external_id=external_id,
                    conversation_external_id=conversation_external_id,
                    sender_external_id=sender_external_id,
                    sender_display_name=sender_display_name,
                    message_type=message_type,
                    content=content,
                    sent_at=sent_at,
                    is_deleted=is_deleted,
                    edited_at=edited_at,
                    metadata={"selector_index": str(index)},
                )
            )

        return messages
