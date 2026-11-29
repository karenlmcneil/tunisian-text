# Tunisiya — Text Normalization Specification

**Specification:** linguistic-v1 (initial approved policy)  
**Modification Date:** 2026-11-29  
**Implementation:**  `tunisian-text` package
**Status:** policy established; implementation and edge-case tests pending

## 1. Purpose and scope

Provide deterministic, minimal, reproducible normalization for Tunisian Arabic corpus texts, regardless of whether they originate in OCR, ASR, digital documents, or online sources. The same canonical normalized representation will be used for human morphological annotation, parser evaluation and corpus ingestion. 

Preserve original materials and reviewed source transcriptions in the local archive and R2. Normalization produces a versioned derivative; it never overwrites the reviewed source. See `corpus_text_lifecycle.md` for the broader architecture.

## 2. Processing stages

```mermaid
flowchart TD
    A[Reviewed source text] --> B[Technical sanitation]
    B --> C[Linguistic normalization]
    C --> D[Normalized text: archived derivative]
    D --> E[Tokenization with spans]
    E --> F[Human annotation]
    E --> G[Deterministic parser]
    E --> H[LLM workflow]
    classDef archive fill:#e2e8f0,stroke:#64748b,color:#0f172a
    classDef processing fill:#ccfbf1,stroke:#0d9488,color:#134e4a
    classDef analysis fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    class A,D archive
    class B,C,E processing
    class F,G,H analysis
```

## 3. Technical sanitation

| Operation | Policy |
|---|---|
| Unicode canonical normalization | NFC; ensure final output is NFC |
| Arabic presentation forms | Targeted compatibility decomposition/composition for appropriate contextual forms and ligatures; no blanket NFKC |
| Bidirectional controls | Remove Unicode bidi control characters, including ALM, LRM, RLM, embeddings, overrides and isolates |
| Byte order marks | Remove U+FEFF |
| Tatweel | Remove U+0640 |
| Line endings | Convert CRLF and CR to LF |
| Nonbreaking spaces | Convert U+00A0 to ordinary space |
| Zero-width characters | Remove zero-width joiners (U+200D) and zero-width non-joiners (U+200C) adjacent to Arabic letters or combining marks. Preserve joiners in other contexts, including emoji sequences. |
| Repeated spaces, line and paragraph boundaries | Preserve |
| HTML escaping | Never apply during linguistic processing |
| Other characters | Preserve unless explicitly covered by a rule |

The public entry point for technical sanitation is `sanitize_text()`.

Apply technical sanitation before linguistic normalization. In particular, canonically compose decomposed alef-hamza sequences before flattening alefs. Preserve Latin accents and other non-Arabic distinctions. Technical sanitation does not flatten alefs or strip vocalization.

## 4. Linguistic normalization

| Feature | Rule | Example |
|---|---|---|
| Alef variants | Map أ إ آ ٱ to ا | إنتي → انتي |
| Gaf variants | Map ڤ (U+06A4) to ڨ (U+06A8); preserve ڨ | ڤال → ڨال |
| Short vowels, tanwin, sukun, shadda | Remove U+064B–U+0652 | ستة → سِتّة |
| Dagger alef | Remove U+0670 | هٰذا → هذا |
| Eastern Arabic digits | Map U+0660–U+0669 to ASCII digits | ٢٠٢٦ → 2026 |
| Alef maqsura and yaa | Preserve distinction | على → على |
| Ta marbuta and haa | Preserve distinction | حكاية → حكاية |
| Independent hamza, waw-hamza, yaa-hamza | Preserve | مسؤول، رئيس → مسؤول، رئيس |
| Punctuation | Preserve characters | ؟ → ؟ |
| Expressive repetition | Preserve | برشااا → برشااا |
| Dialectal spelling variants | Preserve | برشا / برشة remain distinct |
| Latin accents and foreign text | Preserve | période → période |

### Linguistic normalization implementation

The `linguistic-v1` normalization rules are implemented in `tunisian_text.normalization`.

The public entry point is `normalize_text()`, which automatically applies technical sanitation before
linguistic normalization.

The operations are applied in the following order:

1. Technical sanitation
2. Alef normalization
3. Gaf normalization
4. Vocalization removal
5. Eastern Arabic numeral conversion
6. Final NFC normalization

Vocalization removal is restricted to U+064B–U+0652 and U+0670. Extended Arabic combining marks are
preserved unless explicitly addressed by a future normalization rule.

Numeral conversion applies to U+0660–U+0669.

Normalization does not perform tokenization or insert spaces around punctuation or mixed-script words.

## Unicode script identification

Script identification is implemented in `tunisian_text.scripts` using Unicode script properties
provided by the `regex` package.

The supported classifications are:

- Arabic
- Latin
- Common
- Inherited
- Other
- Mixed

Numbers, punctuation, whitespace, and symbols are treated as script-neutral for corpus processing.

Combining marks with the Unicode script property Inherited, such as certain accents and Arabic diacritics, do not introduce a new script classification or trigger a script-based token boundary.

Script identification is distinct from language identification. Arabizi is classified as Latin script,
regardless of its linguistic content.

### Rationale

- Gaf spelling variants are unified because keyboard availability can influence character choice. Qaf must remain distinct. The mapping is deliberately unconditional in this profile, including any potential /v/ uses of ڤ; the source representation remains available.
- Alef maqsura and yaa are not conflated in Tunisian Arabic as they commonly are in Egyptian Arabic.
- Shadda can disambiguate morphology (e.g., Form I versus Form II), but its inconsistent use even in printed sources motivates removal for comparable processing across genres.
- Do not perform spelling correction, transliteration, or morphological segmentation as normalization.

## 5. Tokenization interface

Tokenization is separate from canonical normalization. Punctuation and adjacent Arabic/Latin script runs must be separate tokens. Provide a space-delimited token representation where required by annotators or parsers, rather than modifying canonical text solely to insert spaces.

| Feature | Reule | Example Input | Example Output |
|---|---|---|---|
| Punctuation | Tokenized separately from text | انتي لاباس؟ الحمد لله. | [انتي], [لاباس], [؟], [الحمد], [لله], [.] |
| Mixed-script normalized text | Split | الdiscours متاعو | [ال], [discours], [متاعو]|
| Apostrophes and hyphens in Arabic words | Split | تونس-سوسة  | [تونس], [-], [سوسة] |
| Apostrophes and hyphens in Latin words | Do not split | l'ecole, next-gen | l'ecole, next-gen |
| URLs, hashtags, @mentions | Do not split | ##تونس_بعد_الثورة_خير , @yirou | ##تونس_بعد_الثورة_خير , @yirou |
| Numerals with punctuation | Do not split | 40.000 , 3,14 | 40.000, 3,14 |
| Arabizi (mixed numbers and Latin) | Do not split | 3alech, t7abbou | 3alech, t7abbou |

Token records must preserve surface strings and character offsets into the text representation from which they were produced. Offsets are zero-based, end-exclusive Python Unicode string indices. Maintain explicit alignment when mapping normalized tokens back to source text; normalization can change string length. Punctuation tokens are not automatically counted as words for the 8,000-word gold dataset.

### Word counting implementation

`count_words(text)` counts tokens whose kind is `word`.

`count_words(text, include_numbers=True)` additionally counts tokens whose kind is `number`.

All other token kinds are excluded from both counts.

The tokenizer does not implicitly normalize text. Callers are responsible for selecting the appropriate text representation before tokenization or counting.

Character offsets refer to Python Unicode code point positions in the exact input string.

## 6. Archive and reproducibility

Record document ID, source revision, source checksum, normalized checksum, package version and normalization profile identifier. Record the review scope where OCR/ASR review ignores orthographic distinctions. Preserve exact normalized inputs and token boundaries used for released gold data and research experiments.

