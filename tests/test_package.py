from importlib.metadata import version


def test_package_import():
    import tunisian_text

    assert tunisian_text is not None


def test_package_version():
    assert version("tunisian-text") == "0.1.0"


def test_public_api_imports():
    from tunisian_text import (
        sanitize_text,
        normalize_text,
        Script,
        character_script,
        detect_script,
        tokenize,
        tokenize_with_spans,
        count_words,
    )

    assert sanitize_text("\u200fسلام") == "سلام"
    assert normalize_text("أَنا ڤلت") == "انا ڨلت"

    assert character_script("ا") == Script.ARABIC
    assert detect_script("الfilm") == Script.MIXED

    assert tokenize("سلام!") == ["سلام", "!"]
    assert tokenize_with_spans("سلام")[0]["start"] == 0
    assert count_words("سلام عليكم!") == 2


def test_public_api_exports():
    import tunisian_text

    expected = {
        "sanitize_text",
        "normalize_text",
        "Script",
        "character_script",
        "detect_script",
        "tokenize",
        "tokenize_with_spans",
        "count_words",
    }

    assert set(tunisian_text.__all__) == expected

    for name in expected:
        assert hasattr(tunisian_text, name)
        