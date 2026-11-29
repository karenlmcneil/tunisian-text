# Tunisian Text

A Python library for the sanitation, normalization, and
tokenization of Tunisian Arabic texts.

Developed as part of the Tunisiya Corpus ecosystem.

## Documentation

- [Normalization specification](docs/normalization_spec.md)
- [Development plan](docs/plan.md)
- [Tokenization specification](docs/tokenization_spec.md)
- [Changelog](CHANGELOG.md)

## Installation

### From a wheel

```bash
python -m pip install tunisian_text-0.2.0-py3-none-any.whl
```

The runtime dependency (`regex`) is installed
automatically.

### From GitHub

Install a specific release:

```bash
python -m pip install \
    "git+https://github.com/karenlmcneil/tunisian-text.git@v0.2.0"
```

### From a local source repository

```bash
python -m pip install /path/to/tunisian-text
```

### For development

```bash
python -m pip install -e ".[dev]"
```

### Run tests

`python -m pytest`

The package targets Python 3.10 and newer.

## Usage

### Technical sanitation

```python
from tunisian_text import sanitize_text

sanitize_text("\u200fأَنــا")
# 'أَنا'
```

Technical sanitation removes formatting artifacts
without applying linguistic normalization.

### Linguistic normalization

```python
from tunisian_text import normalize_text

normalize_text("أَنا ڤلت عام ٢٠٢٦")
# 'انا ڨلت عام 2026'
```

### Tokenization

```python
from tunisian_text import tokenize

tokenize("انا نحب الfilm!")
# ['انا', 'نحب', 'ال', 'film', '!']
```

### Tokenization with character offsets

```python
from tunisian_text import tokenize_with_spans

tokenize_with_spans("سلام!")
```

Returns:

```python
[
    {
        "surface": "سلام",
        "start": 0,
        "end": 4,
        "script": "arabic",
        "kind": "word",
    },
    {
        "surface": "!",
        "start": 4,
        "end": 5,
        "script": "common",
        "kind": "punctuation",
    },
]
```

### Word counting

```python
from tunisian_text import count_words

count_words("عام 2026")
# 1

count_words("عام 2026", include_numbers=True)
# 2
```

### Combined normalization and tokenization

```python
from tunisian_text import normalize_text
from tunisian_text import tokenize

text = "أَنا نحبّ الfilm!"

normalized = normalize_text(text)
tokens = tokenize(normalized)

parser_input = " ".join(tokens)
# 'انا نحب ال film !'
```

Normalization and tokenization are separate operations.
Tokenization never modifies its input, and character
offsets always refer to the exact string passed to
the tokenizer.

### Emoticon recognition

```python
from tunisian_text import tokenize, count_words

text = "باهي:bang:برشة 🇹🇳"

tokenize(text)
# ['باهي', ':bang:', 'برشة', '🇹🇳']

count_words(text)
# 2
```

Forum emoticon codes and traditional text emoticons
are preserved as single tokens and excluded from
lexical word counts.

## Reproducibility

The library implements documented text-processing
policies:

- `linguistic-v1`: sanitation and linguistic normalization.
- `tokenization-v2`: orthographic tokenization.

When generating corpus derivatives or research datasets,
record the package version, processing policy, Python
version, Unicode database version, and regex version.

These can be retrieved programmatically:

```python
import sys
import unicodedata
from importlib.metadata import version

metadata = {
    "package": "tunisian-text",
    "package_version": version("tunisian-text"),
    "normalization_policy": "linguistic-v1",
    "tokenization_policy": "tokenization-v2",
    "python_version": sys.version.split()[0],
    "unicode_version": unicodedata.unidata_version,
    "regex_version": version("regex"),
}
```

Original source texts should always be preserved
independently of normalized and tokenized derivatives.

Character offsets refer to the exact text representation
passed to the tokenizer.