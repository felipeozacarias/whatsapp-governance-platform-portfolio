from __future__ import annotations

from collections.abc import AsyncIterator
from time import monotonic

from playwright.async_api import BrowserContext, Page, Playwright, async_playwright

from connectors.base import ConversationConnector, NormalizedConversation, NormalizedMessage

from .config import WhatsAppWebSettings
from .extractor import WhatsAppWebExtractor
from .selectors import WhatsAppDomSelectors


class AuthenticationRequiredError(RuntimeError):
    pass


class PlaywrightWhatsAppConnector(ConversationConnector):
    """Read-only connector with governed conversation-type classification."""

    name = "whatsapp_web"
    read_only = True

    def __init__(
        self,
        settings: WhatsAppWebSettings | None = None,
        selectors: WhatsAppDomSelectors | None = None,
    ) -> None:
        self.settings = settings or WhatsAppWebSettings()
        self.extractor = WhatsAppWebExtractor(selectors)

    async def _open(self) -> tuple[Playwright, BrowserContext, Page]:
        self.settings.ensure_private_directories()
        manager = await async_playwright().start()
        context = await manager.chromium.launch_persistent_context(
            user_data_dir=str(self.settings.profile_dir),
            headless=self.settings.headless,
            channel=self.settings.browser_channel,
            executable_path=self.settings.executable_path,
        )
        page = context.pages[0] if context.pages else await context.new_page()
        page.set_default_timeout(self.settings.timeout_ms)
        page.set_default_navigation_timeout(self.settings.navigation_timeout_ms)
        await page.goto(self.settings.base_url, wait_until="domcontentloaded")
        return manager, context, page

    async def _ensure_authenticated(self, page: Page) -> None:
        deadline = monotonic() + (self.settings.startup_timeout_ms / 1000)

        while monotonic() < deadline:
            if await self.extractor.is_authenticated(page):
                return

            if await self.extractor.has_qr_code(page):
                raise AuthenticationRequiredError(
                    "WhatsApp Web requires QR authentication in the private local profile."
                )

            await page.wait_for_timeout(self.settings.state_poll_interval_ms)

        raise RuntimeError("WhatsApp Web did not reach a known read-only state.")

    async def discover_conversations(self) -> list[NormalizedConversation]:
        manager, context, page = await self._open()
        try:
            await self._ensure_authenticated(page)

            tabs = await self.extractor.filter_tabs(page)
            selected = [item for item in tabs if item.selected]
            all_tabs = [item for item in tabs if item.kind == "all"]
            group_tabs = [item for item in tabs if item.kind == "groups"]

            if len(all_tabs) != 1 or len(group_tabs) != 1:
                rows = await self.extractor.snapshot_conversation_rows(page)
                return self.extractor.classify_rows(
                    rows,
                    [],
                    groups_filter_verified=False,
                )

            original_index = selected[0].index if len(selected) == 1 else all_tabs[0].index

            await self.extractor.select_filter(page, all_tabs[0].index)
            all_first = await self.extractor.collect_current_filter_rows(
                page,
                self.settings,
            )

            await self.extractor.select_filter(page, group_tabs[0].index)
            groups = await self.extractor.collect_current_filter_rows(
                page,
                self.settings,
            )

            await self.extractor.select_filter(page, all_tabs[0].index)
            all_second = await self.extractor.collect_current_filter_rows(
                page,
                self.settings,
            )

            all_merged = self.extractor.merge_collections(
                all_first,
                all_second,
            )

            await self.extractor.select_filter(page, original_index)

            groups_filter_verified = groups.stable

            return self.extractor.classify_rows(
                list(all_merged.rows),
                list(groups.rows),
                groups_filter_verified=groups_filter_verified,
            )
        finally:
            await context.close()
            await manager.stop()

    async def stream_messages(self) -> AsyncIterator[NormalizedMessage]:
        manager, context, page = await self._open()
        try:
            await self._ensure_authenticated(page)
            for message in await self.extractor.extract_visible_messages(page):
                yield message
        finally:
            await context.close()
            await manager.stop()

    async def healthcheck(self) -> bool:
        manager, context, page = await self._open()
        try:
            await self._ensure_authenticated(page)
            return True
        except Exception:
            return False
        finally:
            await context.close()
            await manager.stop()
