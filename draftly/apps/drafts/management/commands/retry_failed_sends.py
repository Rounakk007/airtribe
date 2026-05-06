"""
Management command: retry failed draft sends with exponential backoff.

Cron schedule: */5 * * * * python manage.py retry_failed_sends
"""

import logging

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.drafts.models import Draft, SendAttempt
from apps.drafts.services.send_service import retry_failed_sends

logger = logging.getLogger(__name__)
User = get_user_model()


class Command(BaseCommand):
    """Retry all retryable failed sends across all users."""

    help = "Retry failed draft sends with exponential backoff (run every 5 minutes via cron)"

    def handle(self, *args, **options) -> None:
        """
        Find all users with retryable failed send attempts and retry each.

        Logs the total number of retries attempted and how many succeeded.
        """
        user_ids = (
            SendAttempt.objects.filter(
                draft__status=Draft.Status.APPROVED,
                success=False,
                is_retryable=True,
            )
            .values_list("draft__user_id", flat=True)
            .distinct()
        )

        total_retried = 0
        total_succeeded = 0

        for user_id in user_ids:
            try:
                user = User.objects.get(pk=user_id)
            except User.DoesNotExist:
                continue

            result = retry_failed_sends(user)
            total_retried += result["retried"]
            total_succeeded += result["succeeded"]
            logger.info(
                "User %s: retried=%d, succeeded=%d",
                user_id,
                result["retried"],
                result["succeeded"],
            )

        summary = f"Retry run complete — attempted: {total_retried}, succeeded: {total_succeeded}"
        self.stdout.write(self.style.SUCCESS(summary))
        logger.info(summary)
