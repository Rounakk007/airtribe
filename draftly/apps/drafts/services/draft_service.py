"""
Draft generation pipeline: fetch style → generate draft → persist.
"""

import logging

from apps.drafts.models import Draft
from apps.drafts.services.claude_service import analyse_user_style, generate_draft
from apps.emails.models import Email
from apps.emails.services.gmail_service import fetch_sent_emails

logger = logging.getLogger(__name__)


def generate_draft_for_email(user, email_id: str, tone: str) -> Draft:
    """
    Full pipeline: analyse writing style from sent mail, generate a reply
    draft for the given email, and persist it as a Draft record.

    Args:
        user: Authenticated User instance.
        email_id: UUID string of the target Email record.
        tone: Requested tone — must match a Draft.Tone choice.

    Returns:
        The newly created Draft instance (status=generated).

    Raises:
        Email.DoesNotExist: If no email with that id belongs to this user.
        anthropic.RateLimitError: Propagated from claude_service.
        anthropic.APITimeoutError: Propagated from claude_service.
    """
    email_obj = Email.objects.get(pk=email_id, user=user)

    sent_emails = fetch_sent_emails(user)
    if sent_emails:
        style_summary = analyse_user_style(sent_emails)
    else:
        style_summary = "Write in a clear, professional tone."
        logger.info("No sent emails found for user %s; using default style.", user.pk)

    email_dict = {
        "subject": email_obj.subject,
        "sender": email_obj.sender,
        "body": email_obj.body,
    }
    draft_body = generate_draft(email_dict, style_summary, tone)

    draft = Draft.objects.create(
        user=user,
        email=email_obj,
        tone=tone,
        generated_body=draft_body,
        status=Draft.Status.GENERATED,
    )
    logger.info("Draft %s created for email %s (tone=%s)", draft.pk, email_id, tone)
    return draft
