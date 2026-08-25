from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class WhatsAppWebSettings:
    profile_dir: Path = Path("playwright/.auth/whatsapp-profile")
    base_url: str = "https://web.whatsapp.com/"
    headless: bool = False
    timeout_ms: int = 20_000
    navigation_timeout_ms: int = 60_000
    startup_timeout_ms: int = 300_000
    state_poll_interval_ms: int = 2_000
    list_scroll_pause_ms: int = 650
    list_scroll_step_ratio: float = 0.50
    list_max_scroll_steps: int = 400
    browser_channel: str | None = None
    executable_path: str | None = None

    def ensure_private_directories(self) -> None:
        self.profile_dir.mkdir(parents=True, exist_ok=True)
