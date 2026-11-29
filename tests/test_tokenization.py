import pytest

from tunisian_text.tokenization import (
    tokenize_with_spans,
    tokenize,
    count_words,
)

# Basic tokenization


def test_tokenize_arabic_words():
    assert tokenize_with_spans("سلام عليكم") == [
        {
            "surface": "سلام",
            "start": 0,
            "end": 4,
            "script": "arabic",
            "kind": "word",
        },
        {
            "surface": "عليكم",
            "start": 5,
            "end": 10,
            "script": "arabic",
            "kind": "word",
        },
    ]


def test_tokenize_latin_words():
    tokens = tokenize_with_spans("bonjour café")

    assert [t["surface"] for t in tokens] == [
        "bonjour", "café"
    ]
    assert all(t["script"] == "latin" for t in tokens)
    assert all(t["kind"] == "word" for t in tokens)


def test_tokenize_preserves_attached_clitics():
    tokens = tokenize_with_spans("ونحبش كتابهم")

    assert [t["surface"] for t in tokens] == [
        "ونحبش", "كتابهم"
    ]


def test_tokenize_preserves_letter_repetition():
    tokens = tokenize_with_spans("برشاااا")

    assert len(tokens) == 1
    assert tokens[0]["surface"] == "برشاااا"


# Punctuation


def test_tokenize_arabic_punctuation():
    tokens = tokenize_with_spans("اي، صحيح؟")

    assert [t["surface"] for t in tokens] == [
        "اي", "،", "صحيح", "؟"
    ]
    assert [t["kind"] for t in tokens] == [
        "word", "punctuation", "word", "punctuation"
    ]


def test_tokenize_latin_punctuation():
    tokens = tokenize_with_spans("Hello, world!")

    assert [t["surface"] for t in tokens] == [
        "Hello", ",", "world", "!"
    ]


def test_tokenize_repeated_punctuation():
    tokens = tokenize_with_spans("سلام!!!")

    assert [t["surface"] for t in tokens] == [
        "سلام", "!", "!", "!"
    ]


def test_tokenize_ellipsis():
    tokens = tokenize_with_spans("سلام...")

    assert [t["surface"] for t in tokens] == [
        "سلام", ".", ".", "."
    ]


def test_tokenize_unicode_ellipsis():
    tokens = tokenize_with_spans("سلام…")

    assert [t["surface"] for t in tokens] == [
        "سلام", "…"
    ]


# Numbers and symbols


def test_tokenize_standalone_number():
    assert tokenize_with_spans("2026") == [
        {
            "surface": "2026",
            "start": 0,
            "end": 4,
            "script": "common",
            "kind": "number",
        }
    ]


def test_tokenize_eastern_digits():
    tokens = tokenize_with_spans("٢٠٢٦")

    assert tokens[0]["surface"] == "٢٠٢٦"
    assert tokens[0]["kind"] == "number"


def test_tokenize_percentage():
    tokens = tokenize_with_spans("50%")

    assert [t["surface"] for t in tokens] == [
        "50", "%"
    ]


def test_tokenize_symbols():
    tokens = tokenize_with_spans("+ = $")

    assert [t["surface"] for t in tokens] == [
        "+", "=", "$"
    ]
    assert all(t["kind"] == "symbol" for t in tokens)


# Character offsets


def test_repeated_words_have_distinct_offsets():
    tokens = tokenize_with_spans("كتاب كتاب")

    assert [
        (t["start"], t["end"]) for t in tokens
    ] == [(0, 4), (5, 9)]


def test_punctuation_offsets():
    tokens = tokenize_with_spans("سلام!")

    assert [
        (t["surface"], t["start"], t["end"])
        for t in tokens
    ] == [
        ("سلام", 0, 4),
        ("!", 4, 5),
    ]


def test_offsets_across_newlines():
    tokens = tokenize_with_spans("سلام\nمشيت")

    assert [
        (t["start"], t["end"]) for t in tokens
    ] == [(0, 4), (5, 9)]


def test_offsets_with_repeated_whitespace():
    tokens = tokenize_with_spans("  سلام   عليكم  ")

    assert [
        (t["start"], t["end"]) for t in tokens
    ] == [(2, 6), (9, 14)]


# Input integrity


@pytest.mark.parametrize(
    "text",
    [
        "سلام عليكم",
        "اي، صحيح؟",
        "  سلام\n\nعليكم  ",
        "bonjour café!",
        "عام 2026.",
        "كتاب_جديد",
        "$50 + 10",
        "أنا وإنتي",
        "كِتَابٌ",
    ],
)
def test_token_surfaces_match_original_text(text):
    for token in tokenize_with_spans(text):
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )


@pytest.mark.parametrize(
    "text",
    [
        "سلام عليكم!",
        "bonjour café",
        "كتاب_جديد",
        "123 + 456",
        "كِتَابٌ",
        "  سلام\n\nعليكم  ",
    ],
)
def test_no_non_whitespace_characters_lost(text):
    tokens = tokenize_with_spans(text)

    reconstructed = "".join(
        t["surface"] for t in tokens
    )

    expected = "".join(
        char for char in text
        if not char.isspace()
    )

    assert reconstructed == expected


def test_tokenize_does_not_normalize():
    tokens = tokenize_with_spans("أنا ڤلت")

    assert [t["surface"] for t in tokens] == [
        "أنا", "ڤلت"
    ]


@pytest.mark.parametrize("text", ["", " ", "\n\t", "   "])
def test_tokenize_empty_or_whitespace(text):
    assert tokenize_with_spans(text) == []


# Mixed-script tokenization


@pytest.mark.parametrize(
    "text, expected",
    [
        ("الdiscours", ["ال", "discours"]),
        ("filmها", ["film", "ها"]),
        ("بالtrain", ["بال", "train"]),
        ("aاa", ["a", "ا", "a"]),
        ("الfilmمتاعو", ["ال", "film", "متاعو"]),
        ("سلام你好", ["سلام", "你好"]),
        ("helloПривет", ["hello", "Привет"]),
    ],
)
def test_split_mixed_script_words(text, expected):
    tokens = tokenize_with_spans(text)

    assert [t["surface"] for t in tokens] == expected


def test_mixed_script_token_classification():
    tokens = tokenize_with_spans("الdiscours")

    assert [t["script"] for t in tokens] == [
        "arabic", "latin"
    ]

    assert all(t["kind"] == "word" for t in tokens)


def test_mixed_script_offsets():
    assert tokenize_with_spans("الdiscours متاعو") == [
        {
            "surface": "ال",
            "start": 0,
            "end": 2,
            "script": "arabic",
            "kind": "word",
        },
        {
            "surface": "discours",
            "start": 2,
            "end": 10,
            "script": "latin",
            "kind": "word",
        },
        {
            "surface": "متاعو",
            "start": 11,
            "end": 16,
            "script": "arabic",
            "kind": "word",
        },
    ]


# Combining marks


@pytest.mark.parametrize(
    "text",
    [
        "كِتَابٌ",
        "إلّي",
        "برّشة",
        "café",
        "cafe\u0301",
        "franc\u0327ais",
    ],
)
def test_combining_marks_remain_attached(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["start"] == 0
    assert tokens[0]["end"] == len(text)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("الّdiscours", ["الّ", "discours"]),
        ("cafe\u0301ها", ["cafe\u0301", "ها"]),
        ("كِتابfilm", ["كِتاب", "film"]),
        ("الcafe\u0301", ["ال", "cafe\u0301"]),
    ],
)
def test_combining_marks_at_script_boundaries(text, expected):
    tokens = tokenize_with_spans(text)

    assert [t["surface"] for t in tokens] == expected


def test_diacritics_preserve_original_offsets():
    tokens = tokenize_with_spans("إلّي مشيت")

    assert [
        (t["surface"], t["start"], t["end"])
        for t in tokens
    ] == [
        ("إلّي", 0, 4),
        ("مشيت", 5, 9),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "الdiscours",
        "الّdiscours",
        "cafe\u0301ها",
        "الfilmمتاعو!",
        "aاa",
        "سلام你好",
    ],
)
def test_mixed_script_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )


def test_preserve_standalone_combining_mark():
    tokens = tokenize_with_spans("\u0651")

    assert len(tokens) == 1
    assert tokens[0]["surface"] == "\u0651"
    assert tokens[0]["kind"] == "other"


# Latin apostrophes and contractions


@pytest.mark.parametrize(
    "text",
    [
        "l'école",
        "l’école",
        "aujourd'hui",
        "aujourd’hui",
        "don't",
        "it's",
        "qu'est-ce",
        "d'accord",
        "c'est",
    ],
)
def test_latin_apostrophes(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "word"
    assert tokens[0]["script"] == "latin"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("'bonjour'", ["'", "bonjour", "'"]),
        ("’bonjour’", ["’", "bonjour", "’"]),
        ("سلام'عليكم", ["سلام", "'", "عليكم"]),
        ("l' école", ["l", "'", "école"]),
    ],
)
def test_apostrophes_outside_latin_words(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Hyphenated words


@pytest.mark.parametrize(
    "text",
    [
        "peut-être",
        "rendez-vous",
        "arc-en-ciel",
        "well-known",
        "COVID-19",
        "COVID‑19",  # Nonbreaking hyphen
    ],
)
def test_latin_hyphenated_words(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["script"] == "latin"
    assert tokens[0]["kind"] == "word"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("تونس-صفاقس", ["تونس", "-", "صفاقس"]),
        ("bonjour-سلام", ["bonjour", "-", "سلام"]),
        ("-bonjour", ["-", "bonjour"]),
        ("bonjour-", ["bonjour", "-"]),
        ("bonjour--salut", ["bonjour", "-", "-", "salut"]),
        ("bonjour—salut", ["bonjour", "—", "salut"]),
        ("10-20", ["10", "-", "20"]),
    ],
)
def test_hyphens_outside_latin_words(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Arabizi and alphanumeric words


@pytest.mark.parametrize(
    "text",
    [
        "3lech",
        "7abibi",
        "3aslema",
        "ma7abbech",
        "9al",
        "5ouya",
        "n7ebbek",
        "3andek",
        "barcha3",
        "7atta",
        "G7",
        "H2O",
    ],
)
def test_latin_alphanumeric_words(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["script"] == "latin"
    assert tokens[0]["kind"] == "word"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("عام2026", ["عام", "2026"]),
        ("2026عام", ["2026", "عام"]),
        ("سلام3lech", ["سلام", "3lech"]),
        ("3lechسلام", ["3lech", "سلام"]),
        ("الCOVID-19", ["ال", "COVID-19"]),
        ("الfilmها", ["ال", "film", "ها"]),
        ("123", ["123"]),
    ],
)
def test_mixed_script_alphanumeric_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Character offsets and integrity


def test_latin_apostrophe_offsets():
    tokens = tokenize_with_spans("مشيت l'école.")

    assert [
        (t["surface"], t["start"], t["end"])
        for t in tokens
    ] == [
        ("مشيت", 0, 4),
        ("l'école", 5, 12),
        (".", 12, 13),
    ]


def test_arabizi_offsets():
    tokens = tokenize_with_spans("3lech 3lech!")

    assert [
        (t["surface"], t["start"], t["end"])
        for t in tokens
    ] == [
        ("3lech", 0, 5),
        ("3lech", 6, 11),
        ("!", 11, 12),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "مشيت l'école.",
        "3lech ma7abbech?",
        "الCOVID-19",
        "peut-être",
        "l’e\u0301cole",
        "تونس-صفاقس",
        "عام2026",
        "c'est vrai!",
    ],
)
def test_latin_special_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )


# Numerical expressions


@pytest.mark.parametrize(
    "text",
    [
        "12.5",
        "12,5",
        "12٫5",
        "0.75",
        "0,75",
        "١٢٫٥",
        "1,000",
        "1.000",
        "1٬000",
        "١٬٠٠٠",
        "1,000,000",
        "1.000.000",
        "1,000.50",
        "1.000,50",
        "1٬000٫50",
        "١٬٠٠٠٫٥٠",
    ],
)
def test_numeric_expressions_remain_together(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "number"
    assert tokens[0]["script"] == "common"


# Numerical punctuation boundaries


@pytest.mark.parametrize(
    "text, expected",
    [
        ("50%", ["50", "%"]),
        ("50٪", ["50", "٪"]),
        ("$100", ["$", "100"]),
        ("100€", ["100", "€"]),
        ("-12.5", ["-", "12.5"]),
        ("+12.5", ["+", "12.5"]),
        ("12.", ["12", "."]),
        ("12,", ["12", ","]),
        (".12", [".", "12"]),
        ("12..5", ["12", ".", ".", "5"]),
        ("12،5", ["12", "،", "5"]),
        ("10-20", ["10", "-", "20"]),
        ("28/11/2026", ["28", "/", "11", "/", "2026"]),
        ("12:30", ["12", ":", "30"]),
        ("1 000", ["1", "000"]),
        ("2+3", ["2", "+", "3"]),
    ],
)
def test_numeric_punctuation_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Numbers embedded in text


@pytest.mark.parametrize(
    "text, expected",
    [
        ("عام2026", ["عام", "2026"]),
        ("2026عام", ["2026", "عام"]),
        ("السوم 12.5 دينار", ["السوم", "12.5", "دينار"]),
        ("12,5دينار", ["12,5", "دينار"]),
        ("السوم ١٢٫٥ د", ["السوم", "١٢٫٥", "د"]),
        ("Prix: 1.000,50€", ["Prix", ":", "1.000,50", "€"]),
    ],
)
def test_numbers_in_mixed_text(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Regression tests for Arabizi


@pytest.mark.parametrize(
    "text",
    [
        "3lech",
        "7abibi",
        "ma7abbech",
        "COVID-19",
        "H2O",
    ],
)
def test_numeric_rules_preserve_latin_words(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "word"


# Character offsets


def test_numeric_expression_offsets():
    assert tokenize_with_spans("12.5 د") == [
        {
            "surface": "12.5",
            "start": 0,
            "end": 4,
            "script": "common",
            "kind": "number",
        },
        {
            "surface": "د",
            "start": 5,
            "end": 6,
            "script": "arabic",
            "kind": "word",
        },
    ]


def test_repeated_numeric_expression_offsets():
    tokens = tokenize_with_spans("12.5 12.5")

    assert [
        (t["start"], t["end"]) for t in tokens
    ] == [(0, 4), (5, 9)]


@pytest.mark.parametrize(
    "text",
    [
        "السوم 12.5 دينار",
        "1.000,50€",
        "١٬٠٠٠٫٥٠",
        "28/11/2026",
        "-12.5",
        "50%",
        "12..5",
    ],
)
def test_numeric_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )

# URLs


@pytest.mark.parametrize(
    "text",
    [
        "https://example.com",
        "http://example.tn",
        "www.example.tn",
        "https://example.com/page",
        "https://example.com/page?id=123",
        "https://example.com/page?a=1&b=2",
        "https://example.com/page#section",
        "https://example.com/تونس",
        "HTTPS://example.com",
        "https://example.com/a-b_c",
    ],
)
def test_tokenize_url(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "url"


@pytest.mark.parametrize(
    "text, expected",
    [
        (
            "https://example.com.",
            ["https://example.com", "."],
        ),
        (
            "https://example.com!",
            ["https://example.com", "!"],
        ),
        (
            "https://example.com،",
            ["https://example.com", "،"],
        ),
        (
            "https://example.com؟",
            ["https://example.com", "؟"],
        ),
        (
            "(https://example.com)",
            ["(", "https://example.com", ")"],
        ),
        (
            "https://example.com...",
            ["https://example.com", ".", ".", "."],
        ),
        (
            "شوف https://example.com توا",
            ["شوف", "https://example.com", "توا"],
        ),
    ],
)
def test_url_punctuation_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Email addresses


@pytest.mark.parametrize(
    "text",
    [
        "info@example.com",
        "contact@example.tn",
        "first.last@example.com",
        "user_name@example.com",
        "user+tag@example.com",
        "user123@example.com",
        "user@mail.example.com",
    ],
)
def test_tokenize_email(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "email"


@pytest.mark.parametrize(
    "text, expected",
    [
        (
            "info@example.com.",
            ["info@example.com", "."],
        ),
        (
            "(info@example.com)",
            ["(", "info@example.com", ")"],
        ),
        (
            "ابعثلي على info@example.tn",
            ["ابعثلي", "على", "info@example.tn"],
        ),
    ],
)
def test_email_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Hashtags


@pytest.mark.parametrize(
    "text",
    [
        "#تونس",
        "#تونس_الخضراء",
        "#Tunisia",
        "#Tunisia2026",
        "#تونسTunisia",
        "#3aslema",
        "#برّشة",
        "#café",
        "#2026",
    ],
)
def test_tokenize_hashtag(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "hashtag"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("#تونس!", ["#تونس", "!"]),
        ("#تونس،", ["#تونس", "،"]),
        ("#تونس #صفاقس", ["#تونس", "#صفاقس"]),
        ("#تونس#صفاقس", ["#تونس", "#صفاقس"]),
        ("#تونس-صفاقس", ["#تونس", "-", "صفاقس"]),
        ("# تونس", ["#", "تونس"]),
        ("#", ["#"]),
    ],
)
def test_hashtag_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Mentions


@pytest.mark.parametrize(
    "text",
    [
        "@username",
        "@user_name",
        "@user123",
        "@محمد",
        "@محمد123",
        "@userمحمد",
    ],
)
def test_tokenize_mention(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "mention"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("@username!", ["@username", "!"]),
        ("@محمد،", ["@محمد", "،"]),
        ("@user1 @user2", ["@user1", "@user2"]),
        ("@ user", ["@", "user"]),
        ("@", ["@"]),
    ],
)
def test_mention_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Classification


def test_hashtag_script_classification():
    tokens = tokenize_with_spans("#تونس #Tunisia #تونسTN")

    assert [t["script"] for t in tokens] == [
        "arabic", "latin", "mixed"
    ]


def test_standalone_social_markers_are_punctuation():
    tokens = tokenize_with_spans("# @")

    assert all(t["kind"] == "punctuation" for t in tokens)


def test_email_takes_precedence_over_mention():
    tokens = tokenize_with_spans("info@example.com")

    assert len(tokens) == 1
    assert tokens[0]["kind"] == "email"


def test_url_takes_precedence_over_hashtag():
    tokens = tokenize_with_spans(
        "https://example.com/page#section"
    )

    assert len(tokens) == 1
    assert tokens[0]["kind"] == "url"


# Character offsets and integrity


def test_hashtag_offsets():
    assert tokenize_with_spans("#تونس!") == [
        {
            "surface": "#تونس",
            "start": 0,
            "end": 5,
            "script": "arabic",
            "kind": "hashtag",
        },
        {
            "surface": "!",
            "start": 5,
            "end": 6,
            "script": "common",
            "kind": "punctuation",
        },
    ]


@pytest.mark.parametrize(
    "text",
    [
        "شوف https://example.com.",
        "ابعثلي info@example.tn",
        "#تونس_الخضراء!",
        "@محمد شنية اخبارك؟",
        "#تونسTunisia",
        "https://example.com/page?a=1&b=2",
        "#برّشة",
        "(https://example.com)",
        "سلام @user123 #تونس",
    ],
)
def test_special_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )


# Emoji tokenization


@pytest.mark.parametrize(
    "text",
    [
        "😂",
        "😊",
        "👍",
        "👍🏽",
        "❤️",
        "👩\u200d💻",
        "👨\u200d👩\u200d👧\u200d👦",
        "🇹🇳",
        "🇫🇷",
        "🏳️\u200d🌈",
        "1️⃣",
        "#️⃣",
        "*️⃣",
        "☀️",
    ],
)
def test_tokenize_emoji(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "emoji"
    assert tokens[0]["script"] == "common"
    assert tokens[0]["start"] == 0
    assert tokens[0]["end"] == len(text)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("😂😂😂", ["😂", "😂", "😂"]),
        ("👍🏽👍🏻", ["👍🏽", "👍🏻"]),
        ("🇹🇳🇫🇷", ["🇹🇳", "🇫🇷"]),
        ("❤️😂", ["❤️", "😂"]),
        ("سلام😂", ["سلام", "😂"]),
        ("😂سلام", ["😂", "سلام"]),
        ("برشة❤️برشة", ["برشة", "❤️", "برشة"]),
        ("bonjour😊!", ["bonjour", "😊", "!"]),
        ("#تونس🇹🇳", ["#تونس", "🇹🇳"]),
        ("@user😂", ["@user", "😂"]),
        ("2026😂", ["2026", "😂"]),
        ("1️⃣2️⃣", ["1️⃣", "2️⃣"]),
    ],
)
def test_emoji_token_boundaries(text, expected):
    assert [
        t["surface"] for t in tokenize_with_spans(text)
    ] == expected


# Ordinary characters must not be misclassified as emojis.


@pytest.mark.parametrize(
    "text, expected_kind",
    [
        ("1", "number"),
        ("2026", "number"),
        ("#", "punctuation"),
        ("*", "punctuation"),
        ("@", "punctuation"),
        ("+", "symbol"),
        ("$", "symbol"),
        ("=", "symbol"),
        ("كتاب", "word"),
        ("café", "word"),
    ],
)
def test_ordinary_characters_are_not_emoji(
    text, expected_kind
):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["kind"] == expected_kind


# Emoji character offsets


def test_compound_emoji_offsets():
    assert tokenize_with_spans("سلام👩\u200d💻!") == [
        {
            "surface": "سلام",
            "start": 0,
            "end": 4,
            "script": "arabic",
            "kind": "word",
        },
        {
            "surface": "👩\u200d💻",
            "start": 4,
            "end": 7,
            "script": "common",
            "kind": "emoji",
        },
        {
            "surface": "!",
            "start": 7,
            "end": 8,
            "script": "common",
            "kind": "punctuation",
        },
    ]


def test_flag_emoji_offsets():
    tokens = tokenize_with_spans("🇹🇳 تونس")

    assert [
        (t["surface"], t["start"], t["end"])
        for t in tokens
    ] == [
        ("🇹🇳", 0, 2),
        ("تونس", 3, 7),
    ]


def test_repeated_emoji_offsets():
    tokens = tokenize_with_spans("😂😂😂")

    assert [
        (t["start"], t["end"]) for t in tokens
    ] == [(0, 1), (1, 2), (2, 3)]


# Integrity and regression tests


@pytest.mark.parametrize(
    "text",
    [
        "سلام👩\u200d💻!",
        "🇹🇳 تونس 🇫🇷",
        "👍🏽👍🏻",
        "❤️😂",
        "1️⃣2️⃣",
        "#تونس🇹🇳",
        "👨\u200d👩\u200d👧\u200d👦",
        "كِتاب café\u0301 😂",
    ],
)
def test_emoji_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )

def test_normalization_preserves_compound_emoji():
    from tunisian_text.normalization import normalize_text

    text = "\u200fأَنا نحبّ تونس 🇹🇳👩\u200d💻!"

    normalized = normalize_text(text)
    tokens = tokenize_with_spans(normalized)

    assert [
        t["surface"] for t in tokens
    ] == [
        "انا",
        "نحب",
        "تونس",
        "🇹🇳",
        "👩\u200d💻",
        "!",
    ]

    assert [
        t["kind"] for t in tokens
    ] == [
        "word",
        "word",
        "word",
        "emoji",
        "emoji",
        "punctuation",
    ]

# Simple tokenization API


@pytest.mark.parametrize(
    "text, expected",
    [
        ("سلام عليكم", ["سلام", "عليكم"]),
        ("انا نمشي.", ["انا", "نمشي", "."]),
        ("الdiscours", ["ال", "discours"]),
        ("l'école", ["l'école"]),
        ("3lech?", ["3lech", "?"]),
        ("12.5 دينار", ["12.5", "دينار"]),
        ("#تونس!", ["#تونس", "!"]),
        ("@username", ["@username"]),
        ("🇹🇳❤️", ["🇹🇳", "❤️"]),
        ("", []),
        (" \n\t ", []),
    ],
)
def test_tokenize(text, expected):
    assert tokenize(text) == expected


def test_tokenize_does_not_normalize():
    assert tokenize("أنا ڤلت") == ["أنا", "ڤلت"]


@pytest.mark.parametrize(
    "text",
    [
        "سلام عليكم!",
        "الdiscours",
        "3lech ma7abbech?",
        "السوم 12.5 دينار",
        "#تونس 🇹🇳",
        "https://example.tn",
    ],
)
def test_tokenize_matches_detailed_tokens(text):
    assert tokenize(text) == [
        t["surface"]
        for t in tokenize_with_spans(text)
    ]


# Word counting


@pytest.mark.parametrize(
    "text, expected",
    [
        ("سلام عليكم", 2),
        ("انا نمشي.", 2),
        ("سلام!!!", 1),
        ("الdiscours", 2),
        ("l'école", 1),
        ("3lech ma7abbech", 2),
        ("كتابهم ونحبش", 2),
        ("عام 2026", 1),
        ("12.5", 0),
        ("#تونس", 0),
        ("@username", 0),
        ("https://example.tn", 0),
        ("info@example.tn", 0),
        ("😂 🇹🇳 ❤️", 0),
        ("+ = $", 0),
        ("!!!", 0),
        ("", 0),
        (" \n\t ", 0),
    ],
)
def test_count_words(text, expected):
    assert count_words(text) == expected


def test_count_words_including_numbers():
    assert count_words(
        "عام 2026",
        include_numbers=True,
    ) == 2


def test_count_words_including_decimal_numbers():
    assert count_words(
        "السوم 12.5 دينار",
        include_numbers=True,
    ) == 3


def test_count_words_including_numbers_excludes_special_tokens():
    text = "عام 2026 #تونس @user 😂!"

    assert count_words(
        text,
        include_numbers=True,
    ) == 2


def test_count_words_is_consistent_with_token_kinds():
    text = "انا مشيت لتونس عام 2026 🇹🇳!"

    tokens = tokenize_with_spans(text)

    expected = sum(
        t["kind"] == "word"
        for t in tokens
    )

    assert count_words(text) == expected


# Forum and traditional text emoticons


@pytest.mark.parametrize(
    "text",
    [
        ":bang:",
        ":tunis:",
        ":satelite:",
        ":laugh:",
        ":besmellah2:",
        ":sm-laugh:",
        ":sm-think:",
        ":emot15:",
        ":1:",
        ":85:",
        ":117:",
        ":)",
        ":-)",
        ":(",
        ":-(",
        ":D",
        ":-D",
        ";)",
        ";-)",
        ":P",
        ":-P",
        ":p",
        "o_O",
    ],
)
def test_tokenize_emoticon(text):
    tokens = tokenize_with_spans(text)

    assert len(tokens) == 1
    assert tokens[0]["surface"] == text
    assert tokens[0]["kind"] == "emoticon"
    assert tokens[0]["script"] == "common"
    assert tokens[0]["start"] == 0
    assert tokens[0]["end"] == len(text)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("باهي:bang:برشة", ["باهي", ":bang:", "برشة"]),
        (":bang::bang:", [":bang:", ":bang:"]),
        ("سلام :)", ["سلام", ":)"]),
        ("سلام:D", ["سلام", ":D"]),
        (":tunis:🇹🇳", [":tunis:", "🇹🇳"]),
        ("😂:laugh:", ["😂", ":laugh:"]),
        (":bang:!", [":bang:", "!"]),
        ("#تونس :tunis:", ["#تونس", ":tunis:"]),
        ("@user :)", ["@user", ":)"]),
    ],
)
def test_emoticon_boundaries(text, expected):
    assert tokenize(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("12:30", ["12", ":", "30"]),
        ("10:20:30", ["10", ":", "20", ":", "30"]),
        ("12:30:45", ["12", ":", "30", ":", "45"]),
        ("Prix: 50", ["Prix", ":", "50"]),
        ("Note:bonjour", ["Note", ":", "bonjour"]),
        ("Note:Paris", ["Note", ":", "Paris"]),
        (":", [":"]),
        ("::", [":", ":"]),
        ("https://example.tn", ["https://example.tn"]),
        ("info@example.tn", ["info@example.tn"]),
    ],
)
def test_emoticon_rules_preserve_other_tokens(
    text, expected
):
    assert tokenize(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        (":bang:", 0),
        (":bang::bang:", 0),
        ("باهي:bang:برشة", 2),
        (":D", 0),
        ("o_O", 0),
        (":85:", 0),
        ("نحب تونس :tunis:", 2),
        ("ههههههه", 1),
        ("ههه باهي ههههه", 3),
        ("3lech :laugh:", 1),
    ],
)
def test_emoticons_excluded_from_word_count(
    text, expected
):
    assert count_words(text) == expected


def test_emoticon_offsets():
    assert tokenize_with_spans("باهي:bang:") == [
        {
            "surface": "باهي",
            "start": 0,
            "end": 4,
            "script": "arabic",
            "kind": "word",
        },
        {
            "surface": ":bang:",
            "start": 4,
            "end": 10,
            "script": "common",
            "kind": "emoticon",
        },
    ]


@pytest.mark.parametrize(
    "text",
    [
        "باهي:bang:برشة",
        ":bang::bang:",
        "سلام :-D!",
        "12:30:45",
        ":tunis:🇹🇳",
        "إلّي ڤال :laugh:",
    ],
)
def test_emoticon_token_integrity(text):
    tokens = tokenize_with_spans(text)

    for token in tokens:
        assert text[token["start"]:token["end"]] == (
            token["surface"]
        )

    assert "".join(
        t["surface"] for t in tokens
    ) == "".join(
        c for c in text if not c.isspace()
    )