"""
Serializers for the drafts application.

Covers draft listing, detail, generation input, sent-email records,
and the full audit-history view.
"""

from rest_framework import serializers

from apps.drafts.models import Draft, SentEmail
from apps.emails.models import Email


class EmailSummarySerializer(serializers.ModelSerializer):
    """Minimal email representation embedded in draft responses."""

    class Meta:
        model = Email
        fields = ["id", "sender", "subject", "received_at"]
        read_only_fields = fields


class DraftSerializer(serializers.ModelSerializer):
    """Compact draft representation used in list views."""

    email_subject = serializers.CharField(source="email.subject", read_only=True)

    class Meta:
        model = Draft
        fields = [
            "id",
            "email",
            "email_subject",
            "tone",
            "generated_body",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "email_subject", "created_at", "updated_at"]


class DraftDetailSerializer(serializers.ModelSerializer):
    """Full draft representation including all body variants and timestamps."""

    email = EmailSummarySerializer(read_only=True)

    class Meta:
        model = Draft
        fields = [
            "id",
            "email",
            "tone",
            "status",
            "generated_body",
            "edited_body",
            "final_body",
            "created_at",
            "updated_at",
            "approved_at",
            "rejected_at",
        ]
        read_only_fields = fields


class DraftGenerateSerializer(serializers.Serializer):
    """Input validation for the draft generation endpoint."""

    email_id = serializers.UUIDField()
    tone = serializers.ChoiceField(choices=Draft.Tone.choices, default=Draft.Tone.PROFESSIONAL)


class DraftEditSerializer(serializers.Serializer):
    """Input validation for the edit-and-approve endpoint."""

    new_body = serializers.CharField(min_length=1)


class SentEmailSerializer(serializers.ModelSerializer):
    """Serializer for a successfully sent email record."""

    draft_id = serializers.UUIDField(source="draft.id", read_only=True)

    class Meta:
        model = SentEmail
        fields = ["draft_id", "gmail_message_id", "thread_id", "sent_at", "idempotency_key"]
        read_only_fields = fields


class HistorySerializer(serializers.ModelSerializer):
    """
    Full audit-log view per draft.

    Includes nested email context, all body variants, all timestamps,
    sent details (if sent), and the latest failure message (if any).
    """

    email = EmailSummarySerializer(read_only=True)
    sent_details = serializers.SerializerMethodField()
    latest_failure = serializers.SerializerMethodField()

    class Meta:
        model = Draft
        fields = [
            "id",
            "email",
            "tone",
            "status",
            "generated_body",
            "final_body",
            "created_at",
            "approved_at",
            "rejected_at",
            "sent_details",
            "latest_failure",
        ]
        read_only_fields = fields

    def get_sent_details(self, obj: Draft) -> dict | None:
        """Return nested SentEmail data if the draft was sent, else None."""
        try:
            return SentEmailSerializer(obj.sent_email).data
        except SentEmail.DoesNotExist:
            return None

    def get_latest_failure(self, obj: Draft) -> dict | None:
        """Return the most recent failed SendAttempt, or None."""
        attempt = obj.send_attempts.filter(success=False).first()
        if attempt is None:
            return None
        return {
            "error_message": attempt.error_message,
            "attempted_at": attempt.attempted_at,
        }
