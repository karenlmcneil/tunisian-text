"""Technical sanitation of Unicode text."""

import unicodedata


def normalize_unicode(text: str) -> str:
    """Normalize text to Unicode NFC without compatibility folding."""
    return unicodedata.normalize("NFC", text)

def strip_bom(text: str) -> str:
    """Remove byte order marks throughout the text."""
    return text.replace("\ufeff", "")


def normalize_whitespace(text: str) -> str:
    """Standardize line endings and nonbreaking spaces.

    Preserve paragraph boundaries, tabs, and repeated spaces.
    """
    return (
        text
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00a0", " ")
        .replace("\u202f", " ")
    )