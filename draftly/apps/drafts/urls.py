"""
URL routing for the drafts application.

All paths are mounted under /api/drafts/ via the root urlconf.
"""

from django.urls import path

from apps.drafts.views import (
    DraftApproveView,
    DraftDetailView,
    DraftEditView,
    DraftGenerateView,
    DraftHistoryView,
    DraftListView,
    DraftRejectView,
    DraftSendView,
)

app_name = "drafts"

urlpatterns = [
    # ── Collection ────────────────────────────────────────────────────────────
    path("", DraftListView.as_view(), name="draft_list"),
    path("generate/", DraftGenerateView.as_view(), name="draft_generate"),
    path("history/", DraftHistoryView.as_view(), name="draft_history"),
    # ── Single draft ──────────────────────────────────────────────────────────
    path("<uuid:pk>/", DraftDetailView.as_view(), name="draft_detail"),
    path("<uuid:pk>/approve/", DraftApproveView.as_view(), name="draft_approve"),
    path("<uuid:pk>/edit/", DraftEditView.as_view(), name="draft_edit"),
    path("<uuid:pk>/reject/", DraftRejectView.as_view(), name="draft_reject"),
    path("<uuid:pk>/send/", DraftSendView.as_view(), name="draft_send"),
]
