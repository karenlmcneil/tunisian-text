import pytest

from tunisian_text.sanitation import (
    normalize_unicode,
    normalize_whitespace,
    strip_bom,
    strip_tatweel,
    strip_bidi_controls,
    strip_invisible_characters,
)


def test_normalize_decomposed_arabic():
    assert normalize_unicode("ا\u0654") == "أ"


def test_normalize_decomposed_latin():
    assert normalize_unicode("cafe\u0301") == "café"


def test_preserve_normalized_arabic():
    assert normalize_unicode("أهلا وسهلا") == "أهلا وسهلا"


def test_preserve_tunisian_characters():
    assert normalize_unicode("ڨ ڤ ق") == "ڨ ڤ ق"


def test_preserve_compatibility_characters():
    assert normalize_unicode("① ² ½ ﻻ") == "① ² ½ ﻻ"


def test_empty_string():
    assert normalize_unicode("") == ""


def test_unicode_normalization_is_idempotent():
    text = "ا\u0654 cafe\u0301"
    normalized = normalize_unicode(text)

    assert normalize_unicode(normalized) == normalized

# Byte order marks


def test_strip_leading_bom():
    assert strip_bom("\ufeffسلام") == "سلام"


def test_strip_embedded_bom():
    assert strip_bom("سلام\ufeffعليكم") == "سلامعليكم"


def test_strip_multiple_boms():
    assert strip_bom("\ufeffسلام\ufeff") == "سلام"


def test_strip_bom_preserves_clean_text():
    assert strip_bom("سلام عليكم") == "سلام عليكم"


def test_strip_bom_empty_string():
    assert strip_bom("") == ""


# Whitespace normalization


def test_normalize_windows_line_endings():
    assert normalize_whitespace("سلام\r\nعليكم") == "سلام\nعليكم"


def test_normalize_carriage_returns():
    assert normalize_whitespace("سلام\rعليكم") == "سلام\nعليكم"


def test_normalize_nonbreaking_space():
    assert normalize_whitespace("سلام\u00a0عليكم") == "سلام عليكم"


def test_normalize_narrow_nonbreaking_space():
    assert normalize_whitespace("سلام\u202fعليكم") == "سلام عليكم"


def test_preserve_paragraph_boundaries():
    text = "الفقرة الأولى\n\nالفقرة الثانية"
    assert normalize_whitespace(text) == text


def test_preserve_repeated_spaces():
    assert normalize_whitespace("سلام   عليكم") == "سلام   عليكم"


def test_preserve_leading_and_trailing_spaces():
    assert normalize_whitespace("  سلام  ") == "  سلام  "


def test_preserve_tabs():
    assert normalize_whitespace("سلام\tعليكم") == "سلام\tعليكم"


def test_normalize_whitespace_empty_string():
    assert normalize_whitespace("") == ""


def test_normalize_whitespace_is_idempotent():
    text = "سلام\u00a0عليكم\r\n\r\nأهلا\u202fوسهلا"
    normalized = normalize_whitespace(text)

    assert normalize_whitespace(normalized) == normalized

# Tatweel removal


def test_strip_single_tatweel():
    assert strip_tatweel("كـتاب") == "كتاب"


def test_strip_multiple_tatweels():
    assert strip_tatweel("ســــلام") == "سلام"


def test_strip_tatweel_across_words():
    assert strip_tatweel("أهــلا وسهــلا") == "أهلا وسهلا"


def test_strip_leading_and_trailing_tatweel():
    assert strip_tatweel("ــسلامــ") == "سلام"


def test_strip_tatweel_preserves_letter_repetition():
    assert strip_tatweel("لااااا") == "لااااا"


def test_strip_tatweel_preserves_diacritics():
    assert strip_tatweel("كِتَــاب") == "كِتَاب"


def test_strip_tatweel_preserves_other_scripts():
    assert strip_tatweel("ســلام, café!") == "سلام, café!"


def test_strip_tatweel_empty_string():
    assert strip_tatweel("") == ""


def test_strip_tatweel_is_idempotent():
    normalized = strip_tatweel("ســــلام")
    assert strip_tatweel(normalized) == normalized

# Bidirectional control removal


@pytest.mark.parametrize(
    "control",
    [
        "\u061c",
        "\u200e",
        "\u200f",
        "\u202a",
        "\u202b",
        "\u202c",
        "\u202d",
        "\u202e",
        "\u2066",
        "\u2067",
        "\u2068",
        "\u2069",
    ],
)
def test_strip_individual_bidi_control(control):
    assert strip_bidi_controls(f"سلا{control}م") == "سلام"


def test_strip_multiple_bidi_controls():
    text = "\u200fسلام\u202b عليكم\u202c\u200e"
    assert strip_bidi_controls(text) == "سلام عليكم"


def test_strip_bidi_controls_from_mixed_script():
    text = "\u200fيكمل ال\u200ediscours\u200f متاعو"
    assert strip_bidi_controls(text) == "يكمل الdiscours متاعو"


def test_strip_bidi_controls_preserves_diacritics():
    assert strip_bidi_controls("\u200fكِتابٌ") == "كِتابٌ"


def test_strip_bidi_controls_preserves_whitespace():
    text = "\u200fسلام\n\n\u200eعليكم"
    assert strip_bidi_controls(text) == "سلام\n\nعليكم"


def test_strip_bidi_controls_preserves_clean_text():
    text = "أهلا وسهلا, café!"
    assert strip_bidi_controls(text) == text


def test_strip_bidi_controls_preserves_emoji():
    text = "👩\u200d💻"
    assert strip_bidi_controls(text) == text


def test_strip_bidi_controls_empty_string():
    assert strip_bidi_controls("") == ""


def test_strip_bidi_controls_is_idempotent():
    normalized = strip_bidi_controls("\u200fسلام\u200e")
    assert strip_bidi_controls(normalized) == normalized

# Invisible character sanitation


@pytest.mark.parametrize(
    "character",
    [
        "\u00ad",  # Soft hyphen
        "\u2060",  # Word joiner
    ],
)
def test_remove_invisible_formatting(character):
    assert strip_invisible_characters(
        f"سلا{character}م"
    ) == "سلام"


def test_convert_zero_width_space():
    assert strip_invisible_characters(
        "سلام\u200bعليكم"
    ) == "سلام عليكم"


def test_preserve_multiple_word_boundaries():
    assert strip_invisible_characters(
        "سلام\u200b\u200bعليكم"
    ) == "سلام  عليكم"


@pytest.mark.parametrize("joiner", ["\u200c", "\u200d"])
def test_remove_joiner_between_arabic_letters(joiner):
    assert strip_invisible_characters(
        f"كت{joiner}اب"
    ) == "كتاب"


@pytest.mark.parametrize("joiner", ["\u200c", "\u200d"])
def test_remove_joiner_at_arabic_word_boundary(joiner):
    assert strip_invisible_characters(
        f"{joiner}سلام{joiner}"
    ) == "سلام"


def test_remove_joiner_next_to_arabic_diacritic():
    assert strip_invisible_characters(
        "كِ\u200dتاب"
    ) == "كِتاب"


@pytest.mark.parametrize(
    "text",
    [
        "👩\u200d💻",
        "👨\u200d👩\u200d👧\u200d👦",
        "❤️",
        "🏳️\u200d🌈",
    ],
)
def test_preserve_emoji_sequences(text):
    assert strip_invisible_characters(text) == text


def test_preserve_joiner_in_non_arabic_script():
    text = "क्\u200dष"
    assert strip_invisible_characters(text) == text


def test_preserve_latin_combining_accents():
    text = "cafe\u0301"
    assert strip_invisible_characters(text) == text


def test_preserve_clean_mixed_script_text():
    text = "سلام, café! 2026"
    assert strip_invisible_characters(text) == text


def test_remove_multiple_invisible_characters():
    text = "س\u00adلام\u200bعلي\u2060كم"
    assert strip_invisible_characters(text) == "سلام عليكم"


def test_remove_consecutive_arabic_joiners():
    assert strip_invisible_characters(
        "كت\u200c\u200dاب"
    ) == "كتاب"


def test_invisible_characters_empty_string():
    assert strip_invisible_characters("") == ""


def test_invisible_character_removal_is_idempotent():
    text = "كت\u200dاب\u200bج\u2060ديد 👩\u200d💻"
    normalized = strip_invisible_characters(text)

    assert strip_invisible_characters(normalized) == normalized
    