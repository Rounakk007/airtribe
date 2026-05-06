import uuid

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Email(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="emails")
    gmail_message_id = models.CharField(max_length=255)
    message_id_header = models.CharField(max_length=998, blank=True)
    thread_id = models.CharField(max_length=255, blank=True)
    subject = models.CharField(max_length=998, blank=True)
    sender = models.CharField(max_length=998)
    snippet = models.TextField(blank=True)
    body = models.TextField(blank=True)
    received_at = models.DateTimeField()
    is_replied = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "gmail_message_id")
        ordering = ["-received_at"]

    def __str__(self) -> str:
        return f"{self.subject} — {self.sender}"
