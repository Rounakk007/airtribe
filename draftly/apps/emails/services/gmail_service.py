"""
Gmail API service for fetching inbox and sent emails.

Handles credential construction, token refresh, and MIME body parsing.
"""

import base64
import logging
from datetime import datetime, timezone

from django.conf import settings
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from apps.accounts.services.gmail_oauth import refresh_access_token

logger = logging.getLogger(__name__)


def _get_credentials(user) -> Credentials:
    """Build a Credentials object from the user's stored GmailToken."""
    token = user.gmail_token
    if not token.is_valid:
        refresh_access_token(user.pk)
        token.refresh_from_db()

    expiry = None
    if token.token_expiry:
        dt = token.token_expiry
        if dt.tzinfo is not None:
            expiry = dt.replace(tzinfo=None)
        else:
            expiry = dt

    return Credentials(
        token=token.get_decrypted_access_token,
        refresh_token=token.get_decrypted_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        scopes=settings.GMAIL_SCOPES,
        expiry=expiry,
    )


def _extract_body(payload: dict) -> str:
    """Recursively extract plain-text body from a Gmail message payload."""
    mime_type = payload.get("mimeType", "")

    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")

    if mime_type.startswith("multipart/"):
        for part in payload.get("parts", []):
            text = _extract_body(part)
            if text:
                return text

    return ""


def _parse_message(msg_data: dict) -> dict:
    """Convert a raw Gmail message object into a flat dict."""
    headers = {h["name"].lower(): h["value"] for h in msg_data["payload"].get("headers", [])}
    received_ms = int(msg_data.get("internalDate", 0))
    received_at = datetime.fromtimestamp(received_ms / 1000, tz=timezone.utc)

    return {
        "gmail_message_id": msg_data["id"],
        "message_id_header": headers.get("message-id", ""),
        "thread_id": msg_data.get("threadId", ""),
        "subject": headers.get("subject", "(no subject)"),
        "sender": headers.get("from", ""),
        "snippet": msg_data.get("snippet", ""),
        "body": _extract_body(msg_data["payload"]),
        "received_at": received_at,
    }


def fetch_inbox_emails(user, max_results: int | None = None) -> list[dict]:
    """
    Fetch the most recent inbox emails for the user.

    Returns a list of parsed message dicts.
    """
    if max_results is None:
        max_results = getattr(settings, "EMAILS_TO_FETCH", 10)

    credentials = _get_credentials(user)
    service = build("gmail", "v1", credentials=credentials)

    try:
        list_resp = (
            service.users()
            .messages()
            .list(userId="me", labelIds=["INBOX"], maxResults=max_results)
            .execute()
        )
    except HttpError as exc:
        if exc.resp.status == 401:
            user.gmail_token.is_valid = False
            user.gmail_token.save(update_fields=["is_valid"])
        raise

    messages = list_resp.get("messages", [])
    results = []
    for stub in messages:
        try:
            msg_data = (
                service.users().messages().get(userId="me", id=stub["id"], format="full").execute()
            )
            results.append(_parse_message(msg_data))
        except HttpError as exc:
            logger.warning("Could not fetch message %s: %s", stub["id"], exc)

    return results


def fetch_sent_emails(user, max_results: int | None = None) -> list[dict]:
    """
    Fetch recent sent emails for writing-style analysis.

    Returns a list of parsed message dicts.
    """
    if max_results is None:
        max_results = getattr(settings, "SENT_EMAILS_TO_ANALYSE", 5)

    credentials = _get_credentials(user)
    service = build("gmail", "v1", credentials=credentials)

    try:
        list_resp = (
            service.users()
            .messages()
            .list(userId="me", labelIds=["SENT"], maxResults=max_results)
            .execute()
        )
    except HttpError as exc:
        if exc.resp.status == 401:
            user.gmail_token.is_valid = False
            user.gmail_token.save(update_fields=["is_valid"])
        raise

    messages = list_resp.get("messages", [])
    results = []
    for stub in messages:
        try:
            msg_data = (
                service.users().messages().get(userId="me", id=stub["id"], format="full").execute()
            )
            results.append(_parse_message(msg_data))
        except HttpError as exc:
            logger.warning("Could not fetch sent message %s: %s", stub["id"], exc)

    return results
