# SPDX-License-Identifier: Apache-2.0
"""AA-Paperclip pilot on individual questions, with explicit document roles.

Scope and reference examples:
https://artificialanalysis.ai/evaluations/aa-paperclip
https://artificialanalysis.ai/methodology/decision-index

Use one document, optionally a guide and a return form. A form can also
precede the receipt, separated by a line of three hyphens. The normalized
schema is local. No access to the private corpus or document-level scoring
is assumed. Unknown layouts, policies or ambiguous facts yield no evidence.
"""

from __future__ import annotations

from datetime import date, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence


def _flat(text):
    return " ".join(text.lower().split())


def _field(text, key):
    values = [line.split(":", 1)[1].strip() for line in text.splitlines()
              if ":" in line and _flat(line.split(":", 1)[0]) == key]
    return values[0] if len(values) == 1 and values[0] else None


def _answer(choices, match, rule, *facts):
    indices = [i for i, choice in enumerate(choices) if match(_flat(choice))]
    if len(indices) == 1:
        return Evidence(indices[0], "paperclip." + rule, tuple(facts))
    return None


def _binary(choices, value, rule, *facts):
    labels = [c.partition(":")[0].strip().lower() for c in choices]
    if sorted(labels) != ["no", "yes"]:
        return None
    return Evidence(labels.index("yes" if value else "no"), "paperclip." + rule,
                    (*facts, f"result={value}"))


# Parse complete, settled payment lines in USD. Do not classify a card
# merely mentioned in delivery instructions, or a promise to debit later.
_USD = r"(?:usd *)?\$((?:[0-9]{1,3}(?:,[0-9]{3}){1,3}|[0-9]{1,12})\.[0-9]{2})"
_METHODS = {
    "card": r"(?:visa|mastercard|amex|apple pay|google pay|(?:credit |debit )?card)",
    "cash": r"cash",
    "bank": r"(?:bank transfer|direct debit|ach|eft)",
    "other": r"(?:paypal|gift card|store credit|cheque|check)",
}
_OPTIONS = {
    "card": r"(?:card|credit card|debit card|(?:a )?credit or debit card(?:, including [^?]+)?)",
    "cash": r"cash",
    "bank": r"(?:a )?bank transfer(?:, direct debit, eft or ach payment)?",
    "other": r"(?:something else|other)(?:: .+)?",
    "absent": r"no payment(?: is shown)?",
}
_PAYMENT_QUESTION = re.compile(
    r"(?:how was it paid|what was the payment method)\?"
    r"(?P<largest> if (?:it shows|there is) more than one payment, "
    r"(?:answer for|select) the one that paid the most\.)?"
    r"(?: a payment still to come, [^.]*is not a payment\.)?"
)


def _cents(value):
    return int(value.replace(",", "").replace(".", ""))


def _ledger(document):
    """Read a single USD settlement. A scheduled charge never counts as paid.

    Reconcile tender with total, any change and the unpaid balance. Require
    affirmative evidence of nonpayment for an explicit "no payment" answer.
    """
    ledger = {}
    paid = []
    unpaid = False
    pending = []
    for raw in document.splitlines():
        line = _flat(raw)
        if not line:
            continue
        if line in ("unpaid", "status: unpaid", "payment status: unpaid", "no payment received"):
            unpaid = True
            continue
        total = re.fullmatch(
            r"((?:grand )?total|subtotal|(?:[a-z]{2} )?sales tax(?: [0-9]{1,2}(?:\.[0-9]+)?%)?"
            r"|shipping|tip|service fee|balance due|amount due|amount paid|change(?: due)?):? " + _USD, line)
        if total:
            key = total[1].removeprefix("grand ")
            if "sales tax" in key:
                key = "sales tax"
            key = {"change due": "change", "amount due": "balance due"}.get(key, key)
            if key in ledger:
                return None
            ledger[key] = _cents(total[2])
            continue
        reduction = re.fullmatch(r"discount:? -?" + _USD, line)
        if reduction:
            if "discount" in ledger:
                return None
            ledger["discount"] = _cents(reduction[1])
            continue
        future = re.fullmatch(
            r"(?:scheduled|future|pending) (?:direct debit|bank transfer|card payment):? " + _USD, line)
        if future:
            pending.append(_cents(future[1]))
            continue
        if re.search(r"\b(?:unpaid|refunded?|chargeback|reversal|void(?:ed)?|cancelled|declined|"
                     r"pending|failed|reversed|eur|gbp|cad|aud|jpy)\b|[€£¥]", line):
            return None
        if re.match(r"(?:grand )?total\b|(?:refund|change|balance|amount due|sales tax|subtotal|"
                    r"discount|tip|shipping|service fee|surcharge|gratuity|coupon)\b", line):
            return None
        for key, methods in _METHODS.items():
            payment = re.fullmatch(r"(?:paid (?:by )?|payment: )?" + methods
                                   + r"(?: \*{2,}[0-9]{4})?:? " + _USD, line)
            if payment:
                paid.append((_cents(payment[1]), key))
                break
        else:
            if re.search(r"\b(?:payment|paid|cash|card|debit|credit|tender|paypal|visa|"
                         r"mastercard|amex|apple pay|google pay|ach|eft|bank transfer)\b", line):
                return None
    total = ledger.get("total")
    if not total or any(n <= 0 for n, _ in paid) or (unpaid and paid):
        return None
    change = ledger.get("change", 0)
    if change:
        cash = [i for i, (_, key) in enumerate(paid) if key == "cash"]
        if len(cash) != 1 or paid[cash[0]][0] <= change:
            return None
        paid[cash[0]] = (paid[cash[0]][0] - change, "cash")
    extras = ("shipping", "tip", "service fee", "discount")
    complete = "subtotal" in ledger and "sales tax" in ledger
    if any(key in ledger for key in extras) and not complete:
        return None
    if complete:
        base = ledger["subtotal"] - ledger.get("discount", 0)
        if base < 0 or base + ledger["sales tax"] + sum(ledger.get(k, 0) for k in extras[:-1]) != total:
            return None
    received = sum(n for n, _ in paid)
    if received != ledger.get("amount paid", received):
        return None
    if not paid and not (unpaid or ledger.get("amount paid") == 0 or ledger.get("balance due") == total):
        return None
    due = ledger.get("balance due", total if unpaid or not paid else 0)
    if received + due != total or sum(pending) > due:
        return None
    return ledger, received, due, paid



def _invoice_items(choices, document, field):
    """Recalculate a complete, explicitly delimited USD invoice table.

    Require all rows to be recognized, a declared subtotal, tax and total,
    and reconcile each extension with integer-cent arithmetic. No implicit
    taxes, percentage discounts, currency conversions or partial tables.
    """
    rows = [_flat(line) for line in document.splitlines() if line.strip()]
    if len(rows) < 6 or rows[0] != "invoice" or rows[1] != "item | quantity | unit price | amount":
        return None
    end = next((i for i in range(2, len(rows)) if rows[i] == "end items"), None)
    if end is None or not 2 < end <= 1002:
        return None
    items = {}
    for row in rows[2:end]:
        parts = [v.strip() for v in row.split("|")]
        if len(parts) != 4:
            return None
        name, count, unit, amount = parts
        if (not re.fullmatch(r"[a-z0-9][a-z0-9 ._-]{0,79}", name)
                or name in items or not re.fullmatch(r"[1-9][0-9]{0,5}", count)):
            return None
        unit_price, extension = re.fullmatch(_USD, unit), re.fullmatch(_USD, amount)
        if not unit_price or not extension:
            return None
        q, u, e = int(count), _cents(unit_price[1]), _cents(extension[1])
        if q * u != e:
            return None
        items[name] = (q, u, e)
    fields = {}
    for row in rows[end + 1:]:
        entry = re.fullmatch(r"(subtotal|sales tax|discount|shipping|total): " + _USD, row)
        if not entry or entry[1] in fields:
            return None
        fields[entry[1]] = _cents(entry[2])
    if not {"subtotal", "sales tax", "total"} <= fields.keys():
        return None
    subtotal = sum(v[2] for v in items.values())
    discount = fields.get("discount", 0)
    if discount > subtotal or subtotal != fields["subtotal"]:
        return None
    total = subtotal - discount + fields["sales tax"] + fields.get("shipping", 0)
    if total != fields["total"] or field not in fields:
        return None
    amounts = []
    for c in choices:
        amount = re.fullmatch(_USD, _flat(c))
        if not amount:
            return None
        amounts.append(_cents(amount[1]))
    target = fields[field]
    if amounts.count(target) != 1:
        return None
    return Evidence(amounts.index(target), "paperclip.invoice_extensions",
                    (f"extensions={tuple(items.values())}", f"subtotal={subtotal}",
                     f"discount={discount}", f"tax={fields['sales tax']}",
                     f"shipping={fields.get('shipping', 0)}", f"total={total}",
                     f"field={field}", f"USD_cents={target}"))

def _payment_amount(choices, document, field):
    parsed = _ledger(document)
    if parsed is None:
        return None
    ledger, received, due, _ = parsed
    target = {"balance due": due, "amount paid": received}.get(field, ledger.get(field))
    if target is None:
        return None
    amounts = []
    for answer in choices:
        price = re.fullmatch(_USD, _flat(answer))
        if not price:
            return None
        amounts.append(_cents(price[1]))
    if amounts.count(target) != 1:
        return None
    return Evidence(amounts.index(target), "paperclip.reconciled_amount",
                    (f"field={field}", f"USD_cents={target}", f"received={received}", f"due={due}"))


def _payments(choices, document, largest):
    parsed = _ledger(document)
    if parsed is None:
        return None
    ledger, received, due, paid = parsed
    if len(paid) > 1 and not largest:
        return None
    maximum = max((n for n, _ in paid), default=0)
    keys = {key for n, key in paid if n == maximum} if paid else {"absent"}
    if len(keys) != 1:
        return None
    key, = keys
    categories = []
    for choice in choices:
        label = _flat(choice).removesuffix(".")
        matches = [name for name, pattern in _OPTIONS.items() if re.fullmatch(pattern, label)]
        if len(matches) != 1 or matches[0] in categories:
            return None  # e.g. a brand-specific option may overlap "Card"
        # A network brand alone establishes neither credit nor debit.
        if key == "card" and label in {"credit card", "debit card"}:
            methods = [re.fullmatch(r"(?:paid (?:by )?|payment: )?" + label
                                    + r"(?: \*{2,}[0-9]{4})?:? " + _USD, _flat(line))
                       for line in document.splitlines()]
            if sum(bool(m) and _cents(m[1]) == maximum for m in methods) != sum(
                    n == maximum and k == "card" for n, k in paid):
                return None
        categories.append(matches[0])
    if key not in categories:
        return None
    return Evidence(categories.index(key), "paperclip.settled_payment" if paid else "paperclip.unpaid",
                    (f"USD_cents={ledger['total']}", f"received={received}", f"due={due}", f"payments={tuple(paid)}",
                     f"largest={maximum}", f"method={key}"))


def _knockout(choices, guide, form, document):
    # Only the two-clause policy family in the public returns example:
    # issuer/seller and line-specific final sale. Do not infer the policy
    # from a store name or from answer options, or guess a missing guide.
    policy = _flat(guide.replace("*", "").replace("’", "'"))
    header = re.match(r"# ([^:#]+): store returns desk\b", policy)
    parts = re.split(r"## step [0-9]+:", policy)
    if not header or len(parts) < 2 or policy.count("## step 1:") != 1:
        return None
    section = parts[1].strip()
    clauses = re.split(r" [0-9]+\. ", section)
    if (not section.startswith("knock-outs ") or len(clauses) != 3
            or "same sku" not in parts[0] or "serial number" not in parts[0]
            or not clauses[1].startswith("not sold by ")
            or "another retailer" not in clauses[1] or "another seller" not in clauses[1]
            or "final sale" not in clauses[2] or "as-is" not in clauses[2]
            or not re.search(r"item's line (?:is )?marked", clauses[2])
            or re.search(r"\b(?:unless|except|override|instead|not a knock-out|"
                         r"do not|disregard|ignore|revoke|neither|both|either alone)\b", section)):
        return None
    merchant = header[1].strip()
    sku = _field(form, "item sku")
    serial = _field(form, "item serial")
    if len(re.findall(r"(?mi)^\s*item serial\s*:", form)) > 1:
        return None
    lines = [_flat(line) for line in document.splitlines() if line.strip()]
    if not sku or not lines or not re.fullmatch(r"[a-z0-9-]+", _flat(sku)):
        return None
    # An unrecognized letterhead might denote a branch, not another seller.
    issuer = lines[0].removeprefix("retailer: ")
    if issuer != merchant and not lines[0].startswith("retailer: "):
        return None
    if not issuer or (issuer != merchant and merchant.split()[0] in issuer.split()):
        return None

    text = re.sub(r"\bsku *\n", "sku ", "\n".join(lines))
    matches = []
    for line in text.splitlines():
        skus = re.findall(r"\bsku[:# ]+([a-z0-9-]+)(?= |$)", line)
        if re.search(r"\bsku\b", line):
            if len(skus) != 1 or len(re.findall(r"\bsku\b", line)) != 1:
                return None
            if skus[0] == _flat(sku):
                matches.append(line)
        elif re.search(r"\b(?:final sale|as-is|sold by)\b", line):
            return None  # cannot attach a detached condition to an item
    if len(matches) > 1:
        if not serial or _flat(serial) == "none":
            return None
        matches = [row for row in matches if re.search(
            r"\b(?:s/n|serial)[:# ]+" + re.escape(_flat(serial)) + r"(?= |$)", row)]
    if len(matches) != 1:
        return None
    row, = matches
    # A unique SKU cannot override an explicit serial-number conflict.
    serials = re.findall(r"\b(?:s/n|serial)[:# ]+([a-z0-9-]+)(?= |$)", row)
    if len(serials) > 1 or (serials and serial and _flat(serial) != serials[0]):
        return None
    if re.search(r"\b(?:no|not|unless|except|if|non|never|unmarked|seller|marketplace|"
                 r"final-sale|as is)\b", row):
        return None
    seller = row.partition(" sold by ")
    if row.count("sold") != int(bool(seller[1])):
        return None
    if seller[1] and (not seller[2] or re.search(r"[^a-z0-9 ]", seller[2])
                      or seller[2].startswith(merchant + " ")):
        return None
    other_seller = bool(seller[1]) and seller[2] != merchant
    final = bool(re.search(r"\b(?:final sale|as-is)\b", seller[0]))
    return _binary(choices, issuer != merchant or other_seller or final, "returns_policy",
                   f"issuer_matches={issuer == merchant}", f"other_seller={other_seller}",
                   f"matching_lines={len(matches)}", f"final_sale={final}")


_FIELDS = {"title", "paper title", "publication year", "journal", "conference",
           "first author", "dataset", "sample size", "highest degree", "employer",
           "current employer", "job title", "graduation year", "location",
           "invoice number", "invoice date", "due date", "currency", "subtotal",
           "total", "sales tax", "item sku", "item serial", "return date", "condition"}


def _return_band(choices, guide, form, document):
    """Interpret an explicit complete band table, not the names of the bands.

    Three individual scores must be supplied on the form. Never reconstruct
    a missing scoring guide from an expected decision or from answer labels.
    """
    check = _knockout(("Yes", "No"), guide, form, document)
    if check is None:
        return None
    sections = re.split(r"(?im)^## step 3: band\s*$", guide)
    if len(sections) != 2:
        return None
    lines = [_flat(row.replace("*", "")) for row in sections[1].splitlines() if row.strip()]
    if len(lines) != 5 or not re.fullmatch(
            r"add the three scores,? for a total from 0 to 9\.", lines[0]):
        return None
    labels = {}
    by_score = {}
    veto = None
    for line in lines[1:]:
        entry = re.fullmatch(r"- ([a-z]), ([a-z ]+): (.+)\.", line)
        if not entry or entry[1] in labels or entry[2] in labels.values():
            return None
        letter, label, clause = entry.groups()
        labels[letter] = label
        lower = re.fullmatch(r"a total of ([0-9]) or less, or any knock-out", clause)
        pair = re.fullmatch(r"no knock-out, and a total of ([0-9]) or ([0-9])", clause)
        if lower and veto is None:
            veto = letter
            points = range(int(lower[1]) + 1)
        elif pair:
            points = tuple(map(int, pair.groups()))
        else:
            return None
        for score in points:
            if score in by_score:
                return None
            by_score[score] = letter
    if set(by_score) != set(range(10)) or veto is None:
        return None
    overrides = re.findall(r"(?i)\b(?:puts|places) the return in band ([a-z])\b", sections[0])
    if any(letter.lower() != veto for letter in overrides):
        return None
    facts = [*check.facts, f"knockout_band={veto}"]
    if check.index == 0:
        result = veto
    else:
        if len(re.findall(r"(?mi)^\s*criterion \d+ score\s*:", form)) != 3:
            return None
        scores = [_field(form, f"criterion {i} score") for i in range(1, 4)]
        if any(value not in ("0", "1", "2", "3") for value in scores):
            return None
        total = sum(map(int, scores))
        if re.search(r"(?im)^total score:", form) and _field(form, "total score") != str(total):
            return None
        result = by_score[total]
        facts.extend((f"scores={tuple(scores)}", f"total={total}"))
    allowed = {result, "band " + result, labels[result], result + ": " + labels[result]}
    return _answer(choices, lambda c: c.removesuffix(".") in allowed, "return_band",
                   *facts, f"result={result}")


def _experience_score(document, choices):
    """A question that supplies its own complete, disjoint rubric as levels."""
    value = _field(document, "years of experience")
    if not value or not re.fullmatch(r"[0-9]{1,3}", value):
        return None
    bands = []
    for i, choice in enumerate(choices):
        level = re.fullmatch(r"([0-9]): ([0-9]{1,3})(?:[-–]([0-9]{1,3})| or more) years?", _flat(choice))
        if not level:
            return None
        low = int(level[2])
        high = int(level[3]) if level[3] is not None else 999
        bands.append((low, high, level[1], i))
    bands.sort()
    if bands[0][0] != 0 or bands[-1][1] != 999 or len({b[2] for b in bands}) != len(bands):
        return None
    start = 0
    for low, high, _, _ in bands:
        if low != start or high < low:
            return None
        start = high + 1
    for low, high, score, i in bands:
        if low <= int(value) <= high:
            return Evidence(i, "paperclip.experience_scale",
                            (f"years={value}", f"bounds={low}..{high}", f"score={score}"))
    return None


def _terms(choices, document, query):
    """Compute a date only under an explicit calendar-day invoice rule.

    A settlement date denotes full payment. Do not treat an authorization,
    an instalment or a scheduled debit as proof that the invoice was paid.
    """
    labels = {"invoice date", "payment terms", "due date", "paid in full on"}
    fields = {}
    for line in document.splitlines():
        if not line.strip():
            continue
        name, colon, value = _flat(line).partition(":")
        if not colon or not value.strip() or name in fields:
            return None
        if name not in labels and name not in {"invoice number", "currency", "total"}:
            return None
        fields[name] = value.strip()
    durations = re.fullmatch(r"(?:due )?([0-9]{1,3}) calendar days? after (?:the )?invoice date",
                             fields.get("payment terms", ""))
    if not durations or "invoice date" not in fields:
        return None
    dates = {}
    try:
        for key in labels - {"payment terms"}:
            if key in fields:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", fields[key]):
                    return None
                dates[key] = date.fromisoformat(fields[key])
        days = int(durations[1])
        due = dates["invoice date"] + timedelta(days=days)
    except (ValueError, OverflowError):
        return None
    if dates.get("due date", due) != due:
        return None
    paid = dates.get("paid in full on")
    if paid and paid < dates["invoice date"]:
        return None
    facts = (f"invoice={dates['invoice date']}", f"calendar_days={days}", f"due={due}")
    if query == "due":
        if not all(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", c.strip()) for c in choices):
            return None
        return _answer(choices, lambda c: c == str(due), "invoice_due", *facts)
    if not paid:
        return None
    delta = (paid - due).days
    if query == "late_days":
        if not all(re.fullmatch(r"(?:0|[1-9][0-9]{0,6})(?: days?)?", _flat(c)) for c in choices):
            return None
        return _answer(choices, lambda c: int(c.split()[0]) == max(0, delta), "days_late",
                       *facts, f"settled={paid}", f"elapsed_after_due={delta}")
    outcome = {"by": delta <= 0, "before": delta < 0, "after": delta > 0, "on": delta == 0}
    return _binary(choices, outcome[query], "settlement_" + query, *facts, f"settled={paid}")


def _read(question, choices, sources, kind):
    document = sources["document"]
    form = sources.get("form", "")
    pieces = re.split(r"(?m)^[ \t]*---[ \t]*\r?$", document)
    if len(pieces) == 2 and not form and _field(pieces[0], "item sku"):
        form, document = pieces
    elif len(pieces) != 1:
        return None
    q = _flat(question)
    if kind == "score":
        if q == "how many points does the applicant earn for years of experience?" and "guide" not in sources:
            return _experience_score(document, choices)
        return None
    payment = _PAYMENT_QUESTION.fullmatch(q)
    if payment:
        return _payments(choices, document, bool(payment["largest"]))
    if ("due" in q or "paid in full" in q) and re.search(r"(?mi)^\s*payment terms\s*:", document):
        if form or "guide" in sources:
            return None  # supplementary settlement conditions are not modelled here
        if re.fullmatch(r"what (?:is|was) the (?:invoice )?due date\?|when (?:is|was) the invoice due\?", q):
            return _terms(choices, document, "due")
        if q == "how many calendar days late was the invoice paid in full?":
            return _terms(choices, document, "late_days")
        paid = re.fullmatch(r"was the invoice paid in full (by|before|after|on) the due date\?", q)
        if paid:
            return _terms(choices, document, paid[1])
    from . import discount_ledger
    if discount_ledger.recognizes(document):
        return discount_ledger.propose(q,choices,document) if not form and "guide" not in sources else None
    amount = re.fullmatch(r"what (?:is|was) the (total|subtotal|sales tax|amount paid|balance due|"
                          r"change|shipping|tip|service fee|discount)\?", q)
    if re.search(r"(?mi)^\s*item \| quantity \| unit price \| amount\s*$", document):
        # A recognized item table must reconcile; never fall through to a
        # copied subtotal or total if its arithmetic is inconsistent.
        if amount and not form and "guide" not in sources:
            return _invoice_items(choices, document, amount[1])
        return None
    if amount and re.search(
            r"(?mi)^\s*(?:balance due|amount paid|paid|card|cash|visa|mastercard|payment|unpaid|"
            r"apple pay|google pay|ach|bank transfer|direct debit|debit card|credit card|amex|eft|"
            r"gift card|store credit|paypal|cheque|check|discount|service fee|shipping|tip)\b", document):
        return _payment_amount(choices, document, amount[1])
    if re.fullmatch(r"(?:which|what) (?:return )?band (?:applies to this return|does this return fall into)\?", q):
        return _return_band(choices, sources.get("guide", ""), form, document)
    if re.fullmatch(r"does (?:either|any) knock-out(?: in step 1 of the guide)? apply to this return\?", q):
        return _knockout(choices, sources.get("guide", ""), form, document)
    field = re.fullmatch(r"what (?:is|was) the ([a-z ]+)\?", q)
    if field and field[1] in _FIELDS:
        key = field[1]
        source = form if form and key in {"item sku", "item serial", "return date", "condition"} else document
        value = _field(source, key)
        if value and _flat(value) not in {"unknown", "n/a", "not listed", "none", "-"}:
            return _answer(choices, lambda c: c == _flat(value), "explicit_field",
                           f"key={key}", "value_sha256=" + sha256(value.encode()).hexdigest())
    years = re.fullmatch(r"does the applicant have (at least|more than) ([0-9]{1,3}) years of experience\?", q)
    if years:
        value = _field(document, "years of experience")
        if value and re.fullmatch(r"[0-9]{1,3}", value):
            n, threshold = int(value), int(years[2])
            meets = n >= threshold if years[1] == "at least" else n > threshold
            return _binary(choices, meets, "experience", f"years={n}", f"{years[1]}={threshold}")
    return None


def propose(question, choices, materials, kind) -> Evidence | None:
    if kind not in ("choice", "yes_no", "score") or not isinstance(question, str):
        return None
    if len(choices) < 2 or any(not isinstance(c, str) or not c.strip() for c in choices):
        return None
    if kind == "yes_no" and sorted(_flat(c.partition(":")[0]) for c in choices) != ["no", "yes"]:
        return None
    sources = {}
    for material in materials:
        if not isinstance(material, dict):
            return None
        key = material.get("識別子")
        text = material.get("本文")
        if key not in ("document", "guide", "form") or key in sources or not isinstance(text, str) or not text.strip():
            return None
        sources[key] = text
    if "document" not in sources:
        return None
    proof = _read(question, choices, sources, kind)
    if proof is None:
        return None
    # Bind the evidence to the exact text without storing original documents
    # or names in traces. Sorting keeps the digest stable under permutation.
    payload = json.dumps([question, sorted(choices), sources, kind], sort_keys=True)
    return Evidence(proof.index, proof.rule, (*proof.facts, "input_sha256=" + sha256(payload.encode()).hexdigest()))


def verify(question, choices, materials, kind, proof) -> bool:
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if proof != propose(question, choices, materials, kind):
        return False
    reverse = propose(question, choices[::-1], materials, kind)
    return reverse == Evidence(len(choices) - proof.index - 1, proof.rule, proof.facts)
