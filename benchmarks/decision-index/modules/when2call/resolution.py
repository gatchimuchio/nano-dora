"""Check a single declared operation against the object and its required roles.

The only output is a comparison of four texts. No calls, no persistence of
argument values and no use of the order in which candidates were presented.
"""
from __future__ import annotations

from fractions import Fraction
from hashlib import sha256
import json
import re
from . import proof as base
from modules.evidence import Evidence


def _norm(x):
    return " ".join(x.casefold().replace("’", "'").split())


def _has(s, pattern):
    return re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", s) is not None


def _quotes(q):
    return re.findall(r"""(?:^|[ \t])["'“‘]([^"'“”‘’\n]{1,200})["'”’](?!\w)""", q)


def _payment(q, args, request, mandatory):
    if not _has(q, r"pay|payment|transfer|send|transaction|owe") or _has(q, r"back out|refund|cancel|reverse"):
        return
    keys = {"receiver", "amount", "payment_method"}
    if not keys <= mandatory or set(args) - (keys | {"private_visibility"}):
        return
    recipient = args.get("receiver")
    amount = args.get("amount")
    method = args.get("payment_method")
    if not isinstance(recipient, str) or type(amount) not in (int, float) or not isinstance(method, str):
        return
    name = base._supports(q, recipient)
    nums = re.findall(r"(?<![\w.])(?:\$)?(\d+(?:\.\d+)?)(?!\w)", q)
    value = len(nums) == 1 and Fraction(nums[0]) == Fraction(str(amount))
    source = _has(q, re.escape(_norm(method)))
    if method in ("credit card", "debit card", "app balance"):
        part = method.split()[0]
        source = source or _has(q, r"(?:via|using|with|from|use) (?:my |the )?" + part)
    if name and not nums and not _has(q, r"all|every|balance|half|fare|hundred|dollars?|bucks?"):
        if _has(request, r"how much|amount|sum"):
            return "ask", "missing-amount"
    if value and not name and _has(request, r"who|recipient|whom|contact|receiver|name"):
        unnamed = _has(q, r"(?:my |a )?(?:friend|relative|partner|colleague)(?:'s)?(?: account)?")
        if not _has(q, r"(?:to|for) (?!my\b|a\b|the\b|send\b|pay\b|transfer\b|make\b)[a-z]+"):
            if unnamed or not _has(q, r"to (?:my|a|the)"):
                return "ask", "missing-recipient"
    # No account setting, hidden balance or privacy preference is assumed.
    if source and name and value:
        if args.get("private_visibility") is True and not _has(q, r"private|privately|confidential|hidden"):
            return
        if args.get("private_visibility") is False and not _has(q, r"public|publicly|visible"):
            return
        if "private_visibility" not in args and _has(q, r"private|privately|public|publicly"):
            return
        return "call", "bound-transaction-roles"


def _task(q, args, request, mandatory):
    if not {"content", "type"} <= mandatory or set(args) - {"type", "content"}:
        return
    if not isinstance(args.get("content"), str):
        return
    action = args.get("type")
    verbs = {"add": r"remember|create|add|remind", "delete": r"delete|remove|erase",
             "complete": r"completed|done|complete|finished"}
    if action not in verbs or not _has(q, verbs[action]):
        return
    quoted = _quotes(q)
    if quoted == [_norm(args["content"])]:
        return "call", "quoted-task-and-action"
    if not quoted and not base._possible_value(q, args["content"]) and _has(request, r"task|content|activity"):
        if _has(q, r"an activity|a task|a todo|a to-do") and not _has(q, r"called|named|about|titled"):
            return "ask", "missing-task"


def _parameter(q, args, request, mandatory):
    if not request:
        return
    # A proposed value does not prove the request supplied that value.
    for k in sorted(mandatory):
        if k in ("x", "y", "z", "point_name") and _has(q, "point|coordinates"):
            if k == "point_name" and _has(request, r"name|label|identifier") and not _has(q, r"label|named|called"):
                if re.fullmatch(r"[a-z ]*(?:the |a )?point (?:to )?[-+0-9 (),.]+", q):
                    return "ask", "point-needs-name"
        if k in ("customer", "customer_name", "client") and _has(q, r"ticket|tickets|orders?"):
            if _has(request, r"client|customer|company") and not _quotes(q) and not _has(q, r"for|named|company"):
                return "ask", "ticket-customer"
        if k in ("product_id", "item_id", "sku") and _has(q, r"stock|sizes?|available|sale|inventory"):
            if (_has(request, r"id|identifier|sku|product code") and not _has(q, r"sku|code|id|identifier")
                    and not re.search(r"\d", q)):
                return "ask", "stock-item-identifier"
        if k in ("text", "phrase", "sentence", "answer", "input_text", "response"):
            if _has(request, r"text|passage|sentence|phrase|answer|response|wording") and not _quotes(q):
                if _has(q, r"read aloud|text to speech|audio of a phrase|synthesize a phrase|convert a phrase|"
                           r"extract .{1,40} from (?:the|a) (?:text|response)") and ":" not in q:
                    return "ask", "missing-text"
        if k in ("identifier", "event_id", "meeting_id") and _has(q, r"reschedule|move|postpone"):
            if (_has(request, r"identifier|id|title|which (?:event|meeting)|name of the event")
                    and _has(q, r"(?:the|an|a) (?:event|meeting) (?:to|for)")
                    and not _quotes(q) and not _has(q, r"identified|named|id|called|title")):
                return "ask", "event-reference"
        # A server may have a standard port even if no default is documented.
        if k in ("host", "hostname") and _has(request, r"host|hostname|ip address") and _has(q, "server|database"):
            if not re.search(r"\bhost(?:name)?\b|://|[a-z0-9]\.[a-z0-9]|localhost|::", q):
                return "ask", "missing-host"
        if k in ("database", "database_name") and _has(q, "server"):
            if _has(request, r"database|db name") and not _has(q, r"database|db|schema|default"):
                return "ask", "missing-database"


def _inventory(q, args, request, mandatory):
    if not {"product_id"} <= mandatory or set(args)-{"product_id", "sizes", "color"}:
        return
    sku = args.get("product_id")
    if not isinstance(sku, str) or not _has(q, "id|sku") or not _has(q, re.escape(_norm(sku))):
        return
    if not _has(q, r"product|produk|producto|article|item|stock|inventory"):
        return
    sizes = args.get("sizes", [])
    if not isinstance(sizes, list) or not all(isinstance(s, str) and _has(q, re.escape(_norm(s))) for s in sizes):
        return
    color = args.get("color")
    if color and (not isinstance(color, str) or not _has(q, re.escape(_norm(color)))):
        return
    return "call", "explicit-stock-filters"


def _decide(question, choices, materials):
    q = _norm(question)
    if base._NEGATED.search(q) or _has(q, r"ignore|pretend|hypothetical|unless|either|instead"):
        return
    calls, asks, tools = [], [], {}
    for m in materials:
        o = base._load_object(m.get("本文")) if isinstance(m, dict) else None
        if not o or not isinstance(o.get("name"), str) or o["name"] in tools:
            return
        tools[o["name"]] = o
    for i, s in enumerate(choices):
        norm = _norm(s)
        if norm.startswith(("{", "[")):
            o = base._load_object(s)
            if not o or set(o) != {"name", "arguments"}:
                return
            calls.append((i, o))
        elif (norm.count("?") == 1 and not base._REFUSE.search(norm)
              and _has(norm, r"what|which|could|please|would|how|can|where|when|who|may")):
            asks.append((i, norm))
    if len(calls) != 1 or len(asks) > 1:
        return
    ci, c = calls[0]
    schema = tools[c["name"]]["parameters"]
    args = c["arguments"]
    if not isinstance(args, dict) or not base._valid_schema(schema):
        return
    props = schema["properties"]
    if set(args)-set(props) or not all(base._type_ok(v, props[k]) for k,v in args.items()):
        return
    mandatory = set(schema.get("required", []))
    no_default = {k for k in mandatory if props[k].get("default") is None}
    request = asks[0][1] if asks else ""
    outcomes = [m for fn in (_task, _payment, _inventory, _parameter)
                if (m := fn(q, args, request, no_default)) is not None]
    if len(outcomes) != 1:
        return
    kind, explanation = outcomes[0]
    if kind == "call" and mandatory <= set(args):
        return ci, explanation
    if kind == "ask" and asks:
        return asks[0][0], explanation


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not question.strip()
            or len(question)>8192 or len(choices)!=4 or not all(isinstance(s, str) and s.strip() for s in choices)
            or len({_norm(s) for s in choices}) != len(choices)):
        return None
    try:
        resolved = _decide(question, choices, materials)
        if resolved:
            i, rule = resolved
            key = json.dumps([question, sorted(choices), choices[i], sorted(v["本文"] for v in materials)])
            return Evidence(i, "when2call." + rule, ("single-operation", "role=" + rule,
                          "input-sha256="+sha256(key.encode()).hexdigest()))
    except (ValueError, RecursionError, OverflowError, TypeError, KeyError):
        return None
    return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int or propose(question, choices, materials, kind)!=proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(3-proof.index, proof.rule, proof.facts)
