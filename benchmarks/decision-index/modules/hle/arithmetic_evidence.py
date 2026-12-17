from __future__ import annotations

import ast
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import re
import unicodedata
from typing import Any, Callable


MODULE_ID = "hle.arithmetic_evidence"
DATASET_ID = "hle-multichoice-v1.1-canonical-decline-509"
DECLINE_TEXT = "I don't know"
MAX_BITS = 256
CALCULATION_CUE = re.compile(
    r"\b(?:calculate|compute|evaluate|simplify)\b|\bwhat\s+is\s+(?:the\s+value\s+of\s+)?",
    re.IGNORECASE,
)
NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)"
LITERAL_ARITHMETIC = re.compile(
    rf"(?<![A-Za-z0-9_.])[+-]?{NUMBER}(?:\s*[+\-−*/^×÷]\s*[+-]?{NUMBER})+"
)
LATEX_FRACTION = re.compile(r"\\frac\s*\{\s*([+-]?\d+)\s*\}\s*\{\s*([+-]?\d+)\s*\}")


@dataclass(frozen=True)
class CandidateFilter:
    candidate_indices: tuple[int, ...]
    materials: list[dict[str, Any]]
    observation: dict[str, Any]


def _bounded(value: Fraction) -> Fraction:
    if value.numerator.bit_length() > MAX_BITS or value.denominator.bit_length() > MAX_BITS:
        raise ValueError("arithmetic result outside bounded domain")
    return value


def _evaluate_node(node: ast.AST) -> Fraction:
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return _bounded(Fraction(str(node.value)))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _evaluate_node(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    if isinstance(node, ast.BinOp):
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        if isinstance(node.op, ast.Add):
            return _bounded(left + right)
        if isinstance(node.op, ast.Sub):
            return _bounded(left - right)
        if isinstance(node.op, ast.Mult):
            return _bounded(left * right)
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ValueError("division by zero")
            return _bounded(left / right)
        if isinstance(node.op, ast.Pow):
            if right.denominator != 1 or abs(right.numerator) > 12:
                raise ValueError("unsupported exponent")
            return _bounded(left ** right.numerator)
    raise ValueError("unsupported arithmetic expression")


def _parse_expression(text: str) -> Fraction | None:
    expression = unicodedata.normalize("NFKC", text).strip()
    expression = expression.replace("−", "-").replace("×", "*").replace("÷", "/")
    expression = LATEX_FRACTION.sub(r"(\1/\2)", expression)
    expression = expression.replace("^", "**")
    try:
        return _evaluate_node(ast.parse(expression, mode="eval"))
    except (ArithmeticError, SyntaxError, ValueError, ZeroDivisionError):
        return None


def _question_expression(question: str) -> tuple[str, Fraction] | None:
    if "=" in question:
        return None
    found: set[tuple[str, Fraction]] = set()
    for cue in CALCULATION_CUE.finditer(question):
        suffix = question[cue.end():]
        matches = list(LITERAL_ARITHMETIC.finditer(suffix))
        if len(matches) != 1:
            continue
        expression = matches[0].group(0).strip()
        value = _parse_expression(expression)
        if value is not None:
            found.add((expression, value))
    return next(iter(found)) if len(found) == 1 else None


def _candidate_value(candidate: str) -> Fraction | None:
    text = unicodedata.normalize("NFKC", candidate).strip()
    text = text.strip("$` ")
    if text.startswith(r"\(") and text.endswith(r"\)"):
        text = text[2:-2].strip()
    if text.endswith("%"):
        value = _parse_expression(text[:-1])
        return value / 100 if value is not None else None
    return _parse_expression(text)


def _selected_index(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    try:
        output = judge({
            "問い": question,
            "候補": [candidates[index] for index in indices],
            "資料": materials,
        })
    except Exception as exc:
        return None, f"CORE_CALL_FAILED_{type(exc).__name__}"
    if not isinstance(output, dict) or output.get("状態") != "COMMIT":
        return None, "CORE_DID_NOT_COMMIT"
    adopted = output.get("採用")
    label = adopted.get("ラベル") if isinstance(adopted, dict) else None
    if not isinstance(label, str) or len(label) != 1 or not ("A" <= label <= "Z"):
        return None, "CORE_RETURNED_INVALID_LABEL"
    local_index = ord(label) - ord("A")
    if local_index >= len(indices):
        return None, "CORE_LABEL_OUTSIDE_BATCH"
    original_index = indices[local_index]
    if adopted.get("本文") != candidates[original_index]:
        return None, "CORE_LABEL_TEXT_MISMATCH"
    return original_index, "COMMIT"


def _stable_core_choice(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    forward, status = _selected_index(question, candidates, materials, indices, judge)
    if forward is None:
        return None, status
    reverse, status = _selected_index(
        question, candidates, materials, tuple(reversed(indices)), judge
    )
    if reverse is None:
        return None, status
    if forward != reverse:
        return None, "CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER"
    return forward, "STABLE"


def _fail_open(candidates: list[str], materials: list[dict[str, Any]], status: str,
               **details: Any) -> CandidateFilter:
    original = tuple(range(len(candidates)))
    return CandidateFilter(original, materials, {
        "module": MODULE_ID,
        "status": status,
        "dataset_scope": DATASET_ID,
        "candidate_count": len(candidates),
        "finalist_candidate_indices": list(original),
        **details,
    })


def propose_candidates(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> CandidateFilter:
    """Add bounded exact arithmetic evidence and let the same core choose.

    The parser accepts only one explicitly requested literal arithmetic
    expression and numeric answer choices. It reads no target, ID, or category.
    The proof is provided to the core, which must commit to the computed option
    in both finalist orders before any choices are removed.
    """
    original = tuple(range(len(candidates)))
    if not isinstance(question, str) or not question.strip() or not 3 <= len(candidates) <= 26:
        return _fail_open(candidates, materials, "INVALID_INPUT_SHAPE_FAIL_OPEN")
    if len(materials) >= 64:
        return _fail_open(candidates, materials, "MATERIAL_LIMIT_FAIL_OPEN")

    parsed = _question_expression(question)
    if parsed is None:
        return _fail_open(candidates, materials, "NO_UNAMBIGUOUS_LITERAL_EXPRESSION")
    expression, value = parsed

    decline_indices = [index for index, text in enumerate(candidates) if text.strip() == DECLINE_TEXT]
    if len(decline_indices) > 1:
        return _fail_open(candidates, materials, "DUPLICATE_DECLINE_OPTION_FAIL_OPEN")
    decline_index = decline_indices[0] if decline_indices else None
    answer_indices = tuple(index for index in original if index != decline_index)
    values = {index: _candidate_value(candidates[index]) for index in answer_indices}
    if any(candidate_value is None for candidate_value in values.values()):
        return _fail_open(candidates, materials, "NON_NUMERIC_OPTION_FAIL_OPEN",
                          expression_sha256=hashlib.sha256(expression.encode("utf-8")).hexdigest())
    matches = [index for index, candidate_value in values.items() if candidate_value == value]
    if len(matches) != 1:
        return _fail_open(candidates, materials, "NO_UNIQUE_EXACT_OPTION_MATCH",
                          expression_sha256=hashlib.sha256(expression.encode("utf-8")).hexdigest(),
                          exact_match_count=len(matches))
    match_index = matches[0]
    alternatives = [index for index in answer_indices if index != match_index]
    if not alternatives:
        return _fail_open(candidates, materials, "NO_ALTERNATIVE_FINALIST")
    runner_up = min(
        alternatives,
        key=lambda index: (abs(values[index] - value),
                           unicodedata.normalize("NFKC", candidates[index]).casefold()),
    )
    finalists = {match_index, runner_up}
    if decline_index is not None:
        finalists.add(decline_index)
    finalist_indices = tuple(sorted(finalists))
    proof = {
        "method": "bounded exact rational arithmetic",
        "expression": expression,
        "result_fraction": f"{value.numerator}/{value.denominator}",
        "matching_original_candidate_index": match_index,
        "instruction": "Independently verify this derivation before selecting an option.",
    }
    proof_material = {
        "識別子": "hle-derived-arithmetic-proof",
        "題名": "HLE input-derived exact arithmetic check",
        "本文": json.dumps(proof, ensure_ascii=False, sort_keys=True),
    }
    prepared_materials = [*materials, proof_material]
    core_winner, status = _stable_core_choice(
        question, candidates, prepared_materials, finalist_indices, judge
    )
    if core_winner != match_index:
        return _fail_open(candidates, materials, "FAIL_OPEN_FINAL_" + status,
                          expression_sha256=hashlib.sha256(expression.encode("utf-8")).hexdigest(),
                          exact_match_count=1)

    return CandidateFilter(finalist_indices, prepared_materials, {
        "module": MODULE_ID,
        "status": "PROPOSED_CORE_VERIFIED_ARITHMETIC_FINALISTS",
        "dataset_scope": DATASET_ID,
        "candidate_count": len(candidates),
        "expression_sha256": hashlib.sha256(expression.encode("utf-8")).hexdigest(),
        "derived_result_fraction": f"{value.numerator}/{value.denominator}",
        "answer_candidate_index": match_index,
        "runner_up_candidate_index": runner_up,
        "finalist_candidate_indices": list(finalist_indices),
        "order_verified_winner_index": core_winner,
    })
