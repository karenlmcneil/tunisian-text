"""Technical sanitation of Unicode text."""

import unicodedata


def normalize_unicode(text: str) -> str:
    """Normalize text to Unicode NFC without compatibility folding."""
    return unicodedata.normalize("NFC", text)