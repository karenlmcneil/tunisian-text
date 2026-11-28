from tunisian_text.sanitation import normalize_unicode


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