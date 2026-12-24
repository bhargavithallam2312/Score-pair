"""Starter file for Part 1 of the forward deployed engineer intern task.

Fill in score_pair. Keep the two classes and the function signature as they are, because we
run our own tests against them. Add any helpers and libraries you need, and list the
libraries in your README.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from difflib import SequenceMatcher
import re
import unicodedata


@dataclass
class FieldComparison:
    """How to compare one field."""

    attribute: str  # a column name, such as "phone"
    method: str  # "phonetic", "edit_distance", "normalized_phone", "exact" or "date"
    weight: float


@dataclass
class MatchResult:
    confidence: float  # 0.0 to 1.0
    algorithm: str  # which methods produced the score, such as "phonetic+normalized_phone"
    field_scores: dict[str, float]  # one score from 0.0 to 1.0 for each field that was compared


# The plan we use for customer-records.csv. You may try others, but our tests use this one.
PLAN = [
    FieldComparison("name", "phonetic", 0.25),
    FieldComparison("email", "edit_distance", 0.20),
    FieldComparison("phone", "normalized_phone", 0.20),
    FieldComparison("date_of_birth", "date", 0.20),
    FieldComparison("pin_code", "exact", 0.10),
    FieldComparison("city", "exact", 0.05),
]


def score_pair(a: dict[str, object], b: dict[str, object], plan: list[FieldComparison]) -> MatchResult:
    """Return how likely records a and b belong to the same person.

    What we expect:
      - A blank or missing value on either side gives no evidence. Leave that field out of
        field_scores and out of the weighted average.
      - confidence is the weighted average of the field scores that were compared, so it is
        always between 0.0 and 1.0. If nothing could be compared, it is 0.0.
      - "normalized_phone": 1.0 when the numbers are the same after removing +91, a leading 0,
        spaces and hyphens. Otherwise 0.0.
      - "date": 1.0 when both values are the same calendar date, in any of the formats in the
        file. Otherwise 0.0.
      - "exact": 1.0 when the values are equal after trimming spaces and ignoring case.
        Otherwise 0.0.
      - "phonetic" and "edit_distance": a similarity from 0.0 to 1.0 that you choose and
        explain. A name written in a different order, case or with an initial should still
        score well against the full name.
    """
    scores = {}
    methods = []
    weighted = total_weight = 0.0
    for field in plan:
        x, y = a.get(field.attribute), b.get(field.attribute)
        if x is None or y is None or not str(x).strip() or not str(y).strip():
            continue
        if field.method == "phonetic":
            score = _name_similarity(str(x), str(y))
        elif field.method == "edit_distance":
            score = _edit_similarity(str(x).strip().casefold(), str(y).strip().casefold())
        elif field.method == "normalized_phone":
            score = float(_phone(x) == _phone(y))
        elif field.method == "date":
            dx, dy = _date(x), _date(y)
            score = float(dx is not None and dx == dy)
        elif field.method == "exact":
            score = float(str(x).strip().casefold() == str(y).strip().casefold())
        else:
            raise ValueError(f"Unknown comparison method: {field.method}")
        scores[field.attribute] = score
        if field.method not in methods:
            methods.append(field.method)
        weighted += score * field.weight
        total_weight += field.weight
    confidence = weighted / total_weight if total_weight else 0.0
    return MatchResult(max(0.0, min(1.0, confidence)), "+".join(methods), scores)


def _edit_similarity(a, b):
    # Normalized Levenshtein distance: one edit costs 1/max(lengths).
    if not a and not b:
        return 1.0
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j-1] + (ca != cb)))
        previous = current
    return 1.0 - previous[-1] / max(len(a), len(b))


def _phone(value):
    digits = re.sub(r"[\s-]", "", str(value).strip())
    if digits.startswith("0"):
        digits = digits[1:]
    if digits.startswith("+91"):
        digits = digits[3:]
    return digits


def _date(value):
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    # Dataset uses two-digit years in dotted day-month-year form.
    try:
        day, month, year = map(int, text.split("."))
        if len(text.split(".")[-1]) != 2:
            return None
        return datetime(1900 + year if year >= 50 else 2000 + year, month, day).date()
    except (ValueError, TypeError):
        return None


def _name_similarity(a, b):
    def tokens(s):
        s = unicodedata.normalize("NFKD", s.casefold())
        return re.findall(r"[a-z]+", s)
    left, right = tokens(a), tokens(b)
    if not left or not right:
        return 0.0
    if sorted(left) == sorted(right):
        return 1.0
    # Match the most similar token pair first, including initials.
    pairs = []
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            sim = _edit_similarity(x, y)
            if min(len(x), len(y)) == 1:
                sim = 0.85 if x[0] == y[0] else 0.0
            pairs.append((sim, i, j))
    used_l, used_r, matched = set(), set(), 0.0
    for sim, i, j in sorted(pairs, reverse=True):
        if i not in used_l and j not in used_r:
            used_l.add(i); used_r.add(j)
            matched += sim
    return 2 * matched / (len(left) + len(right))

