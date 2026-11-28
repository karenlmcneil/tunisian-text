from tunisian_text.sanitation import (
    normalize_unicode,
    normalize_whitespace,
    strip_bom,
    strip_tatweel,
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