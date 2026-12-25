# SPDX-License-Identifier: Apache-2.0
"""Compile complete, declared request frames with typed argument lists.

A request is parsed independently of the offered answer. Only a closed
operation signature and complete explicitly named roles may yield a ledger.
This fallback accepts structured natural-language lists, cardinal quantities,
declared units and a static schema dependency closure. It performs no tools.
"""
from fractions import Fraction
import math
import re

from .schema_contract import observation_kind, valid_value
from .word_quantities import cardinal

# A field name must be followed by an explicit linker; separators inside
# quoted data or JSON containers are not field boundaries.
_LINK = r"(?::\s*|=\s*|\b(?:is|are|equals?|set to)\s+)"
_CUE = r"(?:with|using|having|where|for|at|on)"
_OPAQUE_BLOCK = re.compile(r"\b(?:not|never|don't|cannot|unless|instead|rather than|either|or|maybe|perhaps|hypothetical|pretend|suppose|imagine)\b", re.I)
_UNITS = {
    "second": ("time", Fraction(1)), "minute": ("time", Fraction(60)),
    "hour": ("time", Fraction(3600)), "day": ("time", Fraction(86400)),
    "millisecond": ("time", Fraction(1, 1000)),
    "meter": ("length", Fraction(1)), "kilometer": ("length", Fraction(1000)),
    "centimeter": ("length", Fraction(1, 100)), "millimeter": ("length", Fraction(1, 1000)),
    "inch": ("length", Fraction(127, 5000)), "foot": ("length", Fraction(381, 1250)),
    "gram": ("mass", Fraction(1)), "kilogram": ("mass", Fraction(1000)),
    "milligram": ("mass", Fraction(1, 1000)),
}
_UNIT_ALIASES = {
    "sec": "second", "min": "minute", "hr": "hour", "h": "hour",
    "ms": "millisecond", "metre": "meter", "kilometre": "kilometer",
    "centimetre": "centimeter", "millimetre": "millimeter",
    "m": "meter", "km": "kilometer", "cm": "centimeter", "mm": "millimeter",
    "inches": "inch", "feet": "foot", "kg": "kilogram", "g": "gram", "mg": "milligram",
}
_UNSUPPORTED_ROOT = {"allOf", "anyOf", "oneOf", "if", "then", "else", "not",
                     "dependentSchemas", "patternProperties", "contains",
                     "minProperties", "maxProperties", "propertyNames"}


def _unit(text):
    s = text.casefold()
    if s in _UNITS:
        return s
    if s in _UNIT_ALIASES:
        return _UNIT_ALIASES[s]
    s = s.removesuffix("s")
    if s in _UNITS:
        return s
    return _UNIT_ALIASES.get(s)


def _number_with_unit(raw, spec):
    """Only a declared unit licenses conversion; never infer a unit from its value."""
    desc = str(spec.get("description", ""))
    units = {_unit(m[1]) for m in re.finditer(r"\b(?:in|measured in|expressed in)\s+([A-Za-z]+)\b", desc, re.I)}
    units.discard(None)
    if len(units) != 1:
        return None
    target = next(iter(units))
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?|[a-z -]+?)\s+([A-Za-z]+)", raw, re.I)
    if not m or not (source := _unit(m[2])) or _UNITS[source][0] != _UNITS[target][0]:
        return None
    try:
        n = Fraction(m[1]) if re.fullmatch(r"-?\d+(?:\.\d+)?", m[1]) else cardinal(m[1])
        if n is None:
            return None
        result = n * _UNITS[source][1] / _UNITS[target][1]
        if result.denominator == 1:
            return result.numerator
        if observation_kind(spec) == "integer":
            return None
        f = float(result)
        return f if math.isfinite(f) and Fraction(str(f)) == result else None
    except (ValueError, OverflowError, ZeroDivisionError):
        return None


def _mask(raw):
    """Blank quoted/JSON data while preserving positions, reject unclosed spans."""
    result = list(raw)
    brackets = []
    quote = None
    escaped = False
    for i, char in enumerate(raw):
        if quote is not None:
            result[i] = "_"
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in ("'", '"'):
            # Apostrophes in prose (I'm, user's) are not quote openers.
            if char == "'" and i and raw[i - 1].isalnum() and not brackets:
                if i + 1 < len(raw) and raw[i + 1].isalnum():
                    continue
                # A plural possessive is also prose.
                continue
            quote = char
            result[i] = "_"
            continue
        if char in "[{":
            brackets.append(char)
            result[i] = "_"
        elif char in "]}":
            if not brackets or brackets.pop() != ("[" if char == "]" else "{"):
                return None
            result[i] = "_"
        elif brackets:
            result[i] = "_"
    return None if quote or brackets else "".join(result)


def _split_array(raw, items):
    """Split only explicit enumeration separators outside literals/containers."""
    if (masked := _mask(raw)) is None:
        return ()
    # "red, blue, and green", "red and blue", and multiline lists.
    parts = []
    start = 0
    separators = list(re.finditer(r",\s*(?:and\s+)?|\s+and\s+|\n\s*[-*•]\s+", masked, re.I))
    if not separators or len(separators) > 63:
        return ()
    for sep in separators:
        parts.append(raw[start:sep.start()].strip())
        start = sep.end()
    parts.append(raw[start:].strip())
    parts[0] = re.sub(r"^[-*•]\s+", "", parts[0])
    values = []
    for part in parts:
        if not part or not (v := _typed(part, items, allow_list=False)):
            return ()
        values.append(v[0])
    return (values,)


def _typed(raw, spec, *, allow_list=True):
    from .schema_request_ledger import _value
    from .argument_observation import _date, _clock
    raw = raw.strip()
    kind = observation_kind(spec)
    if not raw or len(raw) > 4096:
        return ()
    # Quoted/container literals are decoded by the established JSON parser.
    if raw.startswith(('"', "'", "[", "{")):
        out = _value(raw, spec)
        if out or kind != "array" or not allow_list:
            return out
        # An enumeration of quoted scalar items is not a JSON container.
        return _split_array(raw, spec["items"]) if isinstance(spec.get("items"), dict) else ()
    if kind == "array" and allow_list and isinstance(spec.get("items"), dict):
        parsed = _split_array(raw, spec["items"])
        return parsed if parsed and valid_value(parsed[0], spec) else ()
    if _OPAQUE_BLOCK.search(raw) or re.search(r"\b(?:and then|then|also|please|ignore|execute|hypothetically)\b",raw,re.I):
        return ()
    if kind in {"integer", "number", "float"}:
        val = cardinal(raw)
        if val is None:
            val = _number_with_unit(raw, spec)
        if val is not None:
            return (val,) if valid_value(val, spec) else ()
    if kind == "string":
        desc = str(spec.get("description", ""))
        if spec.get("format") == "date" or re.search(r"\byyyy-mm-dd\b", desc, re.I):
            val = _date(raw)
            return (val,) if val is not None and valid_value(val, spec) else ()
        if spec.get("format") == "time" or re.search(r"\bhh:mm\b", desc, re.I):
            val = _clock(raw)
            return (val,) if val is not None and valid_value(val, spec) else ()
    return _value(raw, spec)


def _explicit_tool(prefix, name):
    m = re.fullmatch(r"(?:(?:please )?(?:call|invoke|use|run) (?:the )?(?:tool |function )?)(.+)", prefix, re.I)
    return bool(m and m[1] == name)


def signature(prefix, name, description):
    from .schema_role_compiler import signature as old_signature
    prefix = prefix.strip().rstrip(":.!?").strip()
    if _OPAQUE_BLOCK.search(prefix):
        return False
    # Explicit tool naming is an operation reference, not a topic guess.
    if _explicit_tool(prefix, name):
        return True
    # Existing signature comparison checks operation and all object words.
    # Normalized inflections license common declaration heads only when the
    # declaration actually starts with the action; do not rewrite values.
    if old_signature(prefix, name, description):
        return True
    forms = {
        "returns": "retrieve", "return": "retrieve", "retrieves": "retrieve",
        "fetches": "fetch", "gets": "get", "lists": "list", "shows": "show",
        "creates": "create", "adds": "add", "registers": "register",
        "updates": "update", "changes": "change", "modifies": "modify",
        "deletes": "delete", "removes": "remove", "sends": "send",
        "calculates": "calculate", "computes": "compute", "books": "book",
    }
    desc = re.sub(r"^(?:this (?:tool|function)\s+)?([A-Za-z]+)\b",
                  lambda m: forms.get(m[1].casefold(), m[0]), description.strip(),
                  count=1, flags=re.I)
    return desc != description and old_signature(prefix, name, desc)


def _required(schema, values):
    """Static required roles plus transitive dependencies of observed fields.

    Dependencies whose trigger is currently absent cannot create an obligation
    until a request actually supplies that field; optional defaults never
    establish a missing-value observation.
    """
    props = schema.get("properties", {})
    required = set(schema.get("required", []))
    dep = schema.get("dependentRequired", {})
    if not isinstance(dep, dict) or not required <= props.keys():
        return None
    if any(k not in props or not isinstance(v, list) or
           not all(isinstance(x, str) and x in props for x in v) for k, v in dep.items()):
        return None
    # A required trigger necessarily must be supplied in any accepted
    # complete request; close dependencies until the obligation set is stable.
    closure = required | set(values)
    for _ in range(len(props) + 1):
        added = {x for k in closure for x in dep.get(k, ())} - closure
        if not added:
            missing = tuple(sorted(closure - set(values)))
            return missing if not any("default" in props[k] for k in missing) else None
        closure.update(added)
    return None


def compile_request(question, tool):
    """Build one candidate-neutral ledger or abstain on any unconsumed syntax."""
    from .schema_request_ledger import Ledger, _plain, _pattern, _UNKNOWN
    from .schema_role_compiler import labels_for
    if not isinstance(question, str) or not 0 < len(question) <= 4000:
        return None
    schema = tool.schema
    props = schema.get("properties")
    if not isinstance(props, dict) or len(props) > 64 or set(schema) & _UNSUPPORTED_ROOT:
        return None
    # A syntactically malformed schema never authorizes a request. Validate
    # the declaration separately from values; missing required fields are OK.
    from .schema_contract import _schema_ok, _Invalid
    try:
        if not _schema_ok(schema, 0, [1024]):
            return None
    except (_Invalid, TypeError, ValueError, RecursionError):
        return None
    text = question.strip().rstrip("?.!").strip()
    labels = labels_for(props)
    if len(labels) > 192 or (masked := _mask(text)) is None:
        return None
    if _OPAQUE_BLOCK.search(masked):
        return None
    if (not schema.get("required") and not schema.get("dependentRequired") and
            _explicit_tool(text, tool.name)):
        # A user must explicitly name the tool for a zero-role observation.
        # A generic read request may be answerable without calling any tool;
        # preserve the established no-silent-tool-use boundary.
        if valid_value({}, schema):
            return Ledger(tool, {}, (), labels, text)
    if not labels:
        return None
    # Match explicit field boundaries only, including a newline/bullet role
    # block. A comma within a list is not a boundary without a named role
    # and explicit assignment linker. Full prefix and values are retained.
    separators = (r"(?:\s*[,;:\n]\s*(?:[-*•]\s+)?(?:and\s+)?(?:"+_CUE+r"\s+)?"
                  r"|\s+and\s+(?:"+_CUE+r"\s+)?|\s+"+_CUE+r"\s+)")
    marker = re.compile(separators+r"(?:(?:the|your|my|our)\s+)?"
                        r"(?P<label>"+_pattern(labels)+r")(?![\w-])\s*"+_LINK, re.I)
    marks = list(marker.finditer(masked))
    if not marks or len(marks) > 64:
        return None
    prefix = text[:marks[0].start()].strip()
    # A generic role-block heading is framing, not an operand.
    prefix = re.sub(r"\s*[:;,]?\s*(?:with (?:the )?following|with (?:these|the following) (?:parameters|arguments)|parameters|arguments)\s*[:;,]?$",
                    "", prefix, flags=re.I).strip()
    if not signature(prefix, tool.name, tool.description):
        return None
    values, unknown = {}, set()
    for i, mark in enumerate(marks):
        key = labels.get(_plain(mark["label"]))
        if key is None or key in values or key in unknown:
            return None
        raw = text[mark.end():marks[i+1].start() if i+1 < len(marks) else len(text)].strip()
        if _UNKNOWN.fullmatch(raw):
            unknown.add(key)
            continue
        observed = _typed(raw, props[key])
        if len(observed) != 1 or not valid_value(observed[0], props[key]):
            return None
        values[key] = observed[0]
    missing = _required(schema, values)
    if missing is None or unknown-set(missing):
        return None
    if not missing and not valid_value(values, schema):
        return None
    return Ledger(tool, values, missing, labels, prefix)


def assess(question, choices, tools):
    """Select a typed full-frame witness; conflicting tools stay unresolved.

    Called only after the pre-existing evidence producers return no claim.
    The complete request ledger is compiled before any candidate comparison.
    """
    from .schema_request_ledger import _json, _same, _clarifies, _parse
    from .schema_role_compiler import role_question, compile_request as old_compile
    if not isinstance(tools, dict) or not tools or len(choices) < 2 or len(set(choices)) != len(choices):
        return None
    # An existing parser may have found a complete request but rejected all
    # answers or multiple tool signatures. That is not an absent capability.
    # Never reinterpret such a known request with the new fallback grammar.
    if any(_parse(question, tool) is not None or old_compile(question, tool) is not None
           for tool in tools.values()):
        return None
    ledgers = [row for tool in tools.values() if (row := compile_request(question, tool)) is not None]
    if len(ledgers) != 1:
        return None
    ledger = ledgers[0]
    if any(tool.name != ledger.tool.name and signature(ledger.prefix, tool.name, tool.description)
           for tool in tools.values()):
        return None
    props = ledger.tool.schema["properties"]
    selected = []
    for index, text in enumerate(choices):
        if ledger.missing:
            if _clarifies(text, ledger) or role_question(text, ledger):
                selected.append((index, ("structured-frame-missing="+",".join(ledger.missing),)))
            continue
        call = _json(text)
        if not isinstance(call, dict) or set(call) != {"name", "arguments"} or call["name"] != ledger.tool.name:
            continue
        args = call["arguments"]
        if not isinstance(args, dict) or not valid_value(args, ledger.tool.schema):
            continue
        if any(k not in args or not _same(v,args[k]) for k,v in ledger.values.items()):
            continue
        if any(k not in ledger.values and (k not in props or "default" not in props[k] or
               not _same(v,props[k]["default"])) for k,v in args.items()):
            continue
        selected.append((index, ("structured-frame-call",)))
    if len(selected) != 1:
        return None
    index, trace = selected[0]
    return index, (ledger.tool.source, "declared="+ledger.tool.name, *trace,
                   "structured-frame-bound="+",".join(sorted(ledger.values)))
