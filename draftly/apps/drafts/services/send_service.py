"""
Draft lifecycle service: approve, edit, reject, send, and retry failed sends.

All business logic for state transitions lives here. Views delegate to these
functions and handle only request/response concerns.
"""

import base64
import logging
import uuid
from datetime import timedelta
from email.mime.text import MIMEText

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from apps.accounts.services.gmail_oauth import refresh_access_token
from apps.drafts.models import Draft, SendAttempt, SentEmail
from apps.emails.models import Email

logger = logging.getLogger(__name__)


def approve_draft(user, draft_id: str) -> Draft:
    """
    Approve a generated draft, marking it ready to send.

    Args:
        user: Authenticated User instance.
        draft_id: UUID string of the target Draft.

    Returns:
        Updated Draft with status=approved.

    Raises:
        Draft.DoesNotExist: If draft not found or not owned by user.
        ValueError: If draft is already approved, rejected, or sent.
    """
    draft = Draft.objects.get(pk=draft_id, user=user)

    if draft.status == Draft.Status.APPROVED:
        raise ValueError("Draft is already approved.")
    if draft.status == Draft.Status.REJECTED:
        raise ValueError("Cannot approve a rejected draft.")
    if draft.status == Draft.Status.SENT:
        raise ValueError("Cannot approve a draft that has already been sent.")

    draft.status = Draft.Status.APPROVED
    draft.approved_at = timezone.now()
    draft.save(update_fields=["status", "approved_at", "updated_at"])
    logger.info("Draft %s approved by user %s.", draft.pk, user.pk)
    return draft


def edit_draft(user, draft_id: str, new_body: str) -> Draft:
    """
    Edit the draft body and auto-approve it in one step.

    Args:
        user: Authenticated User instance.
        draft_id: UUID string of the target Draft.
        new_body: The user's edited reply text.

    Returns:
        Updated Draft with edited_body set and status=approved.

    Raises:
        Draft.DoesNotExist: If draft not found or not owned by user.
        ValueError: If draft cannot be edited in its current state.
    """
    draft = Draft.objects.get(pk=draft_id, user=user)

    if draft.status == Draft.Status.APPROVED:
        raise ValueError("Draft is already approved.")
    if draft.status == Draft.Status.REJECTED:
        raise ValueError("Cannot edit a rejected draft.")
    if draft.status == Draft.Status.SENT:
        raise ValueError("Cannot edit a draft that has already been sent.")

    draft.edited_body = new_body
    draft.status = Draft.Status.APPROVED
    draft.approved_at = timezone.now()
    draft.save(update_fields=["edited_body", "status", "approved_at", "updated_at"])
    logger.info("Draft %s edited and approved by user %s.", draft.pk, user.pk)
    return draft


def reject_draft(user, draft_id: str) -> Draft:
    """
    Reject a pending or generated draft.

    Args:
        user: Authenticated User instance.
        draft_id: UUID string of the target Draft.

    Returns:
        Updated Draft with status=rejected.

    Raises:
        Draft.DoesNotExist: If draft not found or not owned by user.
        ValueError: If draft is already approved, rejected, or sent.
    """
    draft = Draft.objects.get(pk=draft_id, user=user)

    if draft.status == Draft.Status.APPROVED:
        raise ValueError("Cannot reject an approved draft.")
    if draft.status == Draft.Status.REJECTED:
        raise ValueError("Draft is already rejected.")
    if draft.status == Draft.Status.SENT:
        raise ValueError("Cannot reject a draft that has already been sent.")

    draft.status = Draft.Status.REJECTED
    draft.rejected_at = timezone.now()
    draft.save(update_fields=["status", "rejected_at", "updated_at"])
    logger.info("Draft %s rejected by user %s.", draft.pk, user.pk)
    return draft


def send_draft(user, draft_id: str) -> SentEmail:
    """
    Send an approved draft via Gmail.

    Idempotent: if the draft has already been sent, returns the existing
    SentEmail record without making another Gmail API call.

    Args:
        user: Authenticated User instance.
        draft_id: UUID string of the target Draft.

    Returns:
        SentEmail record (new or existing).

    Raises:
        Draft.DoesNotExist: If draft not found or not owned by user.
        ValueError: If draft is not in approved status.
        RuntimeError: If the Gmail send fails after a token-refresh retry.
    """
    draft = Draft.objects.select_related("email").get(pk=draft_id, user=user)

    try:
        existing = draft.sent_email
        logger.info("Draft %s already sent — returning existing SentEmail.", draft.pk)
        return existing
    except SentEmail.DoesNotExist:
        pass

    if draft.status != Draft.Status.APPROVED:
        if draft.status in (Draft.Status.PENDING, Draft.Status.GENERATED):
            raise ValueError("Draft must be approved before sending.")
        if draft.status == Draft.Status.REJECTED:
            raise ValueError("Cannot send a rejected draft.")
        if draft.status == Draft.Status.SENT:
            raise ValueError("Draft has already been sent.")

    final_body = draft.edited_body if draft.edited_body else draft.generated_body
    draft.final_body = final_body
    draft.save(update_fields=["final_body", "updated_at"])

    idempotency_key = str(uuid.uuid4())

    try:
        gmail_message_id = _send_via_gmail(user, draft, final_body, idempotency_key)
    except Exception as exc:
        SendAttempt.objects.create(draft=draft, success=False, error_message=str(exc))
        logger.error("Send failed for draft %s: %s", draft.pk, exc)
        raise

    SendAttempt.objects.create(draft=draft, success=True)

    sent = SentEmail.objects.create(
        user=user,
        draft=draft,
        gmail_message_id=gmail_message_id,
        thread_id=draft.email.thread_id,
        idempotency_key=idempotency_key,
    )

    draft.status = Draft.Status.SENT
    draft.save(update_fields=["status", "updated_at"])
    Email.objects.filter(pk=draft.email_id).update(is_replied=True)

    logger.info("Draft %s sent as Gmail message %s.", draft.pk, gmail_message_id)
    return sent


def retry_failed_sends(user) -> dict:
    """
    Retry approved drafts that have failed send attempts and are due for retry.

    Uses exponential backoff: next retry delay = 2^attempt_number minutes.
    Stops retrying after MAX_SEND_RETRIES (from settings, default 3).

    Args:
        user: User instance whose failed sends should be retried.

    Returns:
        dict with keys "retried" (int) and "succeeded" (int).
    """
    max_retries = getattr(settings, "MAX_SEND_RETRIES", 3)
    now = timezone.now()

    retryable = (
        SendAttempt.objects.filter(
            draft__user=user,
            draft__status=Draft.Status.APPROVED,
            success=False,
            is_retryable=True,
            attempt_number__lte=max_retries,
        )
        .filter(Q(next_retry_at__isnull=True) | Q(next_retry_at__lte=now))
        .select_related("draft__email")
    )

    seen_draft_ids: set = set()
    retried = 0
    succeeded = 0

    for attempt in retryable:
        if attempt.draft_id in seen_draft_ids:
            continue
        seen_draft_ids.add(attempt.draft_id)
        retried += 1

        try:
            send_draft(user, str(attempt.draft_id))
            attempt.is_retryable = False
            attempt.save(update_fields=["is_retryable"])
            succeeded += 1
            logger.info("Retry succeeded for draft %s.", attempt.draft_id)
        except Exception as exc:
            next_num = attempt.attempt_number + 1
            if next_num > max_retries:
                attempt.is_retryable = False
                logger.warning(
                    "Draft %s exhausted %d retries — giving up.", attempt.draft_id, max_retries
                )
            else:
                attempt.attempt_number = next_num
                attempt.next_retry_at = now + timedelta(minutes=2**next_num)
                logger.info(
                    "Draft %s retry %d failed (%s), next retry at %s.",
                    attempt.draft_id,
                    next_num,
                    exc,
                    attempt.next_retry_at,
                )
            attempt.save(update_fields=["attempt_number", "is_retryable", "next_retry_at"])

    return {"retried": retried, "succeeded": succeeded}


def _send_via_gmail(user, draft: Draft, body: str, idempotency_key: str) -> str:
    """
    Build an RFC 2822 message and deliver it via the Gmail API.

    Retries once after refreshing the access token if a 401 is returned.

    Args:
        user: Authenticated User instance.
        draft: Draft instance with `email` relation already loaded.
        body: Plaintext body to send (never logged).
        idempotency_key: UUID string written as a message header for dedup tracking.

    Returns:
        The Gmail message ID string returned by the API.

    Raises:
        RuntimeError: If the send fails after the token-refresh retry.
    """
    from apps.emails.services.gmail_service import _get_credentials  # noqa: PLC0415

    def _build_service():
        return build("gmail", "v1", credentials=_get_credentials(user))

    def _build_raw() -> str:
        subject = draft.email.subject
        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"
        msg = MIMEText(body, "plain", "utf-8")
        msg["To"] = draft.email.sender
        msg["Subject"] = subject
        if draft.email.message_id_header:
            msg["In-Reply-To"] = draft.email.message_id_header
            msg["References"] = draft.email.message_id_header
        msg["X-Idempotency-Key"] = idempotency_key
        return base64.urlsafe_b64encode(msg.as_bytes()).decode()

    def _execute(service):
        return (
            service.users()
            .messages()
            .send(userId="me", body={"raw": _build_raw(), "threadId": draft.email.thread_id})
            .execute()
        )

    service = _build_service()
    try:
        result = _execute(service)
    except HttpError as exc:
        if exc.resp.status == 401:
            logger.warning("Token expired during send for draft %s — refreshing.", draft.pk)
            refresh_access_token(user.pk)
            result = _execute(_build_service())
        else:
            raise RuntimeError(f"Gmail API error: {exc}") from exc

    return result["id"]
