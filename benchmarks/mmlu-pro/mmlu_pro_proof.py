"""High-precision, MMLU-Pro-only calculation proposals.

The module receives only the question text and the ordered answer choices.
It never receives question IDs, categories, labels, explanations, or scoring
data. It abstains unless a narrowly parsed calculation yields exactly one
numeric choice.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from fractions import Fraction
from unicodedata import normalize


VERSION = "mmlu-pro-proof-v1"
_MAX_NUMERATOR = 10**12
_MAX_AST_NODES = 64
_NEGATIVE_PROMPT = re.compile(
    r"\b(?:not|except|unless|false|incorrect|least likely|all but|"
    r"does not|isn't|aren't|cannot|can't)\b",
    re.IGNORECASE,
)
_ASKS_FOR_VALUE = re.compile(
    r"\b(?:calculate|compute|evaluate|simplify|what\s+is|how\s+much|"
    r"find\s+(?:the\s+)?value|value\s+of|result\s+of)\b",
    re.IGNORECASE,
)
_EXPRESSION_CUE = re.compile(
    r"\b(?:what\s+is\s+the\s+value\s+of|what\s+is|how\s+much\s+is|"
    r"calculate|compute|evaluate|simplify|find\s+(?:the\s+)?value\s+of|"
    r"value\s+of|result\s+of)\b\s*[:=]?",
    re.IGNORECASE,
)
_EXPRESSION_CHARS = re.compile(r"[0-9.,+\-*/^%×÷()\s]+")
_NUMBER = r"[+\-]?\d+(?:,\d{3})*(?:\.\d+)?"
_NUMERIC_CHOICE = re.compile(
    rf"^\s*(?P<expr>{_NUMBER}(?:\s*(?:\*\*|[+\-*/^%×÷])\s*{_NUMBER})*)"
    r"\s*(?P<unit>.*?)\s*$"
)


@dataclass(frozen=True)
class MMLUProof:
    index: int
    rule: str
    expression: str
    value: str
    input_sha256: str
    choices_sha256: str
    version: str = VERSION


def _json_digest(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def _canonical(text: str) -> str:
    return " ".join(normalize("NFKC", text).casefold().split())


def _fraction(value: ast.AST) -> Fraction | None:
    if isinstance(value, ast.Constant) and type(value.value) in (int, float):
        try:
            result = Fraction(str(value.value))
        except (ValueError, ZeroDivisionError):
            return None
        return result if _bounded(result) else None
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, (ast.UAdd, ast.USub)):
        operand = _fraction(value.operand)
        if operand is None:
            return None
        result = operand if isinstance(value.op, ast.UAdd) else -operand
        return result if _bounded(result) else None
    if not isinstance(value, ast.BinOp):
        return None
    left = _fraction(value.left)
    right = _fraction(value.right)
    if left is None or right is None:
        return None
    try:
        if isinstance(value.op, ast.Add):
            result = left + right
        elif isinstance(value.op, ast.Sub):
            result = left - right
        elif isinstance(value.op, ast.Mult):
            result = left * right
        elif isinstance(value.op, ast.Div):
            if right == 0:
                return None
            result = left / right
        elif isinstance(value.op, ast.Pow):
            if right.denominator != 1 or abs(right.numerator) > 8:
                return None
            result = left**right.numerator
        elif isinstance(value.op, ast.Mod):
            if right == 0:
                return None
            result = left % right
        else:
            return None
    except (ArithmeticError, OverflowError, ValueError):
        return None
    return result if _bounded(result) else None


def _bounded(value: Fraction) -> bool:
    return (
        abs(value.numerator) <= _MAX_NUMERATOR
        and value.denominator <= _MAX_NUMERATOR
        and math.isfinite(float(value))
    )


def _eval_numeric_expression(expression: str) -> Fraction | None:
    expression = normalize("NFKC", expression)
    expression = expression.replace("−", "-").replace("×", "*").replace("÷", "/").replace("·", "*")
    expression = re.sub(r"\\(?:left|right)\b", "", expression)
    expression = re.sub(r"\\(?:times|cdot)\b", "*", expression)
    expression = re.sub(r"\\div\b", "/", expression)
    expression = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", expression)
    expression = expression.replace("^", "**")
    # Only simple integer LaTeX fractions are accepted. Nested or symbolic
    # LaTeX remains unsupported and therefore cannot produce a proposal.
    expression = re.sub(r"\\frac\s*\{(-?\d+)\}\s*\{(-?\d+)\}", r"(\1/\2)", expression)
    expression = expression.strip()
    if not expression or len(expression) > 160:
        return None
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError):
        return None
    if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
        return None
    return _fraction(tree.body)


def _candidate_values(choices: tuple[str, ...]) -> list[tuple[Fraction, str]] | None:
    values: list[tuple[Fraction, str]] = []
    units: set[str] = set()
    for choice in choices:
        text = normalize("NFKC", choice).strip()
        text = re.sub(r"^[A-Z]\s*[.)]\s*", "", text, flags=re.IGNORECASE)
        match = _NUMERIC_CHOICE.fullmatch(text.replace(",", ""))
        if match is None:
            return None
        value = _eval_numeric_expression(match.group("expr"))
        if value is None:
            return None
        unit = " ".join(match.group("unit").casefold().split())
        values.append((value, unit))
        units.add(unit)
    # Comparing values expressed in different units would require another
    # proof rule, so this module abstains from mixed-unit choice sets.
    if len(units) != 1:
        return None
    return values


def _proof_for_value(
    question: str,
    choices: tuple[str, ...],
    value: Fraction,
    rule: str,
    expression: str,
) -> MMLUProof | None:
    candidates = _candidate_values(choices)
    if candidates is None:
        return None
    hits = [index for index, (candidate, _unit) in enumerate(candidates) if candidate == value]
    if len(hits) != 1:
        return None
    return MMLUProof(
        index=hits[0],
        rule=rule,
        expression=expression,
        value=str(value),
        input_sha256=_json_digest(question),
        choices_sha256=_json_digest(choices),
    )


def _explicit_expression(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question) or not _ASKS_FOR_VALUE.search(question):
        return None
    text = normalize("NFKC", question).replace("−", "-")
    matches: list[tuple[str, Fraction]] = []
    for cue in _EXPRESSION_CUE.finditer(text):
        tail = text[cue.end() :].lstrip()
        match = _EXPRESSION_CHARS.match(tail)
        if match is None:
            continue
        expression = match.group(0).strip().rstrip(".,;:")
        if not re.search(r"(?:\*\*|[+\-*/^%×÷])", expression):
            continue
        value = _eval_numeric_expression(expression)
        if value is not None:
            matches.append((expression, value))
    # Multiple independent calculations make the intended target ambiguous.
    unique = {(expr, value) for expr, value in matches}
    if len(unique) != 1:
        return None
    expression, value = next(iter(unique))
    return _proof_for_value(question, choices, value, "explicit_arithmetic", expression)


def _percentage_of(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    match = re.search(rf"\b({_NUMBER})\s*%\s*of\s*({_NUMBER})\b", normalize("NFKC", question), re.I)
    if match is None:
        return None
    percent = _eval_numeric_expression(match.group(1))
    whole = _eval_numeric_expression(match.group(2))
    if percent is None or whole is None:
        return None
    return _proof_for_value(
        question,
        choices,
        percent * whole / 100,
        "percentage_of",
        f"{match.group(1)}% of {match.group(2)}",
    )


def _word_sum_or_product(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    match = re.search(
        rf"\b(?:sum|total|product)\s+of\s+({_NUMBER})\s+(?:and|,)?\s*({_NUMBER})\b",
        normalize("NFKC", question),
        re.I,
    )
    if match is None:
        return None
    left = _eval_numeric_expression(match.group(1))
    right = _eval_numeric_expression(match.group(2))
    if left is None or right is None:
        return None
    operation = "*" if re.search(r"\bproduct\b", match.group(0), re.I) else "+"
    value = left * right if operation == "*" else left + right
    return _proof_for_value(
        question, choices, value, "word_product" if operation == "*" else "word_sum",
        f"{match.group(1)} {operation} {match.group(2)}",
    )


def _mean_or_median(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    match = re.search(
        rf"\b(?P<stat>mean|average|median)\s+of\s+(?P<values>{_NUMBER}(?:\s*(?:,\s*and|,|and)\s*{_NUMBER})+)\b",
        normalize("NFKC", question),
        re.I,
    )
    if match is None:
        return None
    raw_values = re.findall(_NUMBER, match.group("values"))
    values = [_eval_numeric_expression(value) for value in raw_values]
    if len(values) < 2 or any(value is None for value in values):
        return None
    numbers = [value for value in values if value is not None]
    stat = match.group("stat").casefold()
    if stat == "median":
        ordered = sorted(numbers)
        middle = len(ordered) // 2
        value = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
        rule = "median"
    else:
        value = sum(numbers, Fraction(0, 1)) / len(numbers)
        rule = "arithmetic_mean"
    return _proof_for_value(question, choices, value, rule, f"{stat} of {', '.join(raw_values)}")


def find_proof(question: str, choices: tuple[str, ...] | list[str]) -> MMLUProof | None:
    """Return a sealed proof only when one calculation uniquely matches a choice."""
    if not isinstance(question, str) or not question.strip():
        return None
    if not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26:
        return None
    normalized_choices = tuple(choices)
    if any(not isinstance(choice, str) or not choice.strip() for choice in normalized_choices):
        return None
    if len(set(normalized_choices)) < 2:
        return None
    solvers = (_explicit_expression, _percentage_of, _word_sum_or_product, _mean_or_median)
    proofs = [proof for solver in solvers if (proof := solver(question, normalized_choices)) is not None]
    if not proofs:
        return None
    # Independent rules that disagree are a reason to abstain.
    if len({(proof.index, proof.value) for proof in proofs}) != 1:
        return None
    return proofs[0]


def verify_proof(question: str, choices: tuple[str, ...] | list[str], proof: MMLUProof) -> bool:
    """Recompute the proposal against the exact input and ordered choice tuple."""
    if not isinstance(proof, MMLUProof) or proof.version != VERSION:
        return False
    recomputed = find_proof(question, choices)
    return recomputed is not None and asdict(recomputed) == asdict(proof)


def proof_digest(proof: MMLUProof) -> str:
    return _json_digest(asdict(proof))


__all__ = ["MMLUProof", "VERSION", "find_proof", "proof_digest", "verify_proof"]
