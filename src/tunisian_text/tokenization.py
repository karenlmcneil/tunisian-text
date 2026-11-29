"""Tokenization of Tunisian Arabic text with character offsets."""

import regex
import unicodedata

from tunisian_text.scripts import (
    Script,
    character_script,
    detect_script,
)

_LATIN_LETTER = r"[\p{Script=Latin}&&\p{L}]"

_LATIN_UNIT = (
    rf"(?:{_LATIN_LETTER}\p{{M}}*|\p{{Nd}})"
)

_LATIN_WORD = (
    rf"\p{{Nd}}*"
    rf"{_LATIN_LETTER}\p{{M}}*"
    rf"{_LATIN_UNIT}*"
    rf"(?:['’\-\u2010\u2011]{_LATIN_UNIT}+)*"
)

_NUMBER = r"\p{Nd}+(?:[.,\u066b\u066c]\p{Nd}+)*"

_URL = (
    r"(?i:https?://|www\.)"
    r"""[^\s<>"«»“”‘’()\[\]{}،؛؟!]+"""
    r"(?<![.,;:?!…])"
)

_EMAIL = (
    r"[\p{L}\p{Nd}._%+\-]+"
    r"@"
    r"(?:[\p{L}\p{Nd}\-]+\.)+"
    r"\p{L}{2,}"
)

_SOCIAL_BODY = (
    r"[\p{L}\p{Nd}_]"
    r"[\p{L}\p{M}\p{Nd}_]*"
)

_HASHTAG = rf"#{_SOCIAL_BODY}"

_MENTION = rf"@{_SOCIAL_BODY}"

_EMOJI = (
    r"(?:"
    r"(?=\p{Extended_Pictographic})\X"
    r"|\p{Regional_Indicator}{2}"
    r"|[0-9#*]\ufe0f?\u20e3"
    r")"
)

_FORUM_EMOTICON = (
    r"(?<!\p{Nd})"
    r":[a-zA-Z0-9_+\-]+:"
    r"(?!\p{Nd})"
)

_CLASSIC_EMOTICON = (
    r"(?:"
    r"[:;]-?[()]"
    r"|[:;]-?[DPp](?![\p{L}\p{Nd}])"
    r"|(?<![\p{L}\p{Nd}_])o_O(?![\p{L}\p{Nd}_])"
    r")"
)

_EMOTICON = (
    rf"(?:{_FORUM_EMOTICON}|{_CLASSIC_EMOTICON})"
)

_TOKEN_PATTERN = regex.compile(
    rf"(?P<url>{_URL})"
    rf"|(?P<email>{_EMAIL})"
    rf"|(?P<hashtag>{_HASHTAG})"
    rf"|(?P<mention>{_MENTION})"
    rf"|(?P<emoji>{_EMOJI})"
    rf"|(?P<emoticon>{_EMOTICON})"
    rf"|(?P<latin_word>{_LATIN_WORD})"
    r"|(?P<word>[\p{L}--\p{Script=Latin}]"
    r"[[\p{L}--\p{Script=Latin}]\p{M}]*)"
    rf"|(?P<number>{_NUMBER})"
    r"|(?P<other>\S)",
    flags=regex.VERSION1,
)


def _classify_token(surface: str, group: str) -> str:
    """Determine the kind of a token."""
    if group in {"word", "latin_word"}:
        return "word"

    if group in {
        "number",
        "url",
        "email",
        "hashtag",
        "mention",
        "emoji",
        "emoticon",
    }:
        return group

    category = unicodedata.category(surface[0])

    if category.startswith("P"):
        return "punctuation"

    if category.startswith("S"):
        return "symbol"

    return "other"


def _split_script_spans(
    surface: str,
) -> list[tuple[int, int]]:
    """Identify script boundaries within a word.

    Return relative character spans without modifying
    the original text. Combining marks remain attached
    to their preceding base characters.
    """
    spans = []
    start = 0
    previous_script = None

    for index, char in enumerate(surface):

        # Combining marks belong to their base characters.
        if unicodedata.category(char).startswith("M"):
            continue

        script = character_script(char)

        if script in {Script.COMMON, Script.INHERITED}:
            continue

        if (
            previous_script is not None
            and script != previous_script
        ):
            spans.append((start, index))
            start = index

        previous_script = script

    if surface:
        spans.append((start, len(surface)))

    return spans


def tokenize_with_spans(
    text: str,
) -> list[dict[str, str | int]]:
    """Tokenize text without modifying its contents.

    Return token surfaces, character offsets, script
    classifications, and token kinds.

    Offsets refer to the exact input string, using
    inclusive starts and exclusive ends.
    """
    tokens = []

    for match in _TOKEN_PATTERN.finditer(text):
        surface = match.group()
        group = match.lastgroup

        if group == "word":
            spans = _split_script_spans(surface)
        else:
            spans = [(0, len(surface))]

        for start, end in spans:
            token_surface = surface[start:end]

            tokens.append({
                "surface": token_surface,
                "start": match.start() + start,
                "end": match.start() + end,
                "script": (
                    Script.COMMON.value
                    if group in {"emoji", "emoticon"}
                    else detect_script(token_surface).value
                ),
                "kind": _classify_token(
                    token_surface, group
                ),
            })

    return tokens


def tokenize(text: str) -> list[str]:
    """Return token surfaces without modifying the input text."""
    return [
        token["surface"]
        for token in tokenize_with_spans(text)
    ]


def count_words(
    text: str,
    *,
    include_numbers: bool = False,
) -> int:
    """Count orthographic word tokens.

    Optionally include numeric tokens. Exclude punctuation,
    symbols, emojis, emoticons, URLs, emails, hashtags, mentions,
    and other non-word tokens.
    """
    kinds = {"word"}

    if include_numbers:
        kinds.add("number")

    return sum(
        token["kind"] in kinds
        for token in tokenize_with_spans(text)
    )
