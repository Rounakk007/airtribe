"""
Notification and token health service for the accounts application.

Proactively refreshes Gmail tokens expiring within 24 hours and returns
a health status dict used by both the status API and the management command.
"""

import logging
from datetime import timedelta

from django.utils import timezone

logger = logging.getLogger(__name__)


def check_token_health(user) -> dict:
    """
    Check the health of a user's Gmail OAuth token and refresh if expiring soon.

    Attempts a proactive refresh when the token expires within 24 hours.
    Marks the token invalid if the refresh fails.

    Args:
        user: User instance with a potential `gmail_token` relation.

    Returns:
        dict with keys:
            "status": "valid" | "refreshed" | "expired" | "not_connected"
            "expires_at": datetime or None
    """
    from apps.accounts.models import GmailToken  # noqa: PLC0415
    from apps.accounts.services.gmail_oauth import refresh_access_token  # noqa: PLC0415

    try:
        token = user.gmail_token
    except GmailToken.DoesNotExist:
        return {"status": "not_connected", "expires_at": None}

    if not token.is_valid:
        return {"status": "expired", "expires_at": token.token_expiry}

    expiry = token.token_expiry
    if expiry and expiry <= timezone.now() + timedelta(hours=24):
        try:
            refresh_access_token(user.pk)
            token.refresh_from_db()
            logger.info("Proactively refreshed token for user %s.", user.pk)
            return {"status": "refreshed", "expires_at": token.token_expiry}
        except Exception as exc:
            token.is_valid = False
            token.save(update_fields=["is_valid"])
            logger.warning("Token refresh failed for user %s: %s", user.pk, exc)
            return {"status": "expired", "expires_at": token.token_expiry}

    return {"status": "valid", "expires_at": expiry}
