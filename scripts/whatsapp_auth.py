"""Open a private local WhatsApp Web profile for manual QR authentication.

Run only on the user's own Windows machine. The profile directory is ignored by
Git and may contain sensitive session data.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from playwright.async_api import async_playwright


async def main() -> None:
    profile_dir = Path("playwright/.auth/whatsapp-profile")
    profile_dir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as playwright:
        context = await playwright.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://web.whatsapp.com/", wait_until="domcontentloaded")
        print("Escaneie o QR Code, aguarde o WhatsApp carregar e pressione Enter aqui.")
        await asyncio.to_thread(input)
        await context.close()


if __name__ == "__main__":
    asyncio.run(main())
