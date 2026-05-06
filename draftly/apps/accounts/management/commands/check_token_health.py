"""
Management command: check and proactively refresh expiring Gmail tokens.

Cron schedule: 0 */6 * * * python manage.py check_token_health
"""

import logging

from django.core.management.base import BaseCommand

from apps.accounts.services.notification_service import check_token_health

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """Check Gmail token health for all connected users and refresh if needed."""

    help = "Refresh Gmail tokens expiring within 24 hours (run every 6 hours via cron)"

    def handle(self, *args, **options) -> None:
        """
        Iterate over all users with a connected Gmail token and call
        check_token_health() for each. Logs result status per user (never PII).
        """
        from apps.accounts.models import GmailToken  # noqa: PLC0415

        tokens = GmailToken.objects.filter(is_valid=True).select_related("user")

        valid = refreshed = expired = 0

        for token in tokens:
            result = check_token_health(token.user)
            status = result["status"]

            if status == "valid":
                valid += 1
            elif status == "refreshed":
                refreshed += 1
            else:
                expired += 1

            logger.info("Token health for user %s: %s", token.user_id, status)

        summary = (
            f"Token health check complete — "
            f"valid: {valid}, refreshed: {refreshed}, expired: {expired}"
        )
        self.stdout.write(self.style.SUCCESS(summary))
        logger.info(summary)
