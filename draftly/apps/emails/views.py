"""
API views for the emails application.
"""

import logging

from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.emails.models import Email
from apps.emails.serializers import EmailSerializer
from apps.emails.services.gmail_service import fetch_inbox_emails

logger = logging.getLogger(__name__)


class EmailListView(generics.ListAPIView):
    """
    GET /api/emails/

    List all emails stored in the database for the authenticated user.
    """

    serializer_class = EmailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user)


@method_decorator(ratelimit(key="user", rate="10/h", method="POST", block=False), name="post")
class EmailFetchView(APIView):
    """
    POST /api/emails/fetch/

    Pull recent inbox emails from Gmail and upsert them into the database.
    Rate limited to 10 requests per hour per user.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """
        Sync inbox emails from Gmail, upsert new ones, and return newly added emails.

        Args:
            request: Authenticated DRF request.

        Returns:
            200 with { fetched, new, emails } or 400/429/502 on error.
        """
        if getattr(request, "limited", False):
            return Response(
                {"detail": "Rate limit exceeded. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        from apps.accounts.models import GmailToken  # noqa: PLC0415

        try:
            _ = request.user.gmail_token
        except GmailToken.DoesNotExist:
            return Response(
                {"detail": "Gmail is not connected. Please connect your Gmail account first."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            messages = fetch_inbox_emails(request.user)
        except Exception as exc:
            logger.error("Gmail fetch failed for user %s: %s", request.user.pk, exc)
            return Response(
                {"detail": "Failed to fetch emails from Gmail."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        created_emails = []
        for msg in messages:
            email_obj, created = Email.objects.get_or_create(
                user=request.user,
                gmail_message_id=msg["gmail_message_id"],
                defaults={
                    "message_id_header": msg["message_id_header"],
                    "thread_id": msg["thread_id"],
                    "subject": msg["subject"],
                    "sender": msg["sender"],
                    "snippet": msg["snippet"],
                    "body": msg["body"],
                    "received_at": msg["received_at"],
                },
            )
            if created:
                created_emails.append(email_obj)

        logger.info(
            "Fetched %d emails for user %s (%d new).",
            len(messages),
            request.user.pk,
            len(created_emails),
        )
        return Response(
            {
                "fetched": len(messages),
                "new": len(created_emails),
                "emails": EmailSerializer(created_emails, many=True).data,
            },
            status=status.HTTP_200_OK,
        )


class EmailDetailView(generics.RetrieveAPIView):
    """
    GET /api/emails/<id>/

    Retrieve a single stored email by UUID.
    """

    serializer_class = EmailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user)
