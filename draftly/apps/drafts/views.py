"""
API views for the drafts application.

Each view delegates all business logic to the service layer and handles
only request parsing, error mapping, and response formatting.
"""

import logging

import anthropic
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.drafts.models import Draft
from apps.drafts.serializers import (
    DraftDetailSerializer,
    DraftEditSerializer,
    DraftGenerateSerializer,
    DraftSerializer,
    HistorySerializer,
    SentEmailSerializer,
)
from apps.drafts.services.draft_service import generate_draft_for_email
from apps.drafts.services.send_service import (
    approve_draft,
    edit_draft,
    reject_draft,
    send_draft,
)
from apps.emails.models import Email

logger = logging.getLogger(__name__)


@method_decorator(ratelimit(key="user", rate="20/h", method="POST", block=False), name="post")
class DraftGenerateView(APIView):
    """
    POST /api/drafts/generate/

    Generate an AI reply draft for a stored email.
    Rate limited to 20 requests per hour per user.
    Body: { "email_id": "<uuid>", "tone": "professional|casual|friendly|concise" }
    """

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """Validate input, run the generation pipeline, return the created draft."""
        if getattr(request, "limited", False):
            return Response(
                {"detail": "Rate limit exceeded. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        serializer = DraftGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email_id = str(serializer.validated_data["email_id"])
        tone = serializer.validated_data["tone"]

        try:
            draft = generate_draft_for_email(user=request.user, email_id=email_id, tone=tone)
        except Email.DoesNotExist:
            return Response({"detail": "Email not found."}, status=status.HTTP_404_NOT_FOUND)
        except anthropic.RateLimitError:
            logger.warning("Claude rate limit hit for user %s", request.user.pk)
            return Response(
                {"detail": "AI service is temporarily unavailable. Please try again shortly."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except anthropic.APITimeoutError:
            logger.error("Claude API timeout for user %s", request.user.pk)
            return Response(
                {"detail": "AI service timed out. Please try again."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )
        except Exception as exc:
            logger.error("Draft generation failed for user %s: %s", request.user.pk, exc)
            return Response(
                {"detail": "Failed to generate draft."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(DraftDetailSerializer(draft).data, status=status.HTTP_201_CREATED)


class DraftListView(generics.ListAPIView):
    """GET /api/drafts/ — List all drafts for the authenticated user."""

    serializer_class = DraftSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Draft.objects.filter(user=self.request.user).select_related("email")


class DraftDetailView(generics.RetrieveAPIView):
    """GET /api/drafts/<id>/ — Retrieve a single draft with full detail."""

    serializer_class = DraftDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Draft.objects.filter(user=self.request.user).select_related("email")


class DraftApproveView(APIView):
    """POST /api/drafts/<id>/approve/ — Approve a generated draft."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, pk) -> Response:
        """Approve the draft identified by pk."""
        try:
            draft = approve_draft(user=request.user, draft_id=str(pk))
        except Draft.DoesNotExist:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(DraftDetailSerializer(draft).data, status=status.HTTP_200_OK)


class DraftEditView(APIView):
    """POST /api/drafts/<id>/edit/ — Edit draft body and auto-approve."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, pk) -> Response:
        """
        Edit the draft body and mark it approved.

        Body: { "new_body": "..." }
        """
        serializer = DraftEditSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            draft = edit_draft(
                user=request.user,
                draft_id=str(pk),
                new_body=serializer.validated_data["new_body"],
            )
        except Draft.DoesNotExist:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(DraftDetailSerializer(draft).data, status=status.HTTP_200_OK)


class DraftRejectView(APIView):
    """POST /api/drafts/<id>/reject/ — Reject a pending draft."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, pk) -> Response:
        """Reject the draft identified by pk."""
        try:
            draft = reject_draft(user=request.user, draft_id=str(pk))
        except Draft.DoesNotExist:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(DraftDetailSerializer(draft).data, status=status.HTTP_200_OK)


class DraftSendView(APIView):
    """POST /api/drafts/<id>/send/ — Send an approved draft via Gmail."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, pk) -> Response:
        """
        Send the approved draft via Gmail. Idempotent: returns existing SentEmail on repeat calls.
        """
        try:
            sent = send_draft(user=request.user, draft_id=str(pk))
        except Draft.DoesNotExist:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except RuntimeError as exc:
            logger.error("Gmail send error for user %s: %s", request.user.pk, exc)
            return Response(
                {"detail": "Failed to send via Gmail. Please try again."},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception as exc:
            logger.error("Unexpected send error for user %s: %s", request.user.pk, exc)
            return Response(
                {"detail": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(SentEmailSerializer(sent).data, status=status.HTTP_200_OK)


class DraftHistoryView(generics.ListAPIView):
    """
    GET /api/drafts/history/

    Full audit log — all drafts for the authenticated user with sent details
    and failure information where applicable.
    """

    serializer_class = HistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Draft.objects.filter(user=self.request.user)
            .select_related("email", "sent_email")
            .prefetch_related("send_attempts")
        )
