"""Technical sanitation of Unicode text."""

import unicodedata


# Unicode characters with the Bidi_Control property.
_BIDI_CONTROLS = str.maketrans(
    "",
    "",
    (
        "\u061c"
        "\u200e\u200f"
        "\u202a\u202b\u202c\u202d\u202e"
        "\u2066\u2067\u2068\u2069"
    ),
)

_INVISIBLE_FORMATTING = str.maketrans({
    "\u00ad": None,  # Soft hyphen
    "\u2060": None,  # Word joiner
    "\u200b": " ",   # Zero-width space
})

_JOINERS = frozenset({
    "\u200c",  # Zero-width non-joiner
    "\u200d",  # Zero-width joiner
})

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

def strip_tatweel(text: str) -> str:
    """Remove Arabic tatweel (U+0640) from text.

    Preserve actual letter repetition and diacritics.
    """
    return text.replace("\u0640", "")


def strip_bidi_controls(text: str) -> str:
    """Remove Unicode bidirectional control characters.

    Preserve text content, character order, whitespace,
    and non-bidi formatting characters.
    """
    return text.translate(_BIDI_CONTROLS)


def _is_arabic_character(char: str) -> bool:
    """Identify Arabic letters and combining marks."""
    return (
        unicodedata.name(char, "").startswith("ARABIC ")
        and unicodedata.category(char)[0] in {"L", "M"}
    )


def strip_invisible_characters(text: str) -> str:
    """Remove or replace selected invisible formatting characters.

    Convert zero-width spaces to ordinary spaces.
    Remove joiners adjacent to Arabic letters or marks.
    Preserve joiners in other contexts, including emoji sequences.
    """
    text = text.translate(_INVISIBLE_FORMATTING)
    result = []
    index = 0

    while index < len(text):
        char = text[index]

        if char not in _JOINERS:
            result.append(char)
            index += 1
            continue

        # Find the end of a consecutive sequence of joiners.
        end = index + 1

        while end < len(text) and text[end] in _JOINERS:
            end += 1

        previous = text[index - 1] if index > 0 else ""
        following = text[end] if end < len(text) else ""

        adjacent_to_arabic = (
            (previous and _is_arabic_character(previous))
            or (following and _is_arabic_character(following))
        )

        if not adjacent_to_arabic:
            result.append(text[index:end])

        index = end

    return "".join(result)


def normalize_arabic_presentation_forms(text: str) -> str:
    """Convert Arabic presentation forms to standard Unicode characters.

    Apply compatibility normalization only to characters in the
    Arabic Presentation Forms-A and Forms-B blocks.

    Preserve compatibility characters in other scripts.
    """
    result = []

    for char in text:
        codepoint = ord(char)

        if (
            0xFB50 <= codepoint <= 0xFDFF
            or 0xFE70 <= codepoint <= 0xFEFC
        ):
            normalized = unicodedata.normalize("NFKC", char)

            # Some presentation-form diacritics decompose
            # into an artificial space followed by a mark.
            if (
                normalized.startswith(" ")
                and len(normalized) > 1
                and all(
                    unicodedata.category(c).startswith("M")
                    for c in normalized[1:]
                )
            ):
                normalized = normalized[1:]

            result.append(normalized)
        else:
            result.append(char)

    return "".join(result)


def sanitize_text(text: str) -> str:
    """Perform technical sanitation of Tunisian Arabic text.

    Remove formatting artifacts and standardize Unicode
    representation without linguistic normalization.
    """
    text = strip_bom(text)
    text = strip_bidi_controls(text)
    text = normalize_arabic_presentation_forms(text)
    text = strip_tatweel(text)
    text = strip_invisible_characters(text)
    text = normalize_whitespace(text)
    text = normalize_unicode(text)

    return text
