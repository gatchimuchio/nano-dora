"""Closed-field and clause witnesses for qualitative document judgments.

All candidates are examined before any HDS window is constructed. Reject
overlapping numerical bands, multiple identified fields and selection ties.
"""
from fractions import Fraction
from hashlib import sha256
import re
import json

from modules.evidence import Evidence


def _one(hits, rule, *facts):
    return (hits[0], rule, facts) if len(hits) == 1 else None


def _premium(q, lines, labels):
    if not ("premium" in q and "increase" in q
            and re.search(r"\b(relative|percentage|percent|magnitude)\b", q)):
        return
    values = {}
    for line in lines:
        m = re.fullmatch(r"(?:your )?(current|new|previous|revised) (annual|monthly|quarterly) "
                         r"premium\s*:\s*\$([0-9]{1,9}(?:,[0-9]{3}){0,2}(?:\.[0-9]{2})?)", line)
        if m:
            k = "before" if m[1] in {"current", "previous"} else "after"
            if k in values:
                return
            values[k] = m[2], Fraction(m[3].replace(",", ""))
    if len(values) != 2:
        return
    period, a = values["before"]
    new_period, b = values["after"]
    if period != new_period or a <= 0 or a >= b:
        return
    pct = 100 * (b-a) / a
    hits = []
    for i, text in enumerate(labels):
        if "increase" not in text and "doubling" not in text:
            continue
        band = re.search(r"\b(\d{1,4}(?:\.\d+)?)\s*%?\s*(?:-|–|to)\s*(\d{1,4}(?:\.\d+)?)%", text)
        upper = re.search(r"(?:under|less than) (\d{1,4}(?:\.\d+)?)%", text)
        if band and Fraction(band[1]) < pct < Fraction(band[2]):
            hits.append(i)
        if upper and pct < Fraction(upper[1]):
            hits.append(i)
    return _one(hits, "relative_increase", period, f"old={a}", f"new={b}", f"percent={pct}")


def _reference(q, lines, labels):
    if not re.search(r"\b(job|reference|work order)\b", q) or not re.search(r"\b(number|identifier|id)\b", q):
        return
    keys = r"(?:job|work order|reference|service request|ticket) (?:no\.?|number|id|#)"
    entries = [line for line in lines if re.match(keys + r"\s*[:#]", line)]
    if len(entries) != 1:
        return
    m = re.fullmatch(r"(" + keys + r")\s*[:#]\s*([a-z0-9][a-z0-9/-]{2,39})", entries[0])
    if not m or not re.search("[0-9]", m[2]):
        return
    if m[2].isdigit():
        hits = [i for i, v in enumerate(labels) if "numeric-only" in v and "number" in v]
        kind = "numeric"
    elif re.search("[a-z]", m[2]):
        hits = [i for i, v in enumerate(labels) if "alphanumeric" in v and "field" in v
                and re.search(r"\b(?:dedicated|explicit|separate)\b", v)]
        kind = "alphanumeric"
    else:
        return
    return _one(hits, "identifier_class", m[1], kind, f"length={len(m[2])}")


def _course(q, lines, labels):
    if "course" not in q or not re.search(r"\b(interval|frequency|frequently|how often)\b", q):
        return
    checks = [m for s in lines if (m := re.fullmatch(
        r"every (\d{1,3})(?:st|nd|rd|th) course\s*(?:=|:|-)\s*(?:level|plumb|alignment|tolerance) check", s))]
    if len(checks) != 1:
        return
    period = int(checks[0][1])
    words = "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split()
    hits = []
    for i, text in enumerate(labels):
        res = re.fullmatch(r"every ([a-z]+|\d+(?:st|nd|rd|th)) course", text)
        if res and (res[1] in words or res[1][0].isdigit()):
            n = words.index(res[1]) + 1 if res[1] in words else int(res[1][:-2])
            if n == period:
                hits.append(i)
    return _one(hits, "inspection_period", f"courses={period}")


def _step(q, lines, labels):
    if not (re.search(r"\b(starting|begin|first step|start with)\b", q)
            and re.search(r"\b(deriv\w*|principle|method|procedure)\b", q)):
        return
    # A physical premise precedes the numbered algebraic operations.
    cue = (r"(?:starting from|begin with|start with)" if "starting physical principle" in q
           else r"(?:starting from|begin with|start with|first step:|step 1:)")
    starts = [(i, m[1]) for i, s in enumerate(lines, 1) if
              (m := re.fullmatch(cue + r"\s+(.{3,130})", s))]
    if len(starts) != 1:
        return
    line, clause = starts[0]
    hits = [i for i, v in enumerate(labels) if len(v.split()) >= 2 and
            re.fullmatch(r"(?:the )?" + re.escape(v) + r"(?: in [a-z -]+| for [a-z -]+)?[:.]?", clause)]
    return _one(hits, "starting_clause", f"line={line}", "explicit-first-step")


def _stock(q, lines, labels):
    if "tool" not in q or not ("stock" in q or "inventory" in q):
        return
    marks = [v.lstrip("☒☑✓✔ ") for v in lines if v.startswith(("☒", "☑", "✓", "✔"))]
    if len(marks) != 1:
        return
    if re.fullmatch(r"(?:tool )?(?:sharpened|reground) and (?:reinstalled|returned to service)", marks[0]):
        hits = [i for i, v in enumerate(labels) if "returned to service" in v and
                ("sharpen" in v or "regrind" in v)]
        return _one(hits, "maintenance_state", "checked=sharpened", "reinstalled=true")
    if re.fullmatch(r"replaced with new stock", marks[0]):
        hits = [i for i, v in enumerate(labels) if "new tool" in v and "issued" in v and "stock" in v]
        return _one(hits, "maintenance_state", "checked=new-stock")


def _contact(q, lines, labels):
    if not (re.search(r"\b(health coverage|health insurance|benefits)\b", q)
            and re.search(r"\bwho\b", q) and "contact" in q and "enroll" in q):
        return
    if re.search(r"\b(urgent|emergency|escalate|denied|appeal|not)\b", q):
        return
    headers = [i for i, s in enumerate(lines[:-1]) if re.fullmatch(
        r"(?:for |contact for )?(?:employee |health )?benefits (?:questions|inquiries|enrollment):", s)]
    if len(headers) != 1 or not re.fullmatch(
            r"benefits (?:section|office|unit|administration|team)(?: [-–] (?:human resources|hr))?",
            lines[headers[0]+1]):
        return
    hits = [i for i, v in enumerate(labels) if re.fullmatch(
        r"(?:employee )?benefits (?:administration )?(?:office|unit|team|section|department)", v)]
    return _one(hits, "contact_routing", f"line={headers[0]+2}", "subject=benefits", "specialist-assigned")


def propose(question, choices, materials, kind):
    if (kind != "choice" or len(materials) != 1 or not isinstance(materials[0], dict)
            or not isinstance(question, str) or not 2 <= len(choices) <= 512):
        return None
    def norm(v):
        return " ".join(v.casefold().split())
    body = materials[0].get("本文")
    if not isinstance(body, str) or not all(isinstance(v, str) and ":" in v for v in choices):
        return None
    labels = [norm(v.split(":", 1)[0]) for v in choices]
    if not all(labels) or len(labels) != len(set(labels)):
        return None
    q = norm(question)
    if re.search(r"\b(except|not|incorrect|least likely|false|disregard|ignore)\b", q):
        return None
    lines = [norm(s) for s in body.splitlines() if s.strip()]
    matches = [v for f in (_premium, _reference, _course, _step, _stock, _contact)
               if (v := f(q, lines, labels)) is not None]
    if len(matches) != 1:
        return None
    i, rule, facts = matches[0]
    digest = sha256(json.dumps([question, sorted(choices), body, kind], ensure_ascii=False).encode()).hexdigest()
    return Evidence(i, "evalsafe.field." + rule, facts + ("input_sha256=" + digest,))
