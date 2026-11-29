"""Unicode-aware script identification."""

from enum import Enum

import regex


class Script(str, Enum):
    """Script classifications used by tunisian-text."""

    ARABIC = "arabic"
    LATIN = "latin"
    COMMON = "common"
    INHERITED = "inherited"
    OTHER = "other"
    MIXED = "mixed"


_ARABIC = regex.compile(r"\p{Script=Arabic}")
_LATIN = regex.compile(r"\p{Script=Latin}")
_COMMON = regex.compile(r"\p{Script=Common}")
_INHERITED = regex.compile(r"\p{Script=Inherited}")

_NEUTRAL = regex.compile(r"[\p{N}\p{P}\p{Z}\p{S}\s]")


def character_script(char: str) -> Script:
    """Classify a single Unicode character.

    Treat numbers, punctuation, whitespace, and symbols
    as script-neutral for corpus processing.
    """
    if len(char) != 1:
        raise ValueError(
            "character_script() requires exactly one character"
        )

    if _NEUTRAL.fullmatch(char):
        return Script.COMMON

    if _INHERITED.fullmatch(char):
        return Script.INHERITED

    if _ARABIC.fullmatch(char):
        return Script.ARABIC

    if _LATIN.fullmatch(char):
        return Script.LATIN

    if _COMMON.fullmatch(char):
        return Script.COMMON

    return Script.OTHER


def detect_script(text: str) -> Script:
    """Classify the dominant script composition of text.

    Ignore neutral and inherited characters when
    identifying substantive scripts.
    """
    scripts = {
        character_script(char)
        for char in text
    }

    substantive = scripts - {
        Script.COMMON,
        Script.INHERITED,
    }

    if len(substantive) > 1:
        return Script.MIXED

    if substantive:
        return next(iter(substantive))

    if Script.COMMON in scripts or not scripts:
        return Script.COMMON

    return Script.INHERITED
