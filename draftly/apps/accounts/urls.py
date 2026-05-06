"""
URL routing for the accounts application.

All paths are mounted under /api/auth/ via the root urlconf.
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    GmailCallbackView,
    GmailConnectView,
    GmailDisconnectView,
    GmailStatusView,
    LoginView,
    LogoutView,
    RegisterView,
)

app_name = "accounts"

urlpatterns = [
    # ── User auth ─────────────────────────────────────────────────────────────
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # ── Gmail OAuth2 ──────────────────────────────────────────────────────────
    path("gmail/connect/", GmailConnectView.as_view(), name="gmail_connect"),
    path("gmail/callback/", GmailCallbackView.as_view(), name="gmail_callback"),
    path("gmail/disconnect/", GmailDisconnectView.as_view(), name="gmail_disconnect"),
    path("gmail/status/", GmailStatusView.as_view(), name="gmail_status"),
]
