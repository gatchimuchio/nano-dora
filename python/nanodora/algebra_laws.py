# SPDX-License-Identifier: Apache-2.0
"""Proofs for explicitly requested, bounded single-variable and linear systems.

The text grammar only binds declared targets and explicit equations. Polynomial
elimination and answer matching use exact real algebra, not evaluation of code or
numeric proximity. Unsupported questions and nonunique candidates abstain.
"""

from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt
import re
import unicodedata


_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
_GLYPHS = str.maketrans({"−": "-", "×": "*", "÷": "/", "⁄": "/", "·": "*", "∗": "*", "⋅": "*"})
_NAME = r"[A-Za-z]"
_DECL = rf"(?:\(\s*{_NAME}\s*,\s*{_NAME}\s*\)|{_NAME}\s*(?:and|,)\s*{_NAME}|{_NAME})"
_ASK = r"(?:solve(?:\s+the\s+system)?\s+for|find(?:\s+the\s+values?\s+of)?|determine(?:\s+the\s+values?\s+of)?|what\s+(?:is|are))"
_FORWARD = re.compile(rf"{_ASK}\s+(?P<domain>real\s+)?(?P<target>{_DECL})(?:(?:\s+|\s*,\s*)(?:given|where|such\s+that)\s+|\s*:\s*)(?P<eq>.+)", re.I)
_BACKWARD = re.compile(rf"given\s+(?P<eq>.+?)[,;.]\s*(?:then\s+)?{_ASK}\s+(?P<domain>real\s+)?(?P<target>{_DECL})", re.I)
_ROOTS = re.compile(r"(?:find|determine|what\s+are)\s+(?:all\s+)?(?:the\s+)?(?P<domain>real\s+)?(?:roots|solutions)\s+(?:of|to|for)\s+(?P<eq>.+)", re.I)
_ORDERED_PAIR = re.compile(rf"(?:find|determine)\s+the\s+ordered\s+pair\s*(?P<target>\(\s*{_NAME}\s*,\s*{_NAME}\s*\))\s*(?:given|where|such\s+that|:)\s*(?P<eq>.+)", re.I)
_TOKEN = re.compile(r"\s*(?:(?P<num>(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,3})?)|(?P<sqrt>sqrt)|(?P<name>[A-Za-z])|(?P<op>\*\*|[+*/^(){}-]))", re.ASCII)
_MAX_BITS = 192


def _normal(text):
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+", lambda m: "^(" + m[0].translate(_SUP) + ")", text)
    text = unicodedata.normalize("NFKC", text).translate(_GLYPHS)
    text = re.sub(r"\\(?:left|right|\,|\!|;)", "", text)
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = re.sub(r"\\(?:times|cdot)\b", "*", text)
    text = re.sub(r"\\pm\b", "±", text)
    text = re.sub(r"\\in\b", "∈", text)
    text = re.sub(r"√\s*(\d+(?:\.\d+)?)(?![.\d])", r"sqrt(\1)", text)
    text = text.replace("√", "sqrt").replace(r"\sqrt", "sqrt")
    text = text.replace(r"\{", "{").replace(r"\}", "}")
    for _ in range(5):
        updated = re.sub(r"sqrt\s*\{([^{}]+)\}", r"sqrt(\1)", text)
        updated = re.sub(r"\\(?:dfrac|tfrac|frac)\s*\{([^{}]+)\}\s*\{([^{}]+)\}", r"((\1)/(\2))", updated)
        if updated == text:
            break
        text = updated
    return text.strip()


def _frac(value):
    value = F(value)
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > _MAX_BITS:
        raise ValueError("coefficients out of scope")
    return value


def _sq(value):
    if value < 0:
        return None
    n, d = isqrt(value.numerator), isqrt(value.denominator)
    return F(n, d) if n * n == value.numerator and d * d == value.denominator else None


class _Parse:
    def __init__(self, text):
        self.tokens = []
        self.i = 0
        text = text.strip().replace("{", "(").replace("}", ")")
        if not 0 < len(text) <= 220:
            raise ValueError("empty or long expression")
        offset = 0
        while offset < len(text):
            token = _TOKEN.match(text, offset)
            if token is None or len(self.tokens) >= 80:
                raise ValueError("unsupported token sequence")
            self.tokens.append((token.lastgroup, token[token.lastgroup]))
            offset = token.end()

    def _current(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, "")

    def _consume(self):
        token = self._current()
        self.i += 1
        return token

    def _take(self, token):
        if self._current()[1] != token:
            return False
        self._consume()
        return True

    def run(self):
        node = self._sum()
        if self._current()[0] is not None:
            raise ValueError("trailing tokens")
        return node

    def _sum(self):
        node = self._product()
        while self._current()[1] in ("+", "-"):
            node = (self._consume()[1], node, self._product())
        return node

    def _product(self):
        node = self._negate()
        implicit_after_slash = True
        while True:
            kind, token = self._current()
            if token in ("*", "/"):
                node = (self._consume()[1], node, self._negate())
                implicit_after_slash = token != "/"
            elif token == "(" or kind in ("name", "sqrt"):
                if not implicit_after_slash:
                    raise ValueError("ambiguous implicit multiplication after division")
                node = ("*", node, self._negate())
            else:
                return node

    def _negate(self):
        if self._take("+"):
            return self._negate()
        if self._take("-"):
            return ("neg", self._negate())
        return self._power()

    def _power(self):
        base = self._atom()
        if self._current()[1] not in ("^", "**"):
            return base
        self._consume()
        parens = self._take("(")
        sign = -1 if self._take("-") else 1
        if sign == 1:
            self._take("+")
        kind, raw = self._consume()
        if kind != "num" or not re.fullmatch(r"[0-6]", raw) or (parens and not self._take(")")):
            raise ValueError("only small integer powers")
        return ("pow", base, sign * int(raw))

    def _atom(self):
        kind, raw = self._consume()
        if kind == "num" and len(raw) <= 32:
            return ("num", _frac(raw))
        if kind == "name":
            return ("name", raw)
        if raw == "(":
            node = self._sum()
            if not self._take(")"):
                raise ValueError("missing closing delimiter")
            return node
        if kind == "sqrt":
            if not self._take("("):
                raise ValueError("square root requires delimiters")
            node = self._sum()
            if not self._take(")"):
                raise ValueError("missing closing delimiter")
            return ("sqrt", node)
        raise ValueError("expected constant, named variable, or closed expression")


_CONST = (0, 0)
_X = (1, 0)
_Y = (0, 1)
_XX = (2, 0)


def _poly_add(a, b, scale=1):
    values = dict(a)
    for term, value in b.items():
        values[term] = _frac(values.get(term, 0) + scale * value)
    return {term: value for term, value in values.items() if value}


def _poly_mul(a, b):
    values = {}
    for p, x in a.items():
        for q, y in b.items():
            term = (p[0] + q[0], p[1] + q[1])
            if sum(term) > 2:
                raise ValueError("polynomial above degree two")
            values[term] = _frac(values.get(term, 0) + x * y)
    return {term: value for term, value in values.items() if value}


def _poly(node, targets):
    op, a, *rest = node
    if op == "num":
        return {_CONST: a} if a else {}
    if op == "name":
        return {(_X, _Y)[targets.index(a)]: F(1)}
    first = _poly(a, targets)
    if op == "neg":
        return _poly_add({}, first, -1)
    if op == "sqrt":
        if set(first) - {_CONST} or (root := _sq(first.get(_CONST, F(0)))) is None:
            raise ValueError("equation requires rational coefficients")
        return {_CONST: root} if root else {}
    if op == "pow":
        exponent = rest[0]
        if set(first) <= {_CONST}:
            base = first.get(_CONST, F(0))
            if not base and not exponent:
                raise ValueError("undefined zero to zero")
            value = _frac(base ** exponent)
            return {_CONST: value} if value else {}
        if exponent <= 0:
            raise ValueError("cannot drop domain restrictions")
        value = {_CONST: F(1)}
        for _ in range(exponent):
            value = _poly_mul(value, first)
        return value
    second = _poly(rest[0], targets)
    if op in ("+", "-"):
        return _poly_add(first, second, 1 if op == "+" else -1)
    if op == "*":
        return _poly_mul(first, second)
    if op == "/" and set(second) == {_CONST}:
        return {term: _frac(value / second[_CONST]) for term, value in first.items()}
    raise ValueError("nonconstant or zero denominator")


@dataclass(frozen=True)
class _Real:
    a: F
    b: F = F(0)
    d: F = F(0)


def _real(a, b=0, d=0):
    a, b, d = _frac(a), _frac(b), _frac(d)
    if d < 0:
        raise ValueError("nonreal")
    if not b or not d:
        return _Real(a)
    root = _sq(d)
    return _Real(_frac(a + b * root)) if root is not None else _Real(a, b, d)


def _pair(a, b):
    if not a.b or not b.b or a.d == b.d:
        return a, b, a.d if a.b else b.d
    scale = _sq(_frac(b.d / a.d))
    if scale is None:
        raise ValueError("multiple independent square roots")
    return a, _Real(b.a, _frac(b.b * scale), a.d), a.d


def _real_add(a, b, sign=1):
    a, b, d = _pair(a, b)
    return _real(a.a + sign * b.a, a.b + sign * b.b, d)


def _real_mul(a, b):
    if not a.a and a.b and not b.a and b.b:
        return _real(0, a.b * b.b, a.d * b.d)
    a, b, d = _pair(a, b)
    return _real(a.a * b.a + a.b * b.b * d, a.a * b.b + a.b * b.a, d)


def _real_inv(a):
    denominator = _frac(a.a * a.a - a.b * a.b * a.d)
    return _real(a.a / denominator, -a.b / denominator, a.d)


def _scalar(node):
    op, a, *rest = node
    if op == "num":
        return _real(a)
    if op == "name":
        raise ValueError("not a numerical answer")
    first = _scalar(a)
    if op == "neg":
        return _real(-first.a, -first.b, first.d)
    if op == "sqrt":
        if first.b:
            raise ValueError("nested field extension")
        return _real(0, 1, first.a)
    if op == "pow":
        exponent = rest[0]
        if not first.a and not first.b and not exponent:
            raise ValueError("undefined zero to zero")
        if exponent < 0:
            first = _real_inv(first)
        out = _real(1)
        for _ in range(abs(exponent)):
            out = _real_mul(out, first)
        return out
    second = _scalar(rest[0])
    if op in ("+", "-"):
        return _real_add(first, second, 1 if op == "+" else -1)
    return _real_mul(first, second if op == "*" else _real_inv(second))


def _key(value):
    sign = (value.b > 0) - (value.b < 0)
    return (value.a, sign, _frac(value.b * value.b * value.d))


def _render(value):
    a, sign, d = _key(value)
    if not sign:
        return str(a)
    radical = f"sqrt({d})"
    if a:
        return str(a) + ("+" if sign > 0 else "-") + radical
    return ("" if sign > 0 else "-") + radical


def _split(text, *, allow_or=False):
    """Separators must be at top level, outside exact arithmetic groups."""
    pieces = []
    stack = []
    start = new = 0
    closers = {"(": ")", "{": "}", "[": "]"}
    while new < len(text):
        char = text[new]
        if char in closers:
            stack.append(closers[char])
        elif char in closers.values():
            if not stack or stack.pop() != char:
                raise ValueError("mismatched delimiters")
        elif not stack:
            separated = (1 if char in ",;" else
                         5 if text[new:new + 5].lower() == " and " else
                         4 if allow_or and text[new:new + 4].lower() == " or " else 0)
            if separated:
                pieces.append(text[start:new].strip())
                new += separated
                start = new
                continue
        new += 1
    if stack:
        raise ValueError("unclosed delimiter")
    return (*pieces, text[start:].strip())


def _equations(text):
    text = text.strip()
    if (text.startswith("[") and text.endswith("]")) or (text.startswith("{") and text.endswith("}")):
        text = text[1:-1]
    equations = _split(text)
    if not 1 <= len(equations) <= 2:
        raise ValueError("only one or two equations")
    pairs = []
    for equation in equations:
        if equation.count("=") != 1:
            raise ValueError("an explicit equality is required")
        pairs.append(tuple(map(str.strip, equation.split("="))))
    return tuple(pairs)


def _scope(question):
    if not isinstance(question, str) or len(question) > 768:
        return None
    text = _normal(question).rstrip(".?!").strip()
    for pattern in (_FORWARD, _BACKWARD, _ORDERED_PAIR, _ROOTS):
        match = pattern.fullmatch(text)
        if match is None:
            continue
        pairs = _equations(match["eq"])
        trees = tuple((_Parse(left).run(), _Parse(right).run()) for left, right in pairs)
        if pattern is _ROOTS:
            if len(trees) != 1:
                return None
            todo = list(trees[0]); names = set()
            while todo:
                op, a, *rest = todo.pop()
                if op == "name":
                    names.add(a)
                if isinstance(a, tuple):
                    todo.append(a)
                todo.extend(value for value in rest if isinstance(value, tuple))
            if len(names) != 1:
                return None
            targets = tuple(names)
        else:
            targets = tuple(re.findall(r"\b[A-Za-z]\b", match["target"]))
        if len(targets) != len(trees) or len(set(targets)) != len(targets):
            return None
        is_real = bool(match.groupdict().get("domain"))
        return targets, trees, pairs, is_real
    return None


def _solution(scope):
    targets, trees, pairs, real_domain = scope
    reduced = [_poly_add(_poly(left, targets), _poly(right, targets), -1) for left, right in trees]
    evidence = tuple(f"equality{n + 1}={left}={right}" for n, (left, right) in enumerate(pairs))
    if len(targets) == 2:
        if any(set(eq) - {_CONST, _X, _Y} for eq in reduced):
            return None
        (a, b, c), (d, e, f) = (tuple(eq.get(t, F(0)) for t in (_X, _Y, _CONST)) for eq in reduced)
        determinant = _frac(a * e - d * b)
        if not determinant:
            return None
        x, y = _frac((b * f - c * e) / determinant), _frac((c * d - a * f) / determinant)
        if a * x + b * y + c or d * x + e * y + f:
            return None
        return "algebra_linear_system", (_real(x), _real(y)), (*evidence, f"determinant={determinant}", "verified=both_equalities")
    equation, = reduced
    a, b, c = (equation.get(t, F(0)) for t in (_XX, _X, _CONST))
    if a:
        discriminant = _frac(b * b - 4 * a * c)
        if discriminant < 0:
            if not real_domain:
                return None
            roots = ()
        else:
            roots = tuple(_real(-b / (2 * a), F(sign) / (2 * a), discriminant) for sign in ((0,) if not discriminant else (-1, 1)))
            for root in roots:
                squared = _real_mul(root, root)
                got = _real_add(_real_mul(_real(a), squared), _real_add(_real_mul(_real(b), root), _real(c)))
                if got.a or got.b:
                    return None
        return "algebra_quadratic_roots", roots, (*evidence, f"discriminant={discriminant}", "verified=root_set")
    if b:
        x = _frac(-c / b)
        if b * x + c:
            return None
        return "algebra_linear_equation", (_real(x),), (*evidence, "verified=equality")
    return None


def _candidate(text, targets, values):
    if not isinstance(text, str) or not 0 < len(text) <= 256:
        return False
    text = _normal(text).strip()
    if not values:
        return bool(re.fullmatch(r"no\s+real\s+(?:roots?|solutions?)", text, re.I))
    # A common target prefix can apply to a whole set; all labels are still checked.
    prefix = re.fullmatch(r"([A-Za-z])\s*(?:∈|=)\s*(\{.+\})", text)
    if prefix:
        if len(targets) != 1 or prefix[1] != targets[0]:
            return False
        text = prefix[2]
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    elif len(targets) == 2 and text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    if len(targets) == 1 and text.count("±") == 1:
        if len(values) != 2:
            return False
        cases = (text.replace("±", "+"), text.replace("±", "-"))
    else:
        cases = _split(text, allow_or=len(targets) == 1)
    if len(cases) != len(values):
        return False
    named, unnamed = {}, []
    ordered = []
    for case in cases:
        label = None
        if "=" in case:
            label, case = map(str.strip, case.split("=", 1))
            if label not in targets:
                return False
        value = _key(_scalar(_Parse(case).run()))
        if label is None:
            unnamed.append(value)
        else:
            if label in named and len(targets) == 2:
                return False
            named[label] = value
        ordered.append(value)
    expected = tuple(map(_key, values))
    if len(targets) == 1:
        return sorted(expected) == sorted(ordered)
    if named:
        return not unnamed and expected == tuple(named[name] for name in targets)
    return expected == tuple(unnamed)


def find_algebra_laws(question, choices) -> tuple[tuple[int, str, str, tuple[str, ...]], ...]:
    if not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26:
        return ()
    try:
        scope = _scope(question)
        if scope is None or (solution := _solution(scope)) is None:
            return ()
        law, values, trace = solution
    except (ArithmeticError, RecursionError, ValueError):
        return ()
    targets = scope[0]
    hits = []
    for index, choice in enumerate(choices):
        try:
            if _candidate(choice, targets, values):
                hits.append(index)
        except (ArithmeticError, KeyError, RecursionError, ValueError):
            continue
    if len(hits) != 1:
        return ()
    if len(targets) == 2:
        answer = ";".join(f"{target}={_render(value)}" for target, value in zip(targets, values))
    else:
        answer = targets[0] + "={" + ",".join(sorted(map(_render, values))) + "}"
    return ((hits[0], law, answer, ("targets=" + ",".join(targets), *trace)),)
