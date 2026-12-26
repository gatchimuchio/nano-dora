# SPDX-License-Identifier: Apache-2.0
"""Role-bound observations for explicit textbook chemical/biological models.

All known quantities, model assumptions, requested output, and dimensions are
read from the question before any choice is inspected. Unknown observations
and duplicate roles are rejected rather than silently ignored.
"""
from dataclasses import dataclass
import math
import re
from .finite_science_units import Value, quantity, unit, match
from .quantity_laws import _DIMLESS

R_GAS = 8.31446261815324
FARADAY = 96485.33212
CONC = (0,-3,0,0,1,0)
TIME = (0,0,1,0,0,0)
RATE = (0,-3,-1,0,1,0)
INV_TIME = (0,0,-1,0,0,0)
MOL_ENERGY = (1,2,-2,0,-1,0)
TEMPERATURE = (0,0,0,1,0,0)
VOLTAGE = (1,2,-3,0,0,-1)
LENGTH = (0,1,0,0,0,0)
PRESSURE = (1,-1,-2,0,0,0)
MOLALITY = (-1,0,0,0,1,0)

@dataclass(frozen=True)
class Role:
    dims: tuple
    si: str
    aliases: tuple

def role(dims, si, *aliases):
    return Role(dims, si, aliases)

NUMBER = role(_DIMLESS, "1", "dimensionless number")
CONCENTRATION = role(CONC, "mol/m^3", "concentration")
TEMPERATURE_ROLE = role(TEMPERATURE, "K", "temperature", "absolute temperature", "T")
ELAPSED = role(TIME, "s", "elapsed time", "time elapsed", "reaction time", "time", "t")

_ASK = re.compile(r"\b(?:what (?:is|are)|calculate|compute|find|determine)\s+", re.I)
_EXCLUDED = re.compile(r"\b(?:not|unless|except|instead|approximately|nonideal|non-ideal|unknown competing|modified model)\b", re.I)


def _norm(text):
    return " ".join(text.strip().split())


def alias_index(roles):
    idx = {}
    for key, r in roles.items():
        for name in r.aliases:
            n = name.casefold()
            if n in idx:
                raise ValueError("Ambiguous role registry: " + n)
            idx[n] = key
    return idx


def read_state(question, headers, roles, targets):
    q = _norm(question)
    if not 1 <= len(q) <= 4000 or _EXCLUDED.search(q):
        return None
    requests = tuple(_ASK.finditer(q))
    if len(requests) != 1:
        return None
    req = requests[0]
    # A sentence with multiple requests or a request before the state is not
    # an observation in this bounded grammar.
    if req.start() == 0:
        return None
    head = q[:req.start()].rstrip(" ,;.:")
    ask = re.sub(r"^(?:the|its)\s+", "", q[req.end():].rstrip("?. "), flags=re.I)
    label, sep, display_name = ask.rpartition(" in ")
    if not sep:
        label, display_name = ask, ""
    target = alias_index(targets).get(label.casefold())
    if target is None:
        return None
    spec = targets[target]
    display = unit(display_name) if display_name else None
    if display_name and (display is None or display.dimensions != spec.dims):
        return None
    family_header = "|".join(re.escape(h) for h in sorted(headers, key=len, reverse=True))
    prefix = re.match(r"^(?:(?:for|in|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:" + family_header +
                      r")(?=\s|[:,])\s*(?:(?:has|with|using|where|are given by|is specified by)\b\s*|[:,]\s*)?", head, re.I)
    if prefix is None:
        return None
    data = head[prefix.end():].strip(" ,;:")
    if not data:
        return None
    idx = alias_index(roles)
    names = "|".join(re.escape(h) for h in sorted(idx, key=len, reverse=True))
    # The next labeled role is a delimiter. Periods within decimal/scientific
    # numbers are never treated as punctuation.
    clauses = re.split(r"\s*(?:;\s*|,\s*(?:and\s+)?|\.\s+|\s+and\s+)(?=(?:the\s+)?(?:"+
                       names+r")\s*(?:=|:|\bis\b|\bof\b|\s))", data, flags=re.I)
    state = {}
    for clause in clauses:
        m = re.fullmatch(r"(?:the\s+)?("+names+r")\s*(?:=\s*|:\s*|\bis\s+|\bof\s+|\s+)(.+)", clause.strip(), re.I)
        if not m:
            return None
        key = idx[m[1].casefold()]
        if key in state:
            return None
        parsed = quantity(m[2], roles[key].dims)
        if parsed is None:
            return None
        state[key] = parsed[0]
    return state, target, spec, display


def checked_value(law, result, target, output_spec, display, state, *extra):
    if not math.isfinite(result):
        return None
    return Value(law, result, output_spec.dims, output_spec.si,
                 ("explicit role-bound state: "+str(tuple(sorted(state.items()))),
                  "requested role="+target, *extra), display)


def close_columns(s, limits, forms):
    """Repeatedly derive a missing scalar from known exact roles.

    Each applicable expression is independently compared against any
    observation/derivation for that role. The declared validity predicate
    is checked at every intermediate state. Inconsistent state abstains.
    """
    v = dict(s)
    for _ in range(len(limits)+1):
        changed = False
        for key, bound in limits.items():
            if key in v and (not math.isfinite(v[key]) or not bound(v[key])):
                return None
        for target, deps, evaluate in forms:
            if not all(k in v for k in deps):
                continue
            x = evaluate(*(v[k] for k in deps))
            if x is None:
                # A singular inverse does not identify that coordinate.
                continue
            if not math.isfinite(x) or not limits[target](x):
                return None
            if target in v:
                if not math.isclose(v[target], x, rel_tol=1e-7, abs_tol=1e-12*max(abs(x),abs(v[target]),1e-9)):
                    return None
            else:
                v[target] = x
                changed = True
        if not changed:
            return v
    return None


def reader(question, choices, observers):
    try:
        observations = [v for observe in observers if (v := observe(question)) is not None]
        return match(observations[0],choices) if len(observations) == 1 else ()
    except (ValueError, ArithmeticError, re.error):
        return ()
