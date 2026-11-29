import pytest

from tunisian_text.scripts import (
    Script,
    character_script,
    detect_script,
)


# Individual character classification


@pytest.mark.parametrize(
    "char",
    ["ا", "أ", "ڨ", "ڤ", "ق", "ى", "ي", "ة", "ﻻ"],
)
def test_arabic_characters(char):
    assert character_script(char) == Script.ARABIC


@pytest.mark.parametrize(
    "char",
    ["a", "Z", "é", "ç", "à", "œ"],
)
def test_latin_characters(char):
    assert character_script(char) == Script.LATIN


@pytest.mark.parametrize(
    "char",
    ["1", "١", "?", "؟", "،", ".", " ", "\n", "😊"],
)
def test_common_characters(char):
    assert character_script(char) == Script.COMMON


@pytest.mark.parametrize(
    "char",
    ["\u0301", "\u064e", "\u0651", "\u200d"],
)
def test_inherited_characters(char):
    assert character_script(char) == Script.INHERITED


@pytest.mark.parametrize(
    "char",
    ["你", "Ж", "α", "क", "א"],
)
def test_other_script_characters(char):
    assert character_script(char) == Script.OTHER


@pytest.mark.parametrize("text", ["", "ab", "سلام"])
def test_character_script_requires_single_character(text):
    with pytest.raises(ValueError):
        character_script(text)


# Word and text classification


@pytest.mark.parametrize(
    "text",
    [
        "كتاب",
        "برشة",
        "ڨال",
        "ڤال",
        "كِتَابٌ",
        "إلّي",
        "سلام عليكم",
        "سلام!",
        "عام ٢٠٢٦",
    ],
)
def test_detect_arabic_script(text):
    assert detect_script(text) == Script.ARABIC


@pytest.mark.parametrize(
    "text",
    [
        "discours",
        "période",
        "français",
        "cafe\u0301",
        "3lech",
        "7abibi",
        "3aslema",
        "Bonjour!",
    ],
)
def test_detect_latin_script(text):
    assert detect_script(text) == Script.LATIN


@pytest.mark.parametrize(
    "text",
    [
        "الdiscours",
        "filmها",
        "سلام bonjour",
        "الّdiscours",
        "aاa",
        "سلام你好",
        "helloПривет",
    ],
)
def test_detect_mixed_script(text):
    assert detect_script(text) == Script.MIXED


@pytest.mark.parametrize(
    "text",
    [
        "2026",
        "٢٠٢٦",
        "١٢٫٥",
        "؟!",
        "👩\u200d💻",
        "❤️",
        "   ",
        "\n\t",
        "",
    ],
)
def test_detect_common_script(text):
    assert detect_script(text) == Script.COMMON


@pytest.mark.parametrize(
    "text",
    ["你好", "Привет", "Ελληνικά", "שלום"],
)
def test_detect_other_script(text):
    assert detect_script(text) == Script.OTHER


def test_detect_inherited_marks_only():
    assert detect_script("\u0301\u0651") == Script.INHERITED

    