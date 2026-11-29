import pytest

from tunisian_text.normalization import (
    normalize_alef,
    normalize_gaf,
    strip_vocalization,
    normalize_digits,
    normalize_text,
)


# Alef normalization


@pytest.mark.parametrize("alef", ["أ", "إ", "آ", "ٱ", "ا"])
def test_normalize_alef_variants(alef):
    assert normalize_alef(alef) == "ا"


def test_normalize_alef_in_text():
    assert normalize_alef("أنا وإنتي") == "انا وانتي"


def test_normalize_alef_preserves_other_hamzas():
    text = "ء ؤ ئ"
    assert normalize_alef(text) == text


def test_normalize_alef_preserves_yaa_and_maqsura():
    text = "على علي"
    assert normalize_alef(text) == text


# Gaf normalization


def test_normalize_gaf_variant():
    assert normalize_gaf("ڤال") == "ڨال"


def test_normalize_gaf_preserves_canonical_gaf():
    assert normalize_gaf("ڨال") == "ڨال"


def test_normalize_gaf_preserves_qaf():
    assert normalize_gaf("قال") == "قال"


def test_normalize_gaf_preserves_other_letters():
    text = "ف ك گ"
    assert normalize_gaf(text) == text


def test_normalize_multiple_gafs():
    assert normalize_gaf("ڤال ڨال قال") == "ڨال ڨال قال"


# Arabic vocalization removal


@pytest.mark.parametrize(
    "mark",
    [
        "\u064b",  # Fathatan
        "\u064c",  # Dammatan
        "\u064d",  # Kasratan
        "\u064e",  # Fatha
        "\u064f",  # Damma
        "\u0650",  # Kasra
        "\u0651",  # Shadda
        "\u0652",  # Sukun
        "\u0670",  # Dagger alef
    ],
)
def test_strip_individual_vocalization_mark(mark):
    assert strip_vocalization(f"ك{mark}تاب") == "كتاب"


@pytest.mark.parametrize(
    "original, expected",
    [
        ("كِتَابٌ", "كتاب"),
        ("برّشة", "برشة"),
        ("حَقّ", "حق"),
        ("إلّي", "إلي"),
        ("هٰذا", "هذا"),
    ],
)
def test_strip_vocalized_words(original, expected):
    assert strip_vocalization(original) == expected


def test_strip_vocalization_preserves_hamza():
    text = "أ إ آ ء ؤ ئ"
    assert strip_vocalization(text) == text


def test_strip_vocalization_preserves_combining_hamza():
    text = "ا\u0654 ا\u0655"
    assert strip_vocalization(text) == text


def test_strip_vocalization_preserves_latin_accents():
    text = "café période cafe\u0301"
    assert strip_vocalization(text) == text


def test_strip_vocalization_preserves_emoji():
    text = "👩\u200d💻 ❤️"
    assert strip_vocalization(text) == text


# Numeral normalization


def test_normalize_all_eastern_digits():
    assert normalize_digits("٠١٢٣٤٥٦٧٨٩") == "0123456789"


def test_normalize_number_in_text():
    assert normalize_digits("عام ٢٠٢٦") == "عام 2026"


def test_preserve_western_digits():
    assert normalize_digits("0123456789") == "0123456789"


def test_normalize_mixed_digits():
    assert normalize_digits("20٢٦") == "2026"


def test_normalize_digits_preserves_numeric_punctuation():
    assert normalize_digits("١٢٫٥") == "12٫5"


def test_normalize_digits_preserves_other_numeric_forms():
    text = "① ½ ²"
    assert normalize_digits(text) == text


# Combined normalization pipeline


def test_normalize_text_combined():
    text = "أَنا ڤلْت إلّي عام ٢٠٢٦"

    assert normalize_text(text) == "انا ڨلت الي عام 2026"


def test_normalize_text_includes_sanitation():
    text = "\ufeff\u200fﻷنّي\u00a0ڤلــت"

    assert normalize_text(text) == "لاني ڨلت"


def test_normalize_text_handles_decomposed_alef():
    assert normalize_text("ا\u0654نا") == "انا"


def test_normalize_text_handles_alef_wasla():
    assert normalize_text("ٱلكتاب") == "الكتاب"


def test_normalize_text_preserves_orthographic_distinctions():
    text = "على علي حكاية حكايه قال ڨال مسؤول رئيس"
    assert normalize_text(text) == text


def test_normalize_text_preserves_dialectal_variation():
    text = "برشا برشة"
    assert normalize_text(text) == text


def test_normalize_text_preserves_letter_repetition():
    text = "برشاااا ههههه لاااا"
    assert normalize_text(text) == text


def test_normalize_text_preserves_punctuation():
    text = "سلام، لاباس؟ Oui!"
    assert normalize_text(text) == text


def test_normalize_text_preserves_mixed_script_words():
    text = "يكمل الdiscours متاعو"
    assert normalize_text(text) == text


def test_normalize_text_preserves_document_structure():
    text = "  أنا\n\nإنتي   وهو\tوهي  "
    expected = "  انا\n\nانتي   وهو\tوهي  "

    assert normalize_text(text) == expected


def test_normalize_text_preserves_non_arabic_text():
    text = "café, période, hello! 👩\u200d💻"
    assert normalize_text(text) == text


@pytest.mark.parametrize(
    "function",
    [
        normalize_alef,
        normalize_gaf,
        strip_vocalization,
        normalize_digits,
        normalize_text,
    ],
)
def test_normalization_empty_string(function):
    assert function("") == ""


@pytest.mark.parametrize(
    "function",
    [
        normalize_alef,
        normalize_gaf,
        strip_vocalization,
        normalize_digits,
        normalize_text,
    ],
)
def test_normalization_is_idempotent(function):
    text = "\ufeffأَنا ڤلْت إلّي عام ٢٠٢٦ café"
    normalized = function(text)

    assert function(normalized) == normalized
    