# SPDX-License-Identifier: Apache-2.0
"""Nonnegative rates and powers, with the units bound to the stated quantity."""

import math
import re

from .born import _number


_DEC = r"(?:\d+(?:\.\d+)?|\.\d+)"
_TIMESCALE = {"second": 1., "minute": 60., "hour": 3600., "day": 86400.}
_DURATION = rf"({_DEC})\s*(seconds?|minutes?|hours?|days?)\b"


def find_exponential(question, choices):
    if not (re.search(r"\bdecay\b", question, re.I)
            and re.search(r"(?:\bconstant(?:[- ]rate|\s+(?:hazard|decay rate))\b|\bexponential(?:ly)?\b|\bmemoryless\b)", question, re.I)):
        return None
    if re.search(r"\b(?:not|except|unless|competing|instead|surviv(?:al|es?|ing))\b", question, re.I):
        return None
    prior = re.findall(rf"\bprobability\b[^%.?]{{0,150}}?\b({_DEC})\s*%\s*(?:over|within|in|during)\s+{_DURATION}", question, re.I)
    query = re.findall(rf"\b(?:next|following)\s+{_DURATION}", question, re.I)
    if len(prior) != 1 or len(query) != 1 or not re.search(r"\bprobability\b[^.?!]{0,140}\b(?:decay|decays|decaying)\b[^.?!]{0,80}\b(?:next|following)\b", question, re.I):
        return None
    p_text, dt, dt_unit = prior[0]
    duration, unit = query[0]
    p = float(p_text) / 100
    t0 = float(dt) * _TIMESCALE[dt_unit.casefold().rstrip("s")]
    t1 = float(duration) * _TIMESCALE[unit.casefold().rstrip("s")]
    if not (0 < p < 1 and 0 < t0 < math.inf and 0 < t1 < math.inf):
        return None
    result = -math.expm1(math.log1p(-p) * t1 / t0)
    hits = [i for i, c in enumerate(choices)
            if (value := _number(c)) is not None and math.isclose(value, result, rel_tol=.035, abs_tol=1e-12)]
    if len(hits) != 1:
        return None
    return (hits[0], "exponential_decay_probability", result,
            (f"p0={p:g}", f"t0_s={t0:g}", f"t1_s={t1:g}", "constant hazard"))
