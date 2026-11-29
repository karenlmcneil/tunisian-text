import pytest

from tunisian_text.sanitation import (
    normalize_unicode,
    normalize_whitespace,
    strip_bom,
    strip_tatweel,
    strip_bidi_controls,
    strip_invisible_characters,
    normalize_arabic_presentation_forms,
    sanitize_text,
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


# Arabic presentation form normalization


@pytest.mark.parametrize(
    "original, expected",
    [
        ("ﻛﺘﺎﺏ", "كتاب"),
        ("\ufefb", "لا"),
        ("\ufefc", "لا"),
        ("\ufef7", "لأ"),
        ("\ufef8", "لأ"),
        ("\ufef9", "لإ"),
        ("\ufefa", "لإ"),
        ("\ufef5", "لآ"),
        ("\ufef6", "لآ"),
        ("\ufdf2", "الله"),
        ("\ufb8e", "ک"),
    ],
)
def test_normalize_arabic_presentation_forms(original, expected):
    assert normalize_arabic_presentation_forms(original) == expected


def test_presentation_forms_preserve_compatibility_characters():
    text = "① ² ½ Ⅳ ﬁ"
    assert normalize_arabic_presentation_forms(text) == text


def test_presentation_forms_preserve_tunisian_letters():
    text = "ڨ ڤ ق"
    assert normalize_arabic_presentation_forms(text) == text


def test_presentation_forms_preserve_alef_variants():
    text = "أ إ آ ٱ"
    assert normalize_arabic_presentation_forms(text) == text


def test_presentation_forms_preserve_mixed_script():
    assert normalize_arabic_presentation_forms(
        "ﻛﺘﺎﺏ café ①"
    ) == "كتاب café ①"


def test_presentation_forms_preserve_diacritics():
    assert normalize_arabic_presentation_forms(
        "\ufe76"
    ) == "\u064e"


def test_presentation_forms_preserve_whitespace():
    assert normalize_arabic_presentation_forms(
        "  ﻻ\n\nﻷ  "
    ) == "  لا\n\nلأ  "


def test_presentation_forms_empty_string():
    assert normalize_arabic_presentation_forms("") == ""


def test_presentation_forms_are_idempotent():
    normalized = normalize_arabic_presentation_forms("ﻛﺘﺎﺏ ﻷ")
    assert normalize_arabic_presentation_forms(normalized) == normalized


# Combined technical sanitation pipeline


def test_sanitize_text_combined():
    text = (
        "\ufeff"
        "\u200f"
        "ﻛﺘــﺎﺏ"
        "\u00a0"
        "ج\u200dديد"
        "\r\n"
        "ا\u0654نا"
    )

    assert sanitize_text(text) == "كتاب جديد\nأنا"


def test_sanitize_text_preserves_linguistic_distinctions():
    text = "أ إ آ ٱ ڨ ڤ ق ى ي ة ه ؤ ئ ء"
    assert sanitize_text(text) == text


def test_sanitize_text_preserves_vocalization():
    text = "كِتَابٌ برّشة"
    assert sanitize_text(text) == text


def test_sanitize_text_preserves_numbers():
    text = "2026 ٢٠٢٦"
    assert sanitize_text(text) == text


def test_sanitize_text_preserves_punctuation():
    text = "سلام، لاباس؟ Oui!"
    assert sanitize_text(text) == text


def test_sanitize_text_preserves_document_structure():
    text = "  سلام\r\n\r\nعليكم   الناس\tالكل  "
    expected = "  سلام\n\nعليكم   الناس\tالكل  "

    assert sanitize_text(text) == expected


def test_sanitize_text_preserves_emoji():
    text = "\u200fسلام 👩\u200d💻"
    assert sanitize_text(text) == "سلام 👩\u200d💻"


def test_sanitize_text_preserves_non_arabic_compatibility():
    text = "ﻻ café ① ½ ²"
    assert sanitize_text(text) == "لا café ① ½ ²"


def test_sanitize_text_composes_after_control_removal():
    assert sanitize_text("ا\u200f\u0654") == "أ"


def test_sanitize_text_composes_after_presentation_expansion():
    assert sanitize_text("\ufe8d\u0654") == "أ"


def test_sanitize_text_empty_string():
    assert sanitize_text("") == ""


def test_sanitize_text_is_idempotent():
    text = "\ufeff\u200fﻛﺘــﺎﺏ\u200bج\u200dديد\r\nا\u0654نا"
    sanitized = sanitize_text(text)

    assert sanitize_text(sanitized) == sanitized
    