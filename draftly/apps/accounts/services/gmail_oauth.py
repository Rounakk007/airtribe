"""
Gmail OAuth2 service layer for Draftly.

Handles the full OAuth2 lifecycle: building the authorization URL, exchanging
the authorization code for tokens, refreshing expired access tokens, and
revoking access. All token persistence is delegated to the GmailToken model
which handles encryption transparently.
"""

import base64
import hashlib
import json
import logging
import os
import re
from typing import Any

import requests
from django.conf import settings
from google_auth_oauthlib.flow import Flow

logger = logging.getLogger(__name__)

# Google OAuth2 endpoints
TOKEN_URI = "https://oauth2.googleapis.com/token"
REVOKE_URI = "https://oauth2.googleapis.com/revoke"


def _build_flow() -> Flow:
    """
    Build a google_auth_oauthlib Flow from Django settings.

    Returns:
        A configured Flow instance ready to generate an authorization URL
        or exchange an authorization code.
    """
    client_config = {
        "web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": TOKEN_URI,
            "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
        }
    }
    flow = Flow.from_client_config(
        client_config,
        scopes=settings.GMAIL_SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )
    return flow


def _generate_pkce_pair() -> tuple[str, str]:
    """Return (code_verifier, code_challenge) for a PKCE S256 flow."""
    code_verifier = re.sub(r"[^a-zA-Z0-9\-._~]", "", base64.urlsafe_b64encode(os.urandom(40)).decode())
    digest = hashlib.sha256(code_verifier.encode()).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return code_verifier, code_challenge


def _encode_state(user_id: int, code_verifier: str) -> str:
    """Encode user_id and PKCE code_verifier into the OAuth state param."""
    payload = json.dumps({"user_id": user_id, "cv": code_verifier})
    return base64.urlsafe_b64encode(payload.encode()).decode()


def _decode_state(state: str) -> tuple[int, str]:
    """
    Decode the OAuth state param.

    Returns:
        (user_id, code_verifier)

    Raises:
        ValueError: if the state cannot be decoded or fields are missing.
    """
    try:
        # Add padding if needed
        padded = state + "=" * (-len(state) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded.encode()).decode())
        return int(payload["user_id"]), payload["cv"]
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid OAuth state parameter: {exc}") from exc


def get_authorization_url(user_id: int) -> str:
    """
    Build the Gmail OAuth2 authorization URL for the given user.

    Encodes the user_id in the state parameter to enable CSRF protection
    and user identification during the callback.

    Args:
        user_id: Primary key of the user initiating the OAuth flow.

    Returns:
        The full Google OAuth2 authorization URL to redirect the user to.
    """
    code_verifier, code_challenge = _generate_pkce_pair()
    state = _encode_state(user_id, code_verifier)
    flow = _build_flow()
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
        code_challenge=code_challenge,
        code_challenge_method="S256",
    )
    logger.info("Generated Gmail authorization URL for user_id=%s", user_id)
    return auth_url


def handle_oauth_callback(code: str, state: str) -> dict[str, Any]:
    """
    Exchange the authorization code for access/refresh tokens and persist them.

    Decodes the state to identify the user, calls Google's token endpoint,
    then saves encrypted tokens in the GmailToken model (creating or updating).

    Args:
        code: Authorization code returned by Google in the callback query params.
        state: Encoded state string returned by Google; contains the user_id.

    Returns:
        A dict with keys: success (bool), user_id (int), scopes (list[str]).

    Raises:
        ValueError: if the state parameter is invalid.
        RuntimeError: if the token exchange with Google fails.
    """
    # Avoid circular import — models rely on encryption which is independent
    from apps.accounts.models import GmailToken, User  # noqa: PLC0415

    user_id, code_verifier = _decode_state(state)

    flow = _build_flow()
    try:
        flow.fetch_token(code=code, code_verifier=code_verifier)
    except Exception as exc:
        logger.error("Token exchange failed for user_id=%s: %s", user_id, exc)
        raise RuntimeError(f"Failed to exchange authorization code: {exc}") from exc

    credentials = flow.credentials

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist as exc:
        raise ValueError(f"User with id={user_id} not found.") from exc

    token_obj, _ = GmailToken.objects.get_or_create(user=user)
    token_obj.set_tokens(
        access_token=credentials.token,
        refresh_token=credentials.refresh_token or token_obj.get_decrypted_refresh_token
        if token_obj.pk and token_obj.refresh_token
        else credentials.refresh_token,
    )
    token_obj.token_expiry = credentials.expiry
    token_obj.scopes = ",".join(credentials.scopes or settings.GMAIL_SCOPES)
    token_obj.is_valid = True
    token_obj.save()

    logger.info("Gmail tokens saved for user_id=%s", user_id)
    return {
        "success": True,
        "user_id": user_id,
        "scopes": token_obj.scopes_list,
    }


def refresh_access_token(user_id: int) -> str:
    """
    Use the stored refresh token to obtain a new access token from Google.

    Updates the GmailToken record with the new encrypted access token and
    expiry. Marks the token as invalid if the refresh fails.

    Args:
        user_id: Primary key of the user whose token should be refreshed.

    Returns:
        The new plaintext access token string.

    Raises:
        GmailToken.DoesNotExist: if no token record exists for the user.
        RuntimeError: if Google rejects the refresh request.
    """
    from apps.accounts.models import GmailToken  # noqa: PLC0415

    token_obj = GmailToken.objects.get(user_id=user_id)
    refresh_token = token_obj.get_decrypted_refresh_token

    payload = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }

    response = requests.post(TOKEN_URI, data=payload, timeout=10)

    if not response.ok:
        logger.error(
            "Token refresh failed for user_id=%s: %s %s",
            user_id,
            response.status_code,
            response.text,
        )
        token_obj.is_valid = False
        token_obj.save(update_fields=["is_valid", "updated_at"])
        raise RuntimeError(
            f"Failed to refresh access token for user_id={user_id}: {response.text}"
        )

    data = response.json()
    new_access_token: str = data["access_token"]

    token_obj.update_access_token(new_access_token)
    token_obj.is_valid = True

    if "expires_in" in data:
        from datetime import timezone, timedelta  # noqa: PLC0415
        from django.utils import timezone as dj_tz  # noqa: PLC0415
        token_obj.token_expiry = dj_tz.now() + timedelta(seconds=data["expires_in"])

    token_obj.save(update_fields=["access_token", "token_expiry", "is_valid", "updated_at"])
    logger.info("Access token refreshed for user_id=%s", user_id)
    return new_access_token


def revoke_token(user_id: int) -> None:
    """
    Revoke Gmail OAuth2 access and remove the token record from the database.

    Calls Google's token revocation endpoint with the stored refresh token,
    then deletes the GmailToken row regardless of the revocation HTTP response
    (to ensure local cleanup even if the token is already expired).

    Args:
        user_id: Primary key of the user whose Gmail access should be revoked.

    Raises:
        GmailToken.DoesNotExist: if no token record exists for the user.
    """
    from apps.accounts.models import GmailToken  # noqa: PLC0415

    token_obj = GmailToken.objects.get(user_id=user_id)
    refresh_token = token_obj.get_decrypted_refresh_token

    try:
        response = requests.post(
            REVOKE_URI,
            params={"token": refresh_token},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        if response.ok:
            logger.info("Gmail token revoked at Google for user_id=%s", user_id)
        else:
            logger.warning(
                "Google revocation returned %s for user_id=%s; proceeding with local deletion.",
                response.status_code,
                user_id,
            )
    except requests.RequestException as exc:
        logger.warning(
            "Network error during token revocation for user_id=%s: %s. Deleting locally.",
            user_id,
            exc,
        )

    token_obj.delete()
    logger.info("GmailToken record deleted for user_id=%s", user_id)
