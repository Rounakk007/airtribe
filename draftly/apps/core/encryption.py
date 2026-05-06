"""
Symmetric encryption utilities for Draftly.

Uses Fernet (AES-128-CBC + HMAC-SHA256) from the cryptography library.
The encryption key is read from the ENCRYPTION_KEY environment variable and
must be a valid URL-safe base64-encoded 32-byte key generated via:

    python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
"""

import logging
import os

from cryptography.fernet import Fernet, InvalidToken

logger = logging.getLogger(__name__)


def _get_fernet() -> Fernet:
    """
    Build and return a Fernet instance using the ENCRYPTION_KEY env var.

    Raises:
        EnvironmentError: if ENCRYPTION_KEY is not set.
        ValueError: if the key is malformed.
    """
    key = os.environ.get("ENCRYPTION_KEY")
    if not key:
        raise EnvironmentError("ENCRYPTION_KEY environment variable is not set.")
    return Fernet(key.encode())


def encrypt(plaintext: str) -> str:
    """
    Encrypt a plaintext string and return the ciphertext as a UTF-8 string.

    Args:
        plaintext: The string value to encrypt.

    Returns:
        A URL-safe base64-encoded encrypted string.

    Raises:
        EnvironmentError: if ENCRYPTION_KEY is missing.
        ValueError: if the key is invalid.
    """
    fernet = _get_fernet()
    token = fernet.encrypt(plaintext.encode("utf-8"))
    logger.debug("Value encrypted successfully.")
    return token.decode("utf-8")


def decrypt(ciphertext: str) -> str:
    """
    Decrypt a Fernet-encrypted ciphertext string.

    Args:
        ciphertext: The encrypted string previously produced by encrypt().

    Returns:
        The original plaintext string.

    Raises:
        InvalidToken: if the ciphertext is tampered with or the key is wrong.
        EnvironmentError: if ENCRYPTION_KEY is missing.
    """
    fernet = _get_fernet()
    try:
        plaintext = fernet.decrypt(ciphertext.encode("utf-8"))
        logger.debug("Value decrypted successfully.")
        return plaintext.decode("utf-8")
    except InvalidToken as exc:
        logger.error("Decryption failed — token is invalid or key mismatch.")
        raise InvalidToken("Could not decrypt value: invalid token or wrong key.") from exc
