"""Evidence about a visit or service record, confined to the supplied document."""
from __future__ import annotations

import re

from .records import _DATE, _day

_NEG = re.compile(r"\b(?:no|not|never|uncertain|without|missing|unclear|insufficient|"
                  r"unless|except|only if|optional|absent|withdrawn|revoked)\b|n['’]t\b")


def _unique(options, predicates, rule, facts):
    hits = [i for i, text in enumerate(options)
            if not _NEG.search(text) and all(re.search(p, text) for p in predicates)]
    if len(hits) == 1:
        return hits[0], "visits." + rule, facts


def _cadence(q, labels, descriptions, body):
    """Infer the observed spacing only. Rounding requires an approximate rubric."""
    if not re.search(r"\b(?:cadence|visit spacing|visit interval)\b", q):
        return
    if not re.search(r"\b(?:follow-up|next|return)\b", q) or _NEG.search(q):
        return
    if re.search(r"\b(?:cancelled|canceled|rescheduled|superseded|missed|first visit|"
                 r"no.show|tentative|postponed|next appointment|return in|every \d+)\b", body):
        return
    if not re.search(r"^(?:appointment )?status:\s*(?:confirmed|completed)\s*$", body, re.M):
        return
    current = re.findall(r"^(?:appointment )?date:[ \t]*(?:([a-z]+), )?(" + _DATE + r")[ \t]*$", body, re.M)
    previous = re.findall(r"\b(?:last|previous) (visit|appointment|trim|cut|service)(?: on|:)? "
                          r"(" + _DATE + r"|\d{1,2}/\d{1,2}/\d{2})(?![\d/])", body)
    if (len(current) != 1 or len(previous) != 1
            or len(re.findall(r"^(?:appointment )?date:", body, re.M)) != 1
            or len(re.findall(r"^(?:appointment )?status:", body, re.M)) != 1
            or re.search(r"\b(?:not|no|never) (?:the )?(?:last|previous)\b", body)):
        return
    (weekday, now), (service, before) = current[0], previous[0]
    if service not in ("visit", "appointment", "service") and not re.search(
            rf"^service(?: code)?:[^\n]*\b{service}\b", body, re.M):
        return
    try:
        today = _day(now)
        if weekday and weekday != "monday tuesday wednesday thursday friday saturday sunday".split()[today.weekday()]:
            return
        if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{2}", before):
            # The visit must be recent and in the same century as the dated entry.
            before = before[:-2] + str(today.year // 100) + before[-2:]
        last = _day(before)
    except ValueError:
        return
    days = (today - last).days
    if not 0 < days <= 366:
        return
    hits = []
    for i, (label, text) in enumerate(zip(labels, descriptions)):
        m = re.fullmatch(r"(\d{1,3}) (days?|weeks?)(?: \(\d+ months?\))?", label)
        if not m or _NEG.search(text):
            continue
        unit = 7 if m[2].startswith("week") else 1
        delta = abs(int(m[1]) * unit - days)
        approximate = re.search(r"\b(?:roughly|around|approximately|about|nearest)\b", text)
        if int(m[1]) and (delta == 0 or (approximate and delta * 2 < unit)):
            hits.append((delta, i, unit))
    if hits:
        delta, i, unit = min(hits)
        if sum(h[0] == delta for h in hits) == 1:
            return i, "visits.spacing", (f"previous={last}", f"current={today}", f"days={days}",
                                         f"unit_days={unit}", f"rounding_days={delta}")


def _recovery(q, options, body):
    """Report the presence of three separate fields, never infer client approval."""
    if not re.search(r"\b(?:billable|cost recovery|billing)\b", q) or _NEG.search(q):
        return
    recovery = re.findall(r"^cost recovery:[ \t]*(.+)$", body, re.M)
    notices = re.findall(r"^(?:customer|client) notification:[ \t]*(.+)$", body, re.M)
    if len(recovery) != 1 or len(notices) != 1:
        return
    clause = re.findall(r"\bclause (\d+(?:\.\d+)*)(?![.\d]\d)", recovery[0])
    status = re.match(r"(non[- ]?billable|billable) to (?:client|customer)\b", recovery[0])
    notice = re.match(r"(completed|sent|pending|scheduled)\b", notices[0])
    if len(clause) != 1 or not status or not notice or _NEG.search(recovery[0] + " " + notices[0]):
        return
    if re.search(r"\b(?:conditional|if|subject to|disputed|provisional|revised|void)\b", recovery[0]):
        return
    if len(re.findall(r"\b(?:non[- ]?)?billable\b", body)) != 1:
        return
    if status[1] == "billable" and re.search(r"\babsorbed\b", recovery[0]):
        return
    return _unique(options, (r"\bclause", r"\b(?:recovery|billing) status\b", r"\bbillable\b",
                             r"\b(?:communication|notification)\b", r"\b(?:explicit|states|identifies)\b"),
                   "recovery_documentation", ("clause=" + clause[0], "status=" + status[1],
                                              "notification=" + notice[1]))


def _sensory(q, options, body):
    """Compare named sensory attributes with their explicit reference profiles."""
    if not ("sensory" in q and "rejection" in q and re.search(r"\b(?:evidence|justification)\b", q)):
        return
    if _NEG.search(q) or re.search(r"\b(?:personal preference|i dislike|i prefer|rejection reversed)\b", body):
        return
    facts = []
    for name, terms in (("aroma|odor|smell", "acidic|sour|rancid|musty|stale|burnt|pungent"),
                        ("taste|flavou?r", "bitter(?:ness)?|metallic|astringent|sour|salty|rancid|burnt")):
        lines = re.findall(rf"^(?:{name}):[ \t]*(.+)$", body, re.M)
        if len(lines) != 1 or not re.match(r"(?:off|rejected|failed|unacceptable)\b", lines[0]):
            return
        observed, sep, reference = lines[0].partition("expected ")
        reference = reference.split(".", 1)[0]
        defect = re.search(rf"\b({terms})\b", observed)
        if not sep or not defect or _NEG.search(observed[:defect.start()]) or _NEG.search(reference):
            return
        if not re.search(r"\b(?:warm|savory|savoury|fresh|mild|balanced|sweet|neutral|clean)\b", reference):
            return
        facts.append(name.split("|")[0] + "_deviation=" + defect[0])
    return _unique(options, (r"\b(?:descriptors?|descriptive)\b", r"aroma", r"flavou?r|taste",
                             r"\b(?:criteria|specifications?)\b", r"\b(?:linked|tied|against)\b"),
                   "sensory_comparison", tuple(facts))


def resolve(q, labels, descriptions, body, kind):
    if (kind != "choice" or len(body) > 100000 or len(q) > 768
            or re.search(r"\b(?:least|opposite|incorrect|except)\b", q)):
        return
    body = body.casefold()
    options = [label + " " + d for label, d in zip(labels, descriptions)]
    return (_cadence(q, labels, descriptions, body) or _recovery(q, options, body)
            or _sensory(q, options, body))
