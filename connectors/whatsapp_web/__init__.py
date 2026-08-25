"""Read-only WhatsApp Web connector.

This package intentionally exposes no send/reply API. Authentication state must
remain outside version control.
"""

from .config import WhatsAppWebSettings
from .connector import AuthenticationRequiredError, PlaywrightWhatsAppConnector
from .selectors import WhatsAppDomSelectors

__all__ = [
    "AuthenticationRequiredError",
    "PlaywrightWhatsAppConnector",
    "WhatsAppDomSelectors",
    "WhatsAppWebSettings",
]
