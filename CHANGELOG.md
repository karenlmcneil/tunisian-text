# Changelog

All notable changes to tunisian-text are documented
in this file.

## [0.1.0] - 2026-11-29

Initial release of the shared text-processing library
for the Tunisiya Corpus.

### Added

- Technical Unicode sanitation, including NFC normalization.
- Removal of bidi controls, byte order marks, tatweel,
  and selected invisible formatting characters.
- Targeted normalization of Arabic presentation forms.
- Whitespace and line ending normalization.
- Tunisian Arabic linguistic normalization:
  - Alef flattening.
  - Gaf standardization.
  - Arabic vocalization removal.
  - Eastern Arabic numeral conversion.
- Unicode-aware script identification.
- Tokenization with character offsets and token types.
- Mixed-script word splitting.
- Support for Latin apostrophes, hyphenated words,
  Arabizi, and numerical expressions.
- Recognition of URLs, email addresses, hashtags,
  mentions, and compound emojis.
- Word counting with optional inclusion of numbers.
- Package-level public API.
- Normalization and tokenization specifications.
- Comprehensive unit and integration test suites.

### Dependencies

- Python >= 3.10
- regex

### Processing policies

- Linguistic normalization: linguistic-v1
- Tokenization: tokenization-v1