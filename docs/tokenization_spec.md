# Tunisiya — Tokenization Specification

**Profile:** tokenization-v1  
**Status:** Agreed core rules; implementation edge cases to be validated by tests.

## 1. Purpose

Tokenization identifies orthographic word boundaries and other meaningful units without performing morphological segmentation. It is independent of normalization and must not modify its input. The same tokenizer supports corpus ingestion, annotation, search and research evaluation.

## 2. Processing lifecycle

```mermaid
flowchart TD
    A[Reviewed source text] --> B[Technical sanitation]
    B --> C[Linguistic normalization]
    C --> D[Tokenization with offsets]
    A -. Optional direct tokenization .-> D
    D --> E[Human annotation]
    D --> F[Morphological analysis]
    D --> G[Corpus search and statistics]
    classDef source fill:#e2e8f0,stroke:#64748b,color:#172033
    classDef processing fill:#ccfbf1,stroke:#0d9488,color:#134e4a
    classDef research fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef corpus fill:#dcfce7,stroke:#16a34a,color:#14532d
    class A source
    class B,C,D processing
    class E,F research
    class G corpus
```

## 3. Token boundaries

Whitespace separates tokens and is not returned as a token. Preserve the input text and its whitespace. Never split Arabic clitics or perform morphological analysis. Preserve combining marks with their base letters, including when tokenizing unnormalized text.

| Input | Expected tokens |
|---|---|
| انا نمشي | `انا` · `نمشي` |
| سلام! | `سلام` · `!` |
| لاباس؟ | `لاباس` · `؟` |
| اي، صحيح. | `اي` · `،` · `صحيح` · `.` |
| الdiscours | `ال` · `discours` |
| filmها | `film` · `ها` |
| الّdiscours | `الّ` · `discours` |
| وبرشة | `وبرشة` |
| كتابهم | `كتابهم` |
| برشاااا | `برشاااا` |
| 3lech | `3lech` |
| 7abibi | `7abibi` |
| l'école | `l'école` |
| l’école | `l’école` |
| peut-être | `peut-être` |
| don't | `don't` |
| تونس-صفاقس | `تونس` · `-` · `صفاقس` |
| 12.5 | `12.5` |
| 12٫5 | `12٫5` |
| 1,000 | `1,000` |
| 28/11/2026 | `28` · `/` · `11` · `/` · `2026` |
| 50% | `50` · `%` |
| COVID-19 | `COVID-19` |
| عام2026 | `عام` · `2026` |
| !!! | `!` · `!` · `!` |
| ... | `.` · `.` · `.` |
| … | `…` |
| https://example.com | `https://example.com` |
| info@example.com | `info@example.com` |
| #تونس | `#تونس` |
| #تونس_الخضراء | `#تونس_الخضراء` |
| #Tunisia2026 | `#Tunisia2026` |
| @username | `@username` |
| @user_name | `@user_name` |
| #تونس! | `#تونس` · `!` |
| 👩‍💻 | `👩‍💻` |
| 😂😂😂 | `😂` · `😂` · `😂` |
| :bang: | `:bang:` |

## 4. Special tokens

- Preserve hashtags and mentions as single tokens, including their leading marker. Permit letters, digits, combining marks attached to letters, and underscores in identifiers; mixed scripts are permitted. A bare marker is punctuation. This identifier grammar is a proposed implementation convention, not a social platform validation rule.
- Preserve URLs and email addresses as single tokens. Exact matching and treatment of trailing sentence punctuation must be tested; do not claim exhaustive URL validation.
- Preserve Latin-script internal apostrophes and hyphens when joining word components; separate ordinary surrounding punctuation.
- Preserve decimal numbers and valid thousands grouping. Separate dates and percent signs as illustrated above. Ambiguous comma grouping should receive explicit tests.
- Preserve Latin alphanumeric units (including Arabizi). Split adjacent Arabic letters and digits.
- Preserve emoji grapheme clusters, including joined emoji; repeated separate emojis remain separate tokens.
- Split ordinary repeated punctuation individually. Preserve the single Unicode ellipsis character as one token.
- No non-whitespace input should silently disappear, including unsupported characters.

### Forum and traditional text emoticons

Added in tokenization-v2 (tunisian-text v0.2.0).

Recognize colon-delimited forum emoticon codes
(e.g., :bang:, :tunis:, :85:, :sm-laugh:) and
common traditional text emoticons (e.g., :-D,
:), ;), o_O).

Emoticons:

- Are preserved as single tokens.
- Receive kind="emoticon".
- Receive script="common".
- Are excluded from lexical word counts.
- Are preserved in normalized text.
- Retain exact source character offsets.

Colon-delimited emoticon recognition is heuristic.
Boundary rules reduce interference with numerical
expressions such as timestamps.

Orthographically expressed laughter (e.g., ههههه)
remains a lexical word.

Motivation: corpus inspection identified possible
colon-delimited emoticon codes in 1,219 of 13,851
HTML-derived TunisiaSat posts from 2010 and 2021.

## 5. Token records and offsets

`tokenize_with_spans(text)` returns a list of records:

```json
[
  {"surface": "انا", "start": 0, "end": 3, "script": "arabic", "kind": "word"},
  {"surface": "نمشي", "start": 4, "end": 8, "script": "arabic", "kind": "word"},
  {"surface": ".", "start": 8, "end": 9, "script": "common", "kind": "punctuation"}
]
```

Offsets are Python Unicode code-point indices, zero-based, start-inclusive and end-exclusive. They refer to the exact input string, not to another representation of the document. They are neither UTF-8 byte offsets nor JavaScript UTF-16 indices. Mapping between source and normalized texts is outside this milestone.

For every token, `text[token["start"]:token["end"]] == token["surface"]`. Spans are ordered, nonoverlapping and nonempty. All non-whitespace characters must be covered. Repeated tokens have distinct offsets.

## 6. Token classifications

| Kind | Examples |
|---|---|
| word | كتاب, bonjour, 3lech |
| number | 2026, 12.5 |
| punctuation | ؟, !, . |
| emoji | 😂, 👩‍💻 |
| url | https://example.com |
| email | info@example.com |
| hashtag | #تونس |
| mention | @username |
| symbol | $, +, = |
| other | Otherwise unclassified characters |

Script labels use the existing `Script` classifications: arabic, latin, common, inherited, other and mixed. Script is not language. The kind of a token is independent of its script.

## 7. Public API and counting

- `tokenize_with_spans(text)`: detailed records.
- `tokenize(text)`: list of token surfaces, derived from the same tokenizer.
- `count_words(text)`: count tokens of kind `word` only (proposed default).

For the 8,000-word morphological evaluation dataset, the recommended counting policy is to include `word` and `number` tokens because numerals may receive POS annotations, while excluding punctuation, symbols, emoji, URLs, emails, hashtags and mentions from the sampling quota. This research-specific policy needs explicit confirmation before freezing the dataset; excluded tokens can still be retained in context and annotated as appropriate. Report counts by kind and distinguish total tokens from the sampling quota.

A space-delimited processing representation can be generated using `" ".join(tokenize(normalize_text(text)))`. This is a derivative, not a replacement for the normalized document.

## 8. Acceptance criteria

Use TDD with parametrized examples from this specification. Verify exact surfaces, kinds, script labels and offsets, repeated tokens, combining marks, empty and whitespace-only inputs, mixed scripts, emoji sequences, special-token precedence, punctuation and preservation of every non-whitespace character. Test both normalized and unnormalized inputs. Include regression tests for previously discovered legacy tokenizer failures. Use Python 3.10-compatible code and the existing `regex` dependency. No mandatory coverage threshold.

Complete milestone 8 only after the full suite passes; commit the specification, implementation, tests and plan update together.
