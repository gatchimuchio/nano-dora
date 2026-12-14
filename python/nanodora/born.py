# SPDX-License-Identifier: Apache-2.0
"""Restore the historical 3×3 projective law as a typed probability."""

import math
import re

from minidora.科学専門能力_構造 import _parse_row_matrix, _状態解析, _eigvec3, _射影確率


_REAL = r"[+\-]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[+\-]?\d+)?"
_OPERATOR = r"\b(?:operator|matrix(?:\s+operator)?(?:\s+for)?)\s+([PQ])\b"
_EXCLUDED = r"\b(?:not|except|unless|instead|degenerate|conditional on|conditioned on)\b"


def _number(text):
    raw = text.strip().replace("−", "-")
    if len(raw) > 64:
        return None
    parsed = re.fullmatch(rf"({_REAL})(?:\s*(?:/\s*({_REAL})|(%)))?", raw, re.I)
    if not parsed:
        return None
    try:
        numerator = float(parsed[1])
        denominator = float(parsed[2]) if parsed[2] is not None else 100.0 if parsed[3] else 1.0
        if not math.isfinite(numerator) or not math.isfinite(denominator) or denominator == 0:
            return None
        result = numerator / denominator
    except (ArithmeticError, ValueError):
        return None
    return result if 0.0 <= result <= 1.0 else None


def _matrix(q, name):
    # Bind all three rows to the same operator. No trip over the next matrix.
    scopes = tuple(re.finditer(_OPERATOR + r"\s*(?:(?:has|with|is|having)\b|:)", q, re.I))
    texts = [q[m.start():scopes[i+1].start() if i+1 < len(scopes) else len(q)]
             for i, m in enumerate(scopes) if m[1].casefold() == name.casefold()]
    if len(texts) != 1:
        return None
    a = _parse_row_matrix(texts[0], name)
    if a is None or len(a) != 3:
        return None
    magnitude = max(abs(x) for row in a for x in row)
    if any(abs(a[i][j] - a[j][i].conjugate()) > 1e-10 * max(1.0, magnitude)
           for i in range(3) for j in range(3)):
        return None
    return a


def find_born(question, choices):
    if not re.search(r"\bmeasurement\b", question, re.I) or re.search(_EXCLUDED, question, re.I):
        return None
    if len(re.findall(r"\bcolumn matrix having elements\b", question, re.I)) != 1:
        return None
    joint = re.search(rf"\bgetting\s*({_REAL})\s*for\s*p\s*and\s*({_REAL})\s*for\s*q\b", question, re.I)
    single = re.search(rf"\b(?:yield(?:ing)?|get(?:ting)?)\s*({_REAL})(?:\s+(?:for|from)\s+p\b|(?=\s*[.?]|\s*$))", question, re.I)
    if joint:
        if not re.search(r"\b(?:then|followed by|successive|successively|sequential|sequentially)\b", question, re.I):
            return None
        if re.search(r"\bQ\s*(?:and\s+)?then\s*P\b|\bQ\s*followed by\s*P\b", question, re.I):
            return None
    elif single is None or re.search(r"\b(?:operator|matrix)\s+Q\b", question, re.I):
        return None
    try:
        state = _状態解析(question)
        p = _matrix(question, "P")
        if state is None or p is None:
            return None
        # A rank-two shifted 3×3 matrix provides a unique eigenvector.
        observed = float((joint or single)[1])
        first = _eigvec3(p, observed) if math.isfinite(observed) else None
        if first is None:
            return None
        result = _射影確率(state, first)
        trail = (f"P.eigenvalue={observed:g}", "Born rule")
        law = "projective_measurement_probability_3x3"
        if joint:
            q = _matrix(question, "Q")
            observed_q = float(joint[2])
            second = _eigvec3(q, observed_q) if q is not None and math.isfinite(observed_q) else None
            if second is None or result is None:
                return None
            cond = _射影確率(first, second)
            if cond is None:
                return None
            result *= cond
            trail = (*trail, f"Q.eigenvalue={observed_q:g}", "P then Q")
            law = "sequential_projective_measurement_3x3"
    except (ArithmeticError, ValueError, TypeError, IndexError):
        return None
    if result is None or not math.isfinite(result) or not -1e-12 <= result <= 1 + 1e-12:
        return None
    result = min(1., max(0., result))
    hits = [i for i, c in enumerate(choices)
            if (value := _number(c)) is not None and math.isclose(value, result, rel_tol=.025, abs_tol=1e-12)]
    return (hits[0], law, result, trail) if len(hits) == 1 else None
