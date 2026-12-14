# SPDX-License-Identifier: Apache-2.0
"""Closed symbolic calculations with separately matched answer expressions."""

from fractions import Fraction
import re
from unicodedata import normalize


SymbolicFinding = tuple[int, str, str, tuple[str, ...]]
_NAME = r"[a-z][a-z0-9_]{0,15}"
_DIRECTIVE = r"(?:find|compute|calculate|determine|give|what\s+are|what\s+is)\s+"
_END = r"(?=\s*(?:[.?!;]|$))"
_CLAUSE = r"(?=\s*(?:[.?!;,]|$)|\s+(?:and|where|with)\b)"
_UNBOUND = re.compile(
    r"\b(?:not|never|unless|except|ignore|excluding|instead|rather|approximately|approximate|"
    r"initially|finally|previously|later|changes?|changed)\b"
)


def _math(text):
    text = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", lambda m: "^" + m[1].translate(
        str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
    ), text)
    text = normalize("NFKC", text).casefold().translate(str.maketrans("−⋅×", "-·*"))
    text = re.sub(r"\\(?:left|right|bigl|bigr|displaystyle|,|;|!)(?![a-z])", "", text)
    text = re.sub(r"\\(?:vec|hat|boldsymbol|mathbf)\s*\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\(?:vec|hat|boldsymbol|mathbf)\s+([a-z])\b", r"\1", text)
    text = re.sub(r"\\(?:varepsilon|epsilon)\b|[εϵ]|\bvarepsilon\b", "epsilon", text)
    text = re.sub(r"\\sigma\b|σ", "sigma", text)
    for src, dst in ((r"\cdot", "·"), (r"\pm", "±"), (r"\mp", "±"), (r"\propto", "∝")):
        text = re.sub(re.escape(src) + r"(?![a-z])", lambda _: dst, text)
    text = re.sub(r"\\[()\[\]]|\$", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _unique_eligible(choices, matches):
    found = [i for i, choice in enumerate(choices) if matches(_math(choice))]
    return found[0] if len(found) == 1 else None


def _pair(choice, scale):
    choice = re.sub(r"^(?:the )?(?:energy )?eigenvalues (?:are|=)\s*", "", choice)
    choice = re.sub(r"\s+", " ", choice).strip().removesuffix(".").strip()
    if len(choice) >= 2 and (choice[0], choice[-1]) in {("(", ")"), ("{", "}"), ("[", "]")}:
        choice = choice[1:-1].strip()
    if re.fullmatch(rf"(?:±|\+\s*/\s*-|-\s*/\s*\+)\s*{scale}", choice):
        return True
    m = re.fullmatch(rf"([+-]?)\s*{scale}\s*(?:,|\band\b|/)\s*([+-]?)\s*{scale}", choice)
    return m is not None and {m[1] or "+", m[2] or "+"} == {"+", "-"}


def _unit_direction(question, name):
    key = re.escape(name)
    if re.search(rf"\b{key}\s+(?:is|denotes|represents)\s+(?:a\s+)?complex\b", question):
        return False
    descriptor = r"(?:real\s+)?(?:three-dimensional\s+)?unit\s+vector"
    stated = bool(re.search(rf"\b{key}\s+(?:is|denotes|represents)\s+(?:a\s+)?{descriptor}\b|"
                            rf"\b{descriptor}\s+{key}\b", question))
    bindings = tuple(re.finditer(rf"\b{key}\s*=", question))
    if not bindings:
        return stated
    rational = r"[+-]?\d{1,9}(?:/\d{1,9}|\.\d{1,9})?"
    if len(bindings) != 1:
        return False
    vector = re.match(rf"\s*\(\s*({rational})\s*,\s*({rational})\s*,\s*({rational})\s*\){_CLAUSE}",
                      question[bindings[0].end():])
    if vector is None:
        return False
    try:
        return sum(Fraction(value) ** 2 for value in vector.groups()) == 1
    except (ValueError, ZeroDivisionError):
        return False


def _pauli_spectrum(question, choices):
    if not re.search(rf"\b{_DIRECTIVE}(?:the\s+)?(?:energy\s+)?(?:eigenvalues|spectrum)\s+"
                     rf"of\s+(?:h|the\s+hamiltonian(?:\s+h)?){_END}", question):
        return None
    if not (re.search(r"\bsigma\s*(?:,|is|denotes|represents)\s*(?:the\s+)?"
                      r"(?:vector\s+of\s+pauli\s+matrices|pauli\s+(?:matrix\s+)?vector|pauli\s+matrices)\b", question)
            or re.search(r"\bpauli\s+(?:matrix\s+)?vector\s+sigma\b", question)):
        return None
    assignments = tuple(re.finditer(r"\bh\s*=", question))
    if len(assignments) != 1:
        return None
    expr = question[assignments[0].end():].lstrip()
    pattern = rf"(?P<scale>epsilon|e_0|e0)\s*\*?\s*(?P<wrap>\()?\s*"
    pattern += rf"(?P<a>{_NAME})\s*(?:[·.]|\bdot\b)\s*(?P<b>{_NAME})\s*(?(wrap)\)){_CLAUSE}"
    m = re.match(pattern, expr)
    if m is None or (m['a'] == 'sigma') == (m['b'] == 'sigma'):
        return None
    axis = m['b'] if m['a'] == 'sigma' else m['a']
    if axis in {'h', m['scale']} or not _unit_direction(question, axis):
        return None
    scale = m['scale']
    index = _unique_eligible(choices, lambda choice: _pair(choice, re.escape(scale)))
    if index is None:
        return None
    return index, "pauli_direction_spectrum", f"spectrum(h)={{-{scale},+{scale}}}", (
        f"H={scale}*({axis}·sigma)", f"{axis} is a real unit vector", "sigma is the Pauli vector",
        f"({axis}·sigma)^2=I and trace(H)=0", f"det(lambda*I-H)=lambda^2-{scale}^2",
    )


def _power(raw, name, *, choice=False):
    name = re.escape(name)
    raw = raw.strip()
    if raw.startswith('(') and raw.endswith(')'):
        raw = raw[1:-1].strip()
    raw = re.sub(r"\\(?:dfrac|tfrac|frac)\s*\{1\}\s*\{([^{}]+(?:\{[+-]?\d+\}[^{}]*)?)\}", r"1/(\1)", raw)
    if raw == "1":
        return 0
    reciprocal = re.match(r"^1\s*/\s*", raw)
    if choice:
        # A positive prefactor does not change the stated proportional law.
        factor = re.fullmatch(r"(\+?\d{1,9}(?:\.\d{1,9})?)\s*\*?\s*(.+)", raw)
        if factor and Fraction(factor[1]) > 0 and reciprocal is None:
            raw = factor[2]
    if reciprocal:
        raw = raw[reciprocal.end():].strip()
        if raw.startswith('(') and raw.endswith(')'):
            raw = raw[1:-1].strip()
    exp = r"[+-]?\d{1,3}"
    match = re.fullmatch(rf"{name}(?:\s*(?:\^|\*\*)\s*(?:\{{({exp})\}}|\(({exp})\)|({exp})))?", raw)
    if match is None:
        return None
    exponent = next((int(n) for n in match.groups() if n is not None), 1)
    return -exponent if reciprocal else exponent


def _density_exponent(question, name):
    key = re.escape(name)
    source = rf"(?:\b(?:the\s+)?(?:probability\s+)?density\s+of\s+{key}\s+is\s+proportional\s+to\s+|"
    source += rf"\b[fp]_{key}\s*\(\s*{key}\s*\)\s*(?:∝|is\s+proportional\s+to)\s*)"
    density = tuple(re.finditer(rf"{source}([^.;?!,]+?){_END}", question))
    uniform = bool(re.search(rf"\b{key}\s+is\s+uniformly\s+distributed\s+on\s+"
                             r"(?:a\s+)?(?:bounded\s+)?positive\s+interval\b", question))
    if not density:
        return 0 if uniform else None
    if len(density) != 1 or uniform:
        return None
    return _power(density[0][1], name)


def _reciprocal_density(question, choices):
    target = re.search(rf"\b{_DIRECTIVE}(?:the\s+)?(?:probability\s+)?density\s+of\s+({_NAME})\s+"
                       rf"(?:is\s+)?proportional\s+to{_END}", question)
    if target is None:
        target = re.search(rf"\b{_DIRECTIVE}(?:the\s+)?(?:proportional\s+density|density\s+scaling)\s+"
                           rf"of\s+({_NAME}){_END}", question)
    if target is None:
        return None
    new = target[1]
    bindings = tuple(re.finditer(rf"\b{re.escape(new)}\s*=", question))
    if len(bindings) != 1:
        return None
    expr = question[bindings[0].end():].lstrip()
    inverse = re.match(rf"(?:1\s*/\s*({_NAME})|\\frac\{{1\}}\{{({_NAME})\}}|"
                       rf"({_NAME})\s*(?:\^|\*\*)\s*(?:-1|\{{-1\}}|\(-1\))){_CLAUSE}", expr)
    if inverse is None:
        return None
    old = next(n for n in inverse.groups() if n is not None)
    key = re.escape(old)
    if re.search(rf"\b{key}\s+is\s+(?:strictly\s+)?(?:negative|zero)\b|\b{key}\s*(?:<|≤|<=|=)\s*0(?:\s|[.?!;,]|$)", question):
        return None
    if new == old or not (
        re.search(rf"\b{key}\s+is\s+(?:(?:a\s+)?strictly\s+)?positive\b", question)
        or re.search(rf"\b{key}\s*>\s*0\b", question)
        or re.search(rf"\b{key}\s+is\s+uniformly\s+distributed\s+on\s+(?:a\s+)?(?:bounded\s+)?positive\s+interval\b", question)
    ):
        return None
    old_power = _density_exponent(question, old)
    if old_power is None:
        return None
    new_power = -old_power - 2

    def matches(choice):
        choice = re.sub(rf"^(?:[fp](?:_{re.escape(new)})?\s*\(\s*{re.escape(new)}\s*\)|"
                        rf"(?:the\s+)?density\s+of\s+{re.escape(new)})\s*(?:∝|is\s+proportional\s+to|~)\s*", "", choice)
        return _power(choice.strip().removesuffix('.'), new, choice=True) == new_power

    index = _unique_eligible(choices, matches)
    if index is None:
        return None
    return index, "reciprocal_density_jacobian", f"f_{new}({new})∝{new}^{new_power}", (
        f"{old}>0 and {new}=1/{old}", f"f_{old}({old})∝{old}^{old_power} on its support",
        f"{old}=1/{new} and |d{old}/d{new}|={new}^-2",
        f"f_{new}({new})=f_{old}(1/{new})*{new}^-2 on mapped support",
    )


def find_symbolic_laws(question: str, choices: tuple[str, ...]) -> tuple[SymbolicFinding, ...]:
    """Return only fully bound laws with a unique expression equivalent to the result."""
    statement = _math(question)
    if _UNBOUND.search(statement) or len(re.findall(rf"\b{_DIRECTIVE}", statement)) != 1:
        return ()
    return tuple(r for solve in (_pauli_spectrum, _reciprocal_density) if (r := solve(statement, choices)) is not None)
