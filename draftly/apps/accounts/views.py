"""
API views for the accounts application.

Covers user registration, JWT-based login/logout, token refresh,
and the full Gmail OAuth2 connect/disconnect/status lifecycle.
"""

import logging

from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.serializers import GmailStatusSerializer, RegisterSerializer, UserSerializer
from apps.accounts.services.gmail_oauth import (
    get_authorization_url,
    handle_oauth_callback,
    revoke_token,
)
from apps.accounts.services.notification_service import check_token_health

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    """
    POST /api/auth/register/

    Create a new user account. No authentication required.
    Returns the created user's public profile on success.
    """

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request: Request, *args, **kwargs) -> Response:
        """
        Validate input, create the user, and return a 201 with user data.

        Args:
            request: DRF request carrying email, name, password.

        Returns:
            201 response with user data, or 400 on validation error.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


@method_decorator(ratelimit(key="ip", rate="5/m", method="POST", block=False), name="post")
class LoginView(TokenObtainPairView):
    """
    POST /api/auth/login/

    Authenticate with email + password. Returns JWT access and refresh tokens.
    Rate limited to 5 requests per minute per IP.
    """

    def post(self, request: Request, *args, **kwargs) -> Response:
        """Return 429 if rate limit exceeded, otherwise delegate to SimpleJWT."""
        if getattr(request, "limited", False):
            return Response(
                {"detail": "Too many login attempts. Please wait a minute."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        return super().post(request, *args, **kwargs)


class LogoutView(APIView):
    """
    POST /api/auth/logout/

    Blacklist the provided JWT refresh token, effectively logging the user out.
    Requires a valid access token in the Authorization header.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """
        Blacklist the refresh token supplied in the request body.

        Args:
            request: DRF request with JSON body { "refresh": "<token>" }.

        Returns:
            205 on success, 400 if the token is missing or already blacklisted.
        """
        refresh_token_str = request.data.get("refresh")
        if not refresh_token_str:
            return Response(
                {"detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token_str)
            token.blacklist()
            logger.info("User %s logged out successfully.", request.user.pk)
        except TokenError as exc:
            logger.warning("Logout failed for user %s: %s", request.user.pk, exc)
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(status=status.HTTP_205_RESET_CONTENT)


class GmailConnectView(APIView):
    """
    GET /api/auth/gmail/connect/

    Return the Google OAuth2 authorization URL for the authenticated user.
    The client should redirect the user's browser to this URL.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """
        Generate and return the Gmail OAuth2 authorization URL.

        Args:
            request: Authenticated DRF request.

        Returns:
            200 with { "authorization_url": "https://..." }.
        """
        auth_url = get_authorization_url(user_id=request.user.pk)
        logger.info("Gmail connect URL generated for user %s", request.user.pk)
        return Response({"authorization_url": auth_url}, status=status.HTTP_200_OK)


class GmailCallbackView(APIView):
    """
    GET /api/auth/gmail/callback/

    Handle the OAuth2 redirect from Google. Exchanges the authorization code
    for tokens and saves them encrypted in the database.

    Note: In a production flow the browser follows this redirect, so the
    Authorization header will not be present — the user is identified via
    the encoded state parameter instead.
    """

    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        """
        Exchange OAuth code for tokens and persist them.

        Args:
            request: Request containing query params: code, state.

        Returns:
            200 with { "detail": "Gmail connected successfully.", "scopes": [...] },
            or 400/500 on failure.
        """
        code = request.query_params.get("code")
        state = request.query_params.get("state")

        if not code or not state:
            return Response(
                {"detail": "Missing required query parameters: code, state."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = handle_oauth_callback(code=code, state=state)
        except ValueError as exc:
            logger.warning("OAuth callback state error: %s", exc)
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except RuntimeError as exc:
            logger.error("OAuth callback token exchange error: %s", exc)
            return Response(
                {"detail": "Token exchange failed. Please try connecting again."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(
            {"detail": "Gmail connected successfully.", "scopes": result["scopes"]},
            status=status.HTTP_200_OK,
        )


class GmailDisconnectView(APIView):
    """
    DELETE /api/auth/gmail/disconnect/

    Revoke Gmail OAuth2 access and delete the stored token record.
    """

    permission_classes = [IsAuthenticated]

    def delete(self, request: Request) -> Response:
        """
        Revoke and delete the Gmail token for the authenticated user.

        Args:
            request: Authenticated DRF request.

        Returns:
            204 on success, 404 if no token is connected, 502 on revocation error.
        """
        from apps.accounts.models import GmailToken  # noqa: PLC0415

        try:
            revoke_token(user_id=request.user.pk)
        except GmailToken.DoesNotExist:
            return Response(
                {"detail": "No Gmail account is connected."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except Exception as exc:
            logger.error("Token revocation error for user %s: %s", request.user.pk, exc)
            return Response(
                {"detail": "Failed to revoke token."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        logger.info("Gmail disconnected for user %s", request.user.pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GmailStatusView(APIView):
    """
    GET /api/auth/gmail/status/

    Return the Gmail connection status and token health for the authenticated user.
    Proactively refreshes the token if it expires within 24 hours.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """
        Return connection status, token health, scopes, and expiry.

        Args:
            request: Authenticated DRF request.

        Returns:
            200 with { connected, status, scopes, expires_at }.
        """
        from apps.accounts.models import GmailToken  # noqa: PLC0415

        try:
            token = request.user.gmail_token
            health = check_token_health(request.user)
            connected = token.is_valid
            # Reload token in case check_token_health refreshed it
            token.refresh_from_db()
            data = {
                "connected": connected,
                "status": health["status"],
                "scopes": token.scopes_list if connected else [],
                "expires_at": token.token_expiry,
            }
        except GmailToken.DoesNotExist:
            data = {
                "connected": False,
                "status": "not_connected",
                "scopes": [],
                "expires_at": None,
            }

        serializer = GmailStatusSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
