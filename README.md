# Tunisian Text

A Python library for the sanitation, normalization, and
tokenization of Tunisian Arabic texts.

Developed as part of the Tunisiya Corpus ecosystem.

## Documentation

- [Normalization specification](docs/normalization_spec.md)
- [Development plan](docs/plan.md)
- [Tokenization specification](docs/tokenization_spec.md)

## Usage

### Technical sanitation

```python
from tunisian_text.sanitation import sanitize_text

sanitize_text("\u200fأَنــا")
# 'أَنا'
```

Technical sanitation removes formatting artifacts
without applying linguistic normalization.

### Linguistic normalization

```python
from tunisian_text.normalization import normalize_text

normalize_text("أَنا ڤلت عام ٢٠٢٦")
# 'انا ڨلت عام 2026'
```

### Tokenization

```python
from tunisian_text.tokenization import tokenize

tokenize("انا نحب الfilm!")
# ['انا', 'نحب', 'ال', 'film', '!']
```

### Tokenization with character offsets

```python
from tunisian_text.tokenization import tokenize_with_spans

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
from tunisian_text.tokenization import count_words

count_words("عام 2026")
# 1

count_words("عام 2026", include_numbers=True)
# 2
```

### Combined normalization and tokenization

```python
from tunisian_text.normalization import normalize_text
from tunisian_text.tokenization import tokenize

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

## Development

Install the package with development dependencies:

    pip install -e ".[dev]"

Run the test suite:

    pytest