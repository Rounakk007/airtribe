from rest_framework import serializers

from apps.emails.models import Email


class EmailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Email
        fields = [
            "id",
            "gmail_message_id",
            "thread_id",
            "subject",
            "sender",
            "snippet",
            "body",
            "received_at",
            "is_replied",
            "created_at",
        ]
        read_only_fields = fields
