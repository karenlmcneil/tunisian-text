"""Linguistic normalization of Tunisian Arabic text."""

from tunisian_text.sanitation import (
    normalize_unicode,
    sanitize_text,
)


_ALEF_VARIANTS = str.maketrans({
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ٱ": "ا",
})


_GAF_VARIANTS = str.maketrans({
    "ڤ": "ڨ",
})


_VOCALIZATION_MARKS = str.maketrans(
    "",
    "",
    (
        "\u064b"  # Fathatan
        "\u064c"  # Dammatan
        "\u064d"  # Kasratan
        "\u064e"  # Fatha
        "\u064f"  # Damma
        "\u0650"  # Kasra
        "\u0651"  # Shadda
        "\u0652"  # Sukun
        "\u0670"  # Dagger alef
    ),
)


_EASTERN_DIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩",
    "0123456789",
)


def normalize_alef(text: str) -> str:
    """Flatten alef variants while preserving other hamzas."""
    return text.translate(_ALEF_VARIANTS)


def normalize_gaf(text: str) -> str:
    """Standardize Tunisian gaf to ڨ (U+06A8).

    Preserve qaf and other Arabic letters.
    """
    return text.translate(_GAF_VARIANTS)


def strip_vocalization(text: str) -> str:
    """Remove standard Arabic vocalization marks.

    Includes short vowels, tanwin, sukun, shadda,
    and dagger alef. Preserves hamza and non-Arabic
    combining marks.
    """
    return text.translate(_VOCALIZATION_MARKS)


def normalize_digits(text: str) -> str:
    """Convert Eastern Arabic digits to Western digits."""
    return text.translate(_EASTERN_DIGITS)


def normalize_text(text: str) -> str:
    """Apply canonical Tunisiya linguistic normalization.

    Perform technical sanitation followed by the
    linguistic-v1 normalization rules.

    Does not tokenize or modify word boundaries.
    """
    text = sanitize_text(text)
    text = normalize_alef(text)
    text = normalize_gaf(text)
    text = strip_vocalization(text)
    text = normalize_digits(text)

    return normalize_unicode(text)
