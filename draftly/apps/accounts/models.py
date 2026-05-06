"""
Database models for the accounts application.

Defines a custom User model (email-first, no username) and GmailToken
for storing encrypted OAuth2 credentials.
"""

import logging

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from apps.core.encryption import decrypt, encrypt

logger = logging.getLogger(__name__)


class UserManager(BaseUserManager):
    """Custom manager that uses email as the unique identifier."""

    def create_user(self, email: str, password: str | None = None, **extra_fields) -> "User":
        """
        Create and save a regular user with the given email and password.

        Args:
            email: The user's email address (used as login credential).
            password: Plain-text password (will be hashed).
            **extra_fields: Additional fields forwarded to the model.

        Returns:
            The newly created User instance.
        """
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        logger.info("Created user account for %s", email)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields) -> "User":
        """
        Create and save a superuser.

        Args:
            email: Email address for the superuser.
            password: Plain-text password.
            **extra_fields: Additional fields (is_staff, is_superuser forced True).

        Returns:
            The newly created superuser instance.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom user model using email as the primary identifier.

    Removes the default username field and adds a name field.
    """

    username = None  # type: ignore[assignment]
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()  # type: ignore[assignment]

    class Meta:
        db_table = "accounts_user"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return self.email


class GmailToken(models.Model):
    """
    Stores Gmail OAuth2 tokens for a user, encrypted at rest.

    access_token and refresh_token are transparently encrypted before being
    persisted and decrypted on read via the get_decrypted_* properties.
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="gmail_token",
    )
    # Stored as Fernet-encrypted ciphertext
    access_token = models.TextField()
    refresh_token = models.TextField()
    token_expiry = models.DateTimeField(null=True, blank=True)
    scopes = models.TextField(help_text="Comma-separated list of granted OAuth scopes.")
    is_valid = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Internal flag to prevent double-encryption when save() is called multiple times
    _tokens_are_plaintext: bool = False

    class Meta:
        db_table = "accounts_gmail_token"
        verbose_name = "Gmail Token"
        verbose_name_plural = "Gmail Tokens"

    def __str__(self) -> str:
        return f"GmailToken(user={self.user.email}, valid={self.is_valid})"

    # ── Encryption helpers ────────────────────────────────────────────────────

    def set_tokens(self, access_token: str, refresh_token: str) -> None:
        """
        Accept plaintext tokens, encrypt them, and mark for saving.

        Args:
            access_token: Plaintext Gmail access token.
            refresh_token: Plaintext Gmail refresh token.
        """
        self.access_token = encrypt(access_token)
        self.refresh_token = encrypt(refresh_token)
        logger.debug("Gmail tokens encrypted for user %s", self.user_id)

    def update_access_token(self, access_token: str) -> None:
        """
        Replace the stored access token with a freshly encrypted value.

        Args:
            access_token: New plaintext access token from a refresh grant.
        """
        self.access_token = encrypt(access_token)
        logger.debug("Access token updated for user %s", self.user_id)

    @property
    def get_decrypted_access_token(self) -> str:
        """
        Decrypt and return the access token.

        Returns:
            Plaintext access token string.

        Raises:
            cryptography.fernet.InvalidToken: if decryption fails.
        """
        return decrypt(self.access_token)

    @property
    def get_decrypted_refresh_token(self) -> str:
        """
        Decrypt and return the refresh token.

        Returns:
            Plaintext refresh token string.

        Raises:
            cryptography.fernet.InvalidToken: if decryption fails.
        """
        return decrypt(self.refresh_token)

    @property
    def scopes_list(self) -> list[str]:
        """
        Return scopes as a list.

        Returns:
            List of OAuth scope strings.
        """
        return [s.strip() for s in self.scopes.split(",") if s.strip()]
