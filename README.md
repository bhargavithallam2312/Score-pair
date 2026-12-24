# Customer record matching – Part 1

Python 3.10+; standard library only (`dataclasses`, `datetime`, `difflib`, `re`, `unicodedata`). No installation required.

## Run tests

`python -m unittest discover -s tests`

## Method

- Blank/missing fields are omitted from both the score dictionary and the weighted denominator. No comparable fields gives confidence 0.
- Exact: trim and case-fold, binary score.
- Phone: remove spaces/hyphens, +91 prefix and one leading zero, then compare exactly.
- Date: parse the four dataset formats (ISO, slash, dotted and abbreviated month). Dotted two-digit years use a 50 pivot (50–99 => 1950–1999, 00–49 => 2000–2049). Invalid dates score zero.
- Email/edit distance: normalized Levenshtein similarity, 1 minus edit distance divided by the longer length.
- Name/phonetic: tokenize and ignore case and punctuation, reward identical tokens irrespective of order, and greedily pair remaining tokens by normalized edit similarity; initials matching a full token score 0.85. Final score is twice the matched-token similarity divided by total token count. This is a token-based approximation, not a linguistic phonetic algorithm.
- Algorithm reports distinct methods in plan order. Weighted confidence uses only compared fields.

## Example

R0212 and R0242: confidence 1.0. Reversed name order and formatting differences do not prevent matching; shared contact and location fields support the match. A high score is evidence, not proof of identity.
