"""
Claude API service for writing-style analysis and draft generation.

Uses prompt caching on system prompts and the style summary block to reduce
repeat token costs across multiple draft requests in the same session.
"""

import logging

import anthropic
from django.conf import settings

logger = logging.getLogger(__name__)

MODEL = "claude-sonnet-4-6"

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    return _client


def analyse_user_style(sent_emails: list[dict]) -> str:
    """
    Analyse a list of sent emails and return a prose summary of the user's
    writing style (tone, vocabulary, greeting/sign-off patterns, etc.).
    """
    emails_text = "\n\n---\n\n".join(
        f"Subject: {e.get('subject', '')}\n\n{e.get('body', '')}" for e in sent_emails
    )

    client = _get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=[
            {
                "type": "text",
                "text": (
                    "You are an expert writing analyst. "
                    "Your task is to study a person's sent emails and produce a concise "
                    "description of their writing style. Cover: tone (formal/informal), "
                    "typical greeting and sign-off, sentence length, vocabulary level, "
                    "use of punctuation/emoji, and any other notable patterns. "
                    "Be specific and descriptive — your output will be used as a style "
                    "guide for AI-generated reply drafts."
                ),
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": (
                    f"Here are {len(sent_emails)} emails I have sent. "
                    f"Please analyse my writing style.\n\n{emails_text}"
                ),
            }
        ],
    )

    style_summary = response.content[0].text
    logger.debug("Style analysis tokens used: %s", response.usage)
    return style_summary


def generate_draft(email: dict, style_summary: str, tone: str) -> str:
    """
    Generate an email reply draft matching the user's style and requested tone.

    Args:
        email: Parsed email dict with keys subject, sender, body.
        style_summary: Output from analyse_user_style.
        tone: One of professional, casual, friendly, concise.

    Returns:
        The generated reply text.
    """
    client = _get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": (
                    "You are an AI email assistant. "
                    "Write reply drafts that sound natural and match the user's writing style. "
                    "Output only the email body — no subject line, no meta-commentary. "
                    "Do not add placeholders like [your name]; write as if you are the user."
                ),
                "cache_control": {"type": "ephemeral"},
            },
            {
                "type": "text",
                "text": f"The user's writing style:\n\n{style_summary}",
                "cache_control": {"type": "ephemeral"},
            },
        ],
        messages=[
            {
                "role": "user",
                "content": (
                    f"Write a {tone} reply to the following email.\n\n"
                    f"Subject: {email.get('subject', '')}\n"
                    f"From: {email.get('sender', '')}\n\n"
                    f"{email.get('body', '')}"
                ),
            }
        ],
    )

    draft_text = response.content[0].text
    logger.debug("Draft generation tokens used: %s", response.usage)
    return draft_text
