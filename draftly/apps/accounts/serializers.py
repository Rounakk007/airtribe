"""
DRF serializers for the accounts application.

Handles user registration input validation and response shaping.
"""

import logging

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for the user registration endpoint.

    Accepts email, name, and password; writes a hashed password to the DB.
    """

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = ("email", "name", "password")

    def create(self, validated_data: dict) -> User:
        """
        Create a new user with a hashed password.

        Args:
            validated_data: Cleaned data from the request.

        Returns:
            The newly created User instance.
        """
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            name=validated_data.get("name", ""),
        )
        logger.info("New user registered: %s", user.email)
        return user


class UserSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for returning safe user data in responses.
    """

    class Meta:
        model = User
        fields = ("id", "email", "name", "created_at")
        read_only_fields = fields


class GmailStatusSerializer(serializers.Serializer):
    """
    Serializer for the Gmail connection status response.
    """

    connected = serializers.BooleanField()
    status = serializers.CharField(default="not_connected")
    scopes = serializers.ListField(child=serializers.CharField(), default=list)
    expires_at = serializers.DateTimeField(allow_null=True, default=None)
