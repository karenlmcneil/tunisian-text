from importlib.metadata import version


def test_package_import():
    import tunisian_text

    assert tunisian_text is not None


def test_package_version():
    assert version("tunisian-text") == "0.1.0"