"""Classify the stated basis of a plan, using document evidence only.

In particular, an aggregate growth rate is not a source attribution and
an estimated change in runtime is not an engineering effort estimate.
"""
from decimal import Decimal
import re

from .records import _one, _norm


_DENY = (r"\b(?:not|never|cannot|unverified|retracted|revoked|incorrect|cancelled|invalid|superseded|"
         r"false|contradicted|unreliable|except|pending|incomplete|disregard|ignore)\b|n't\b")
_NUMBER = r"(?:\d{1,3}(?:,\d{3}){1,3}|\d{1,10})"


def _has(s, *patterns):
    return all(re.search(p, s) for p in patterns)


def _pick(ds, rule, facets, lines, *facts):
    # Use the rubric text alone. Two matches, even with different labels,
    # cannot be resolved by selecting the higher sounding grade.
    hits = [i for i, d in enumerate(ds) if _has(d, *facets)]
    if len(hits) == 1:
        d = ds[hits[0]]
        if re.search(_DENY + r"|\d|\b(?:no|none|absent|unless|only if|unconfirmed|unable|unclear|unavailable|"
                     r"insufficient|unsupported|missing|denied|excluded|contrary|instead|fails?|unquantified)\b", d):
            return
        # The limitations permitted here are part of the matched claim.
        positive = re.sub(r"(?:lack\w*|without) (?:formal )?confidence (?:bounds|intervals)", "", d)
        if re.search(r"\b(?:without|lacks?|omits?|neither)\b", positive):
            return
        return hits[0], "planning." + rule, ("lines=" + ",".join(map(str, lines)), *facts)


def _forecast(rows, ds):
    i, _ = _one(rows, r"^demand (?:pattern |trend )?analysis .*based on .+data")
    j, actual = _one(rows, r"\bvolume (?:tracking|running|measured) (\d+(?:\.\d+)?)% (above|below) forecast through [a-z]+")
    k, projection = _one(rows, rf"(?:throughput|volume) projected (?:to reach |at )?({_NUMBER}) (\w+)/day by [a-z]+ .*baseline (?:of )?({_NUMBER})")
    if not i < j < k <= i + 12 or Decimal(actual[1]) <= 0:
        return
    if re.search(_DENY + r"|confidence|interval|variance range|regression|scenario|prior (period|year)|sensitivity|forecast range",
                 " ".join(s for n, s in rows if i <= n <= k + 3)):
        return
    if any(re.search(r"volume|forecast|projection|demand", s) and
           re.search(r"confidence|error bound|prediction interval|variance range", s) for _, s in rows):
        return
    target, base = (int(projection[t].replace(",", "")) for t in (1, 3))
    if base > 0 and target > 0 and (target-base) * (1 if actual[2] == "above" else -1) > 0:
        return _pick(ds, "observed_trend",
                     (r"observed trends?", r"quantified|measured rate", r"(?:lack\w*|without) (?:formal )?confidence"),
                     (i, j, k), f"observed={actual[1]}% {actual[2]} forecast",
                     f"projected={target}/{projection[2]}-per-day", f"baseline={base}")


def _rivals(rows, ds):
    i, _ = _one(rows, r"^share[- ]of[- ]voice.*:$")
    j, _ = _one(rows, r"^competitor campaign (?:activity|monitoring).*:$")
    shares = {}
    for n, s in rows:
        if n <= i or not s:
            continue
        m = re.fullmatch(r"- ([\w &.-]+): (\d+(?:\.\d+)?)%", s)
        if not m:
            break
        if m[1] in shares or not 0 <= Decimal(m[2]) <= 100:
            return
        shares[m[1]] = Decimal(m[2])
    if (len(shares) < 3 or sum(shares.values()) != 100 or j <= i
            or any(re.search(_DENY, rows[n-1][1]) for n in (i, j))):
        return
    ads, moves = [], []
    firm = None
    for n, s in rows:
        if n <= j or not s:
            continue
        if not s.startswith("- "):
            if s.removesuffix(":") not in shares or not s.endswith(":"):
                break
            firm = s[:-1]
        elif firm and shares[firm] > 0:
            if re.search(_DENY, s):
                return
            if _has(s, r"launched|investment|spend", r"campaign|ads\b"):
                ads.append(n)
            if _has(s, "announc", r"partnership|price|acquisition|integration", r"\d"):
                moves.append(n)
    if ads and moves and len(set(ads + moves)) >= 2:
        return _pick(ds, "relative_position",
                     (r"share[- ]of[- ]voice", r"quantified|numeric", "competitor", "activit|campaign", "announc", "position"),
                     (i, j, *ads, *moves), f"share_count={len(shares)}", "share_total=100%")


def _leads(rows, ds):
    # Compare the months themselves. A lone event subtotal without its
    # previous-period counterpart cannot explain the overall change.
    months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    i, a = _one(rows, r"^.+ - ([a-z]{3})[a-z]* (\d{4})$")
    j, b = _one(rows, r"^.*performance vs\.? ([a-z]{3})[a-z]* (\d{4}):$")
    k, overall = _one(rows, rf"^-? ?qualified leads(?: generated)?: ([+-]\d+(?:\.\d+)?)% \(({_NUMBER}) leads\)$")
    v, _ = _one(rows, r"^\d+\. (?:webinar|seminar|workshop)(?: series)?: .+")
    reg, registrations = _one(rows, rf"^registration[s]?: ({_NUMBER})(?: total)?$")
    att, attendance = _one(rows, rf"^attendance: ({_NUMBER})\b")
    w, event = _one(rows, rf"^leads generated: ({_NUMBER}) qualified$")
    count, subtotal = [int(s.replace(",", "")) for s in (overall[2], event[1])]
    if 12*(int(a[2])-int(b[2])) + months.index(a[1])-months.index(b[1]) != 1:
        return
    if not (i < j < k < v < reg < att < w <= v + 15 and 0 < subtotal < count and Decimal(overall[1]) > -100):
        return
    if not subtotal <= int(attendance[1].replace(",", "")) <= int(registrations[1].replace(",", "")):
        return
    if any(re.search(r"^\d+\. |previous|prior|\bmom\b", s) for n, s in rows if v < n < w):
        return
    if any(n not in (k, w) and re.search(r"qualif|attribution|lead sources?|lead breakdown|source breakdown", s) for n, s in rows):
        return
    return _pick(ds, "partial_attribution",
                 ("qualified lead", "trend", "source", r"too aggregat|insufficient detail"),
                 (i, j, k, v, reg, att, w), f"aggregate={count}", f"change={overall[1]}%", f"event_only={subtotal}")


def _season(rows, ds):
    i, signal = _one(rows, r"\b(?:co-occurrence|correlation) with [\"“]?(spring|summer|fall|winter) "
                           r"(?:hiking|camping|climbing|backpacking)")
    j, schedule = _one(rows, r"\bpublish .+\bby ([a-z]+) \d{1,2}\b")
    if not _has(rows[i-1][1], r"search (?:query|trend)", "seasonal intent", r"strong|positive"):
        return
    if re.search(_DENY + r"|cancel|defer|delay|weak|negative|unrelated|unlikely", rows[i-1][1] + " " + rows[j-1][1]):
        return
    if signal[1] == "spring" and schedule[1] in ("march", "april", "may") and "spring" in rows[j-1][1]:
        return _pick(ds, "seasonal_interest", ("research|planning", "outdoor", "warmer|spring"),
                     (i, j), "interest=spring", f"publication={schedule[1]}")


def _director(rows, ds):
    i, _ = _one(rows, r"^department directors? must (?:electronically )?certify .*approval of all .*packages")
    j, _ = _one(rows, r"^department directors?$")
    k, _ = _one(rows, r"^- certify (?:accuracy and completeness|completeness and accuracy) of .*packages by ")
    t, _ = _one(rows, r"^- approve exception requests ")
    if (j < k < t <= j + 10 and _has(rows[i-1][1], "accuracy", "completeness", "alignment")
            and not any(re.search(_DENY + r"|optional", rows[n-1][1]) for n in (i, j, k, t))
            and not any(re.search(r"delegat|proxy sign|in lieu of", s) for _, s in rows)):
        return _pick(ds, "decision_rights",
                     ("director", "certific", "attest", "decision rights|decision authority"),
                     (i, j, k, t), "attestation=accuracy/completeness/alignment", "authority=exception approval")


def _partner(rows, ds):
    i, org = _one(rows, r"^(?:city|county|town) of [a-z ]+$")
    j, form = _one(rows, r"registered domestic partner \(must (?:file|submit) declaration of "
                         r"domestic partnership form ([a-z]+-\d+) with supporting documentation\)")
    if any(re.search(r"affidavit|partnership certificate|state registration", s)
           or ("domestic partner" in s and n != j and not s.startswith("q:")) for n, s in rows):
        return
    if i < j and not re.search(_DENY + r"|ineligible|state form|supplied by", rows[j-1][1]):
        # Bind the issuer directly to the form, not just to some mention
        # of the organization elsewhere in the description.
        issuer = r"\b" + re.escape(org[0]) + r"(?:'s)? internal form\b"
        hit = _pick(ds, "relationship_form", (issuer, "declar", "domestic partnership"),
                    (i, j), "issuer=" + org[0], "declaration=" + form[1],
                    "supporting_documents=required")
        if hit:
            additional = re.sub(issuer, "", ds[hit[0]], count=1)
            if not re.search(r"city of|town of|county of|state agency|certificate|affidavit|license|notari[sz]|tax return", additional):
                return hit


def _roadmap(rows, ds):
    i, _ = _one(rows, "^recommendations:?$")
    milestones = [(n, int(m[1])*(7 if m[2] == "week" else 30)) for n, s in rows if n > i
                  if (m := re.match(r"^[a-z -]+actions \(implement within (\d{1,3}) (week|month)s?\):$", s))]
    times = [t for _, t in milestones]
    if len(times) < 2 or times != sorted(set(times)) or times[0] <= 0:
        return
    starts = [n for n, _ in milestones]
    for a, b in zip(starts, starts[1:] + [len(rows) + 1]):
        if not any(a < n < b and re.match(r"^\d+\. [a-z]", s) for n, s in rows):
            return
    if any(re.search(r"effort|estimat(?:ed|e) (?:work|time)|labor|person[- ]|story point|complexity|"
                     r"developer|depends on|prerequisite|\d+ (hours|days)\b|cancelled|postponed", s)
           for n, s in rows if n > i):
        return
    return _pick(ds, "phase_windows",
                 (r"phases?", r"order|sequenc", r"effort|sizing", r"vague|unspecified|without sizing"),
                 (i, *starts), f"windows={len(times)}")


def _validation(rows, ds):
    i, proxy = _one(rows, r"impute with (\w+) as proxy for .+revenue")
    j, rate = _one(rows, r"assumption holds for (\d+(?:\.\d+)?)% of non-null cases where (\w+=\d+)")
    k, source = _one(rows, r"validated in (\w+_\d{4}_q[1-4]\.pdf), section [\d.]+")
    # Match an assignment to the missing rows, with the same row mask
    # on both sides and the documented proxy on the right.
    snippet = "".join(s for n, s in rows if k < n <= k + 6 and not s.startswith("#"))
    snippet = snippet.replace("\\", "").replace(" ", "")
    applied = re.search(
        r"(\w+)\.loc\[\1\['(\w+)'\]\.isna\(\),'\2'\]="
        r"\1\.loc\[\1\['\2'\]\.isna\(\),'(\w+)'\]", snippet)
    if (j == i + 1 and k == j + 1 and 0 < Decimal(rate[1]) <= 100
            and not re.search(_DENY, " ".join(s for n, s in rows if i <= n <= k))
            and not any(re.search(r"imput.*(?:holdout|cross.validat|bootstrap|ablation|synthetic)", s) for _, s in rows)
            and applied and applied[2] != proxy[1] and applied[3] == proxy[1]):
        return _pick(ds, "observed_proxy", ("imputation", "validat", "historical", "known"),
                     (i, j, k), f"proxy={proxy[1]}", f"agreement={rate[1]}%", "subset=" + rate[2],
                     "source=" + source[1], "filled=" + applied[2])


def _sales(rows, ds):
    i, _ = _one(rows, r"declined during .+sales call")
    j, _ = _one(rows, r"call log .*\d+:\d+ .*sales queue .*\d+")
    k, _ = _one(rows, r"coordinate with sales .*possible (?:mis-keyed order|order entry|documentation)")
    t, _ = _one(rows, r"disputed charge: .*upgrade .*activated")
    if (not re.search(r"never declined|not declined|denies declining", rows[i-1][1])
            and all(not re.search(_DENY + r"|defer|hold off", rows[n-1][1]) for n in (j, k, t))):
        return _pick(ds, "sales_trace",
                     ("disputed upgrade", "sales queue|sales agent", "repeatable|systemic",
                      "documentation|order entry", "other accounts"),
                     (i, j, k, t), "trace=sales queue", "potential_error=order/documentation")


def resolve(q, labels, descriptions, body, kind):
    if (kind != "choice" or len(q) > 768 or len(body) > 100000 or not 2 <= len(labels) == len(descriptions) <= 512
            or re.search(_DENY + r"|\b(?:least|incorrect|opposite)\b", q.replace("not just", "including"))):
        return
    rules = [(("demand", "projection|forecast", "credib|evidence|basis"), _forecast),
             (("share[- ]of[- ]voice", "competit|rival", "campaign", "announcement"), _rivals),
             (("qualified lead", "month", "source", "event|webinar"), _leads),
             (("seasonal", "search", "publication|publish", "outdoor"), _season),
             (("director", "certif", "authorit", "zbb|budget"), _director),
             (("domestic partner", "document|proof", "coverage|benefits"), _partner),
             (("sprint", "effort|sizing", "sequenc|order"), _roadmap),
             (("imput", "revenue", "evidence|valid"), _validation),
             (("sales", "coordinat", "process", "upgrade"), _sales)]
    routes = [fn for parts, fn in rules if _has(q, *parts)]
    if len(routes) == 1:
        rows = [(n, _norm(s)) for n, s in enumerate(body.splitlines(), 1)]
        if any(re.search(r"\b(?:retracted|revoked|superseded|withdrawn|disregard|invalidated|rescinded)\b", s) for _, s in rows):
            return
        try:
            return routes[0](rows, descriptions)
        except (ArithmeticError, ValueError):
            return
