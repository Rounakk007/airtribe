"""
Root URL configuration for the Draftly project.

All application routes are namespaced under /api/.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.urls", namespace="accounts")),
    path("api/emails/", include("apps.emails.urls", namespace="emails")),
    path("api/drafts/", include("apps.drafts.urls", namespace="drafts")),
]
