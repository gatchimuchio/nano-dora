# SPDX-License-Identifier: Apache-2.0
"""Exact dimensional checks for explicitly declared symbols and equations."""

import ast
from dataclasses import dataclass
from fractions import Fraction
import re

from .quantity_laws import _unit_value


_ZERO = (Fraction(0),) * 6  # mass, length, time, temperature, amount, current
_DIMENSIONS = {
    "mass": (1, 0, 0, 0, 0, 0), "length": (0, 1, 0, 0, 0, 0),
    "area": (0, 2, 0, 0, 0, 0), "volume": (0, 3, 0, 0, 0, 0), "time": (0, 0, 1, 0, 0, 0),
    "temperature": (0, 0, 0, 1, 0, 0), "amount of substance": (0, 0, 0, 0, 1, 0),
    "current": (0, 0, 0, 0, 0, 1), "frequency": (0, 0, -1, 0, 0, 0),
    "speed": (0, 1, -1, 0, 0, 0), "velocity": (0, 1, -1, 0, 0, 0),
    "acceleration": (0, 1, -2, 0, 0, 0), "force": (1, 1, -2, 0, 0, 0),
    "momentum": (1, 1, -1, 0, 0, 0), "energy": (1, 2, -2, 0, 0, 0),
    "power": (1, 2, -3, 0, 0, 0), "pressure": (1, -1, -2, 0, 0, 0),
    "density": (1, -3, 0, 0, 0, 0), "charge": (0, 0, 1, 0, 0, 1),
    "dimensionless": _ZERO,
}
_BASE = {k: _DIMENSIONS[v] for k, v in (("M","mass"), ("L","length"), ("T","time"),
                                              ("Θ","temperature"), ("Mol","amount of substance"), ("I","current"))}
_EXTRA_UNITS = {"N":"force", "W":"power", "C":"charge"}
_ID = r"(?:[^\W\d]|_)[\w]{0,15}"
_ASK = re.compile(rf"(?:(?:what\s+(?:is|are)\s+|(?:find|calculate|determine)\s+)(?:the\s+)?"
                  rf"(?P<kind>mass\s+dimension|dimensions?|units?)\s+(?:of|for)\s+(?P<target>{_ID})"
                  rf"(?:\s+in\s+natural\s+units)?|"
                  rf"which\s+(?:of\s+the\s+following\s+)?(?:equations?|formulas?|expressions?)\s+(?:is|are)\s+"
                  rf"dimensionally\s+(?:consistent|correct|valid))\Z", re.IGNORECASE)
_DECL = re.compile(rf"(?:let\s+)?(?P<name>{_ID})\s+(?:has\s+(?:(?:the\s+)?dimensions?\s+of|units?\s+of|units?)|"
                   rf"(?:is\s+)?measured\s+in|is(?:\s+an?)?|be(?:\s+an?)?)\s+(?P<dim>.+)\Z", re.IGNORECASE)
_MDECL = re.compile(rf"(?P<name>{_ID})\s+has\s+(?:a\s+)?mass\s+dimension(?:\s+of|\s*=)?\s+(?P<power>[+-]?\d{{1,3}}(?:/[1-9]\d{{0,2}})?)\Z", re.IGNORECASE)


@dataclass(frozen=True)
class _Dimensions:
    known: tuple[Fraction, ...] = _ZERO
    coefficient: Fraction = Fraction(0)

    def scaled(self, factor):
        return _Dimensions(tuple(item * factor for item in self.known), self.coefficient * factor)

    def added(self, other):
        return _Dimensions(tuple(a+b for a,b in zip(self.known, other.known)), self.coefficient + other.coefficient)


def _fractions(raw):
    return tuple(map(Fraction, raw))


def _strip_math(raw):
    out = raw.strip().replace("−", "-").replace("×", "*").replace("·", "*")
    if out.startswith("$") and out.endswith("$"):
        return out[1:-1].strip()
    if out.startswith("\\(") and out.endswith("\\)"):
        return out[2:-2].strip()
    return out


def _number(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        raw = str(node.value)
        if len(raw) <= 38:
            return Fraction(raw)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _number(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return _number(node.left) / _number(node.right)
    raise ValueError("expected a finite rational")


def _tree(expr):
    expr = _strip_math(expr).replace("^", "**")
    if len(expr) > 256:
        raise ValueError("expression too large")
    node = ast.parse(expr, mode="eval").body
    if sum(1 for _ in ast.walk(node)) > 80:
        raise ValueError("expression too complex")
    return node


def _interpret(node, names, unknown, equations):
    if isinstance(node, ast.Name):
        if node.id == unknown:
            return _Dimensions(coefficient=Fraction(1))
        if node.id not in names:
            raise ValueError("undeclared quantity")
        return _Dimensions(names[node.id])
    if isinstance(node, ast.Constant):
        if _number(node) == 0:
            # A zero literal can stand for zero in any unit. Do not use it
            # to make an equation appear dimensionally impossible.
            raise ValueError("zero literal has no intrinsic dimension")
        return _Dimensions()
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _interpret(node.operand, names, unknown, equations)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt" and len(node.args) == 1 and not node.keywords:
        return _interpret(node.args[0], names, unknown, equations).scaled(Fraction(1, 2))
    if isinstance(node, ast.BinOp):
        left = _interpret(node.left, names, unknown, equations)
        if isinstance(node.op, ast.Pow):
            power = _number(node.right)
            if abs(power) > 12 or power.denominator > 8:
                raise ValueError("exponent outside dimension grammar")
            return left.scaled(power)
        right = _interpret(node.right, names, unknown, equations)
        if isinstance(node.op, (ast.Add, ast.Sub)):
            equations.append(left.added(right.scaled(-1)))
            return left
        if isinstance(node.op, ast.Mult):
            return left.added(right)
        if isinstance(node.op, ast.Div):
            return left.added(right.scaled(-1))
    raise ValueError("expression outside dimensional grammar")


def _equation(raw, names, unknown=None):
    pieces = _strip_math(raw).split("=")
    if len(pieces) != 2:
        raise ValueError("not a complete equation")
    equations = []
    lhs, rhs = (_interpret(_tree(p), names, unknown, equations) for p in pieces)
    return [*equations, lhs.added(rhs.scaled(-1))]


def _dimensional_choice(raw, *, bases=False):
    raw = _strip_math(raw)
    if raw.startswith("[") and raw.endswith("]"):
        bases = True
        raw = raw[1:-1].strip()
    if raw.casefold() in _DIMENSIONS:
        return _fractions(_DIMENSIONS[raw.casefold()])
    if raw == "1":
        return _ZERO
    base_symbols = re.findall(r"[A-Za-zΘµμΩ°Å]+", raw)
    prefer_base = bases and bool(base_symbols) and all(x in _BASE for x in base_symbols)
    unit = None if prefer_base else _unit_value(raw)
    if unit is not None:
        return _fractions(unit.dimensions)
    # Canonical base-dimension terms and the named derived SI units not
    # already in the quantity-law table. Products and successive divisors
    # are explicit or whitespace-separated. Parenthesized exponents are
    # accepted to preserve fractional powers.
    raw = re.sub(r"\^\s*\(([+-]?\d+(?:/\d+)?)\)", r"^{\1}", raw)
    pieces = re.split(r"([*/](?![^{}]*\})|\s+)", re.sub(r"\s*([*/])\s*", r"\1", raw))
    if not pieces or len(pieces) > 19 or any(p == "" for p in pieces):
        return None
    total, denominator = list(_ZERO), False
    for i, part in enumerate(pieces):
        if i % 2:
            if part == "/":
                denominator = True
            elif part == "*" and denominator:
                return None
            continue
        if i == 0 and part == "1":
            continue
        m = re.fullmatch(r"([A-Za-zΘµμΩ°Å]+)(?:\^(?:\{([+-]?\d{1,2}(?:/\d{1,2})?)\}|([+-]?\d{1,2})))?", part)
        if m is None:
            return None
        symbol = m[1]
        power = Fraction(m[2] or m[3] or 1) * (-1 if denominator else 1)
        ref = _BASE.get(symbol) if prefer_base else None
        if ref is None and symbol in _EXTRA_UNITS:
            ref = _DIMENSIONS[_EXTRA_UNITS[symbol]]
        if ref is None and (u := _unit_value(symbol)) is not None:
            ref = u.dimensions
        if ref is None or abs(power) > 12:
            return None
        total = [old + power * add for old, add in zip(total, ref)]
    return tuple(total)


def _fmt(dimensions):
    return " ".join(f"{symbol}^{degree}" for symbol, degree in zip(_BASE, dimensions) if degree) or "1"


def _context(text):
    names, signatures, equations = {}, set(), []
    for clause in re.split(r"[;\n]|(?<!\d)\.|\.(?!\d)", text.strip()):
        clause = clause.strip().rstrip(",")
        if not clause:
            continue
        if re.fullmatch(r"(?:(?:assume|use)\s+)?(?:in\s+)?natural\s+units", clause, re.IGNORECASE):
            continue
        found = []
        clause = re.sub(r"^(?:given|where)\s+", "", clause, flags=re.IGNORECASE)
        for segment in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", clause, flags=re.IGNORECASE):
            if (m := _MDECL.fullmatch(segment)) is not None:
                dim = (Fraction(m["power"]), *_ZERO[1:])
                found.append((m["name"], dim, "mass"))
            elif (m := _DECL.fullmatch(segment)) is not None and (dim := _dimensional_choice(
                    m["dim"], bases=bool(re.search(r"\bdimensions?\s+of\s+", segment, re.IGNORECASE)))) is not None:
                found.append((m["name"], dim, "SI"))
            else:
                found = []
                break
        if found:
            for name, dims, signature in found:
                if name in names:
                    raise ValueError("quantity declared twice")
                names[name] = dims
                signatures.add(signature)
        else:
            clause = re.sub(r"^(?:using|use|from|the\s+equation\s+is)\s+", "", clause, flags=re.IGNORECASE)
            if clause.count("=") != 1:
                raise ValueError("uninterpreted context")
            equations.append(clause)
    if not names or len(names) > 12 or len(equations) > 6 or len(signatures) != 1:
        raise ValueError("declarations do not form one dimension system")
    return names, equations, signatures.pop()


def find_dimensional_laws(question, choices) -> tuple[tuple[int, str, str, None, tuple[str, ...]], ...]:
    if len(question) > 4096 or not 2 <= len(choices) <= 26 or any(len(c) > 256 for c in choices):
        return ()
    q = question.replace("−", "-").strip().rstrip(".!? ")
    ask = re.search(r"\b(?:what\s+(?:is|are)|find|calculate|determine|which)\s+", q, re.IGNORECASE)
    if ask is None or (goal := _ASK.fullmatch(q[ask.start():])) is None:
        return ()
    try:
        names, equations, signature = _context(q[:ask.start()])
        bindings = tuple(f"{k}={_fmt(v)}" for k, v in names.items())
        if goal["target"] is None:
            if equations or signature != "SI":
                return ()
            coherent = [i for i, choice in enumerate(choices)
                        if all(not any(s.known) for s in _equation(choice, names))]
            return ((coherent[0], "dimensional_consistency", "compatible_dimensions", None, bindings),) if len(coherent) == 1 else ()
        target = goal["target"]
        mass = goal["kind"].casefold() == "mass dimension"
        if (signature == "mass") != mass or target in names or not equations:
            return ()
        proposals = set()
        for row in (r for eq in equations for r in _equation(eq, names, target)):
            if row.coefficient:
                proposals.add(tuple(-x/row.coefficient for x in row.known))
            elif any(row.known):
                return ()
        if len(proposals) != 1:
            return ()
        result, = proposals
        if mass:
            if any(result[1:]):
                return ()
            answers = tuple(Fraction(_strip_math(c)) for c in choices)
            expected, display = result[0], str(result[0])
        else:
            answers = tuple(_dimensional_choice(c, bases=goal["kind"].casefold().startswith("dimension")) for c in choices)
            if any(c is None for c in answers):
                return ()
            expected, display = result, _fmt(result)
        matches = [i for i, answer in enumerate(answers) if answer == expected]
        if len(matches) == 1:
            return ((matches[0], "explicit_coefficient_dimensions", display, None,
                     (*bindings, *(f"equation={eq}" for eq in equations), f"solved={target}")),)
    except (SyntaxError, ValueError, ArithmeticError, RecursionError):
        pass
    return ()
