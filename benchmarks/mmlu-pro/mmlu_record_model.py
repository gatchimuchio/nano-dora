# SPDX-License-Identifier: Apache-2.0
"""Strict named, finite records for small domain models; unknown fields abstain."""
from mmlu_model_support import NUM, ASK, clean, number, result
import re

def parse(question, fields):
    """Return (record, target) from fully consumed named observations and a query."""
    q = clean(question)
    # A deliberate restricted grammar: no ignored clauses, hidden assumptions or extra numbers.
    m = re.fullmatch(rf"(.+?)(?:[.;:]\s*|,\s+(?:and\s+)?)({ASK})([^?]+)", q)
    if not m:
        return None
    data, _, target = m.groups()
    data = re.sub(r"^(?:(?:a|an|the) (?:firm|company|business|economy|hospital|study|project|trial|survey|bank|model|test|patient cohort) (?:has|reports|records|observes|shows)|(?:given|assume|suppose|observations?|data|inputs|financial data|keynesian model|trial data|diagnostic test data|economic data)\s*[:=]?)\s*", "", data)
    aliases = {alias: key for key, (names, _) in fields.items() for alias in (key.replace("_", " "), *names)}
    values = {}
    for part in re.split(r";\s*|,\s*(?!\d)|\s+and\s+", data):
        part = part.strip().removeprefix("and ")
        entry = re.fullmatch(rf"([a-z][a-z0-9 /()'-]*?)\s*(?:=|:|\bis\b|\bare\b|\bwas\b|\bwere\b|\bof\b|\s)\s*(\$\s*)?({NUM})\s*(%|dollars|usd|units|shares|people|person-years|years)?", part)
        if not entry:
            return None
        name, dollar, raw, suffix = entry.groups()
        key = aliases.get(name.strip())
        if key is None or key in values:
            return None
        kind = fields[key][1]
        if ((dollar or suffix in ("dollars","usd")) and kind != "cash" or
            suffix=="%" and kind!="rate" or suffix in ("units","shares","people","person-years","years") and kind not in ("count","number")):
            return None
        values[key] = number(raw)/(100 if suffix=="%" else 1)
    return values, target.strip().removeprefix("the ")

def require(record, *roles):
    if set(record) != set(roles):
        raise ValueError("missing or excess observations")
    return tuple(record[k] for k in roles)

def nonnegative(*values):
    if any(x < 0 for x in values):
        raise ValueError("negative observation")

def positive(*values):
    if any(x <= 0 for x in values):
        raise ValueError("nonpositive observation")

def rates(*values):
    if any(not 0 <= x <= 1 for x in values):
        raise ValueError("rate outside [0,1]")

def output(family, rule, trace, value, choices, kind="number", units=()):
    return result(family+"_"+rule, trace, value, choices, kind, approximate=True, units=units)
