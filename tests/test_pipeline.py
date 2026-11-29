import pytest

from tunisian_text.normalization import normalize_text
from tunisian_text.sanitation import sanitize_text
from tunisian_text.tokenization import (
    tokenize,
    tokenize_with_spans,
    count_words,
)


@pytest.mark.parametrize(
    "source, expected_normalized, expected_tokens",
    [
        pytest.param(
            "\ufeff\u200fأَنا نحبّ نمشي.",
            "انا نحب نمشي.",
            ["انا", "نحب", "نمشي", "."],
            id="print-diacritics-and-controls",
        ),
        pytest.param(
            "ﻛﺘــﺎﺏ ڤديم",
            "كتاب ڨديم",
            ["كتاب", "ڨديم"],
            id="ocr-presentation-forms",
        ),
        pytest.param(
            "مشيت بالtrain للـgare.",
            "مشيت بالtrain للgare.",
            ["مشيت", "بال", "train", "لل", "gare", "."],
            id="spoken-code-switching",
        ),
        pytest.param(
            "3lech ما مشيتش؟ 😂 #تونس",
            "3lech ما مشيتش؟ 😂 #تونس",
            ["3lech", "ما", "مشيتش", "؟", "😂", "#تونس"],
            id="online-arabizi",
        ),
        pytest.param(
            "السوم ١٢٫٥ دينار",
            "السوم 12٫5 دينار",
            ["السوم", "12٫5", "دينار"],
            id="numeric-normalization",
        ),
        pytest.param(
            "@user شوف https://example.tn!",
            "@user شوف https://example.tn!",
            ["@user", "شوف", "https://example.tn", "!"],
            id="online-special-tokens",
        ),
        pytest.param(
            "أنا\u00a0وإنتي\r\n\r\nمشينا.",
            "انا وانتي\n\nمشينا.",
            ["انا", "وانتي", "مشينا", "."],
            id="document-structure",
        ),
    ],
)
def test_complete_pipeline(
    source,
    expected_normalized,
    expected_tokens,
):
    normalized = normalize_text(source)

    assert normalized == expected_normalized
    assert tokenize(normalized) == expected_tokens

    tokens = tokenize_with_spans(normalized)

    for token in tokens:
        assert normalized[
            token["start"]:token["end"]
        ] == token["surface"]


def test_sanitation_and_normalization_are_distinct():
    source = "\u200fإلّي ڤال"

    sanitized = sanitize_text(source)
    normalized = normalize_text(source)

    assert sanitized == "إلّي ڤال"
    assert normalized == "الي ڨال"


def test_source_text_remains_unchanged():
    source = "\u200fأَنا ڤلت"

    normalized = normalize_text(source)
    tokenize_with_spans(normalized)

    assert source == "\u200fأَنا ڤلت"


def test_complete_pipeline_is_idempotent():
    source = "\ufeffإلّي ڤال عام ٢٠٢٦ 😂"

    normalized = normalize_text(source)

    assert normalize_text(normalized) == normalized
    assert tokenize(
        normalize_text(normalized)
    ) == tokenize(normalized)


def test_space_delimited_parser_input():
    source = "إلّي يحبّ الfilm، يمشي."

    parser_input = " ".join(
        tokenize(normalize_text(source))
    )

    assert parser_input == "الي يحب ال film ، يمشي ."


def test_evaluation_sample_word_count():
    source = "أَنا مشيت لتونس عام ٢٠٢٦."

    normalized = normalize_text(source)

    assert count_words(normalized) == 4
    assert count_words(
        normalized,
        include_numbers=True,
    ) == 5

    assert len(tokenize(normalized)) == 6


@pytest.mark.parametrize(
    "text",
    [
        "كتاب كتاب كتاب",
        "  سلام\n\nعليكم  ",
        "كِتاب cafe\u0301",
        "الّdiscours!",
        "3lech l'école?",
        "السوم 12.5 دينار",
        "👩\u200d💻 🇹🇳 👍🏽",
        "#تونس @user https://example.tn.",
        "\u200fأنا\u200bنمشي",
        "كتاب_جديد",
    ],
)
def test_token_span_integrity(text):
    tokens = tokenize_with_spans(text)
    previous_end = 0

    for token in tokens:
        start = token["start"]
        end = token["end"]

        # Valid, non-empty character span.
        assert 0 <= start < end <= len(text)

        # No overlapping or out-of-order tokens.
        assert start >= previous_end

        # Only whitespace may occur between tokens.
        gap = text[previous_end:start]
        assert not gap or gap.isspace()

        # Surface is an exact substring.
        assert text[start:end] == token["surface"]

        previous_end = end

    # Only whitespace may remain after the last token.
    tail = text[previous_end:]
    assert not tail or tail.isspace()


def test_normalization_preserves_forum_emoticons():
    source = (
        "\u200fإلّي ڤال هكّا :bang: "
        "عندو الحق :tunis:"
    )

    normalized = normalize_text(source)

    assert normalized == (
        "الي ڨال هكا :bang: عندو الحق :tunis:"
    )

    assert tokenize(normalized) == [
        "الي",
        "ڨال",
        "هكا",
        ":bang:",
        "عندو",
        "الحق",
        ":tunis:",
    ]

    assert count_words(normalized) == 5
