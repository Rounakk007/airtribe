"""
Models for the drafts application.

Covers the full draft lifecycle: generation, editing, approval, rejection,
sending, and send-attempt tracking with retry state for the background
retry queue.
"""

import uuid

from django.contrib.auth import get_user_model
from django.db import models

from apps.emails.models import Email

User = get_user_model()


class Draft(models.Model):
    """AI-generated email reply draft with full lifecycle tracking."""

    class Tone(models.TextChoices):
        PROFESSIONAL = "professional", "Professional"
        CASUAL = "casual", "Casual"
        FRIENDLY = "friendly", "Friendly"
        CONCISE = "concise", "Concise"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATED = "generated", "Generated"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SENT = "sent", "Sent"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="drafts")
    email = models.ForeignKey(Email, on_delete=models.CASCADE, related_name="drafts")
    tone = models.CharField(max_length=20, choices=Tone.choices, default=Tone.PROFESSIONAL)
    generated_body = models.TextField()
    edited_body = models.TextField(null=True, blank=True)
    final_body = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Draft({self.tone}) for {self.email.subject}"


class SentEmail(models.Model):
    """Record of a draft that was successfully sent via Gmail."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_emails")
    draft = models.OneToOneField(Draft, on_delete=models.CASCADE, related_name="sent_email")
    gmail_message_id = models.CharField(max_length=255)
    thread_id = models.CharField(max_length=255, blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    idempotency_key = models.CharField(max_length=36, unique=True)

    class Meta:
        ordering = ["-sent_at"]

    def __str__(self) -> str:
        return f"SentEmail(draft={self.draft_id}, msg={self.gmail_message_id})"


class SendAttempt(models.Model):
    """
    Audit record for every Gmail send attempt, successful or failed.

    Failed attempts carry retry state: next_retry_at and attempt_number
    are updated by the retry management command using exponential backoff.
    """

    draft = models.ForeignKey(Draft, on_delete=models.CASCADE, related_name="send_attempts")
    attempted_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField()
    error_message = models.TextField(null=True, blank=True)
    attempt_number = models.IntegerField(default=1)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    is_retryable = models.BooleanField(default=True)

    class Meta:
        ordering = ["-attempted_at"]

    def __str__(self) -> str:
        return f"SendAttempt(draft={self.draft_id}, success={self.success}, attempt={self.attempt_number})"
