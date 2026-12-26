"""High-precision, MMLU-Pro-only calculation proposals.

The module receives only the question text and the ordered answer choices.
It never receives question IDs, categories, labels, explanations, or scoring
data. It abstains unless a narrowly parsed calculation yields exactly one
choice.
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

from mmlu_counting import infer as infer_counting
from mmlu_graph import infer as infer_graph
from mmlu_interest import infer as infer_interest
from mmlu_applied import infer as infer_applied
from mmlu_algebra import infer as infer_algebra
from mmlu_economics import infer as infer_economics
from mmlu_physics import infer as infer_physics
from mmlu_circuits import infer as infer_circuits
from mmlu_thermal import infer as infer_thermal
from mmlu_optics import infer as infer_optics
from mmlu_commerce import infer as infer_commerce
from mmlu_rate_ledger import infer as infer_rate_ledger
from mmlu_numeric import infer as infer_numeric
from mmlu_markets import infer as infer_markets
from mmlu_geometry import infer as infer_geometry
from mmlu_inference import infer as infer_sampling
from mmlu_series import infer as infer_series
from mmlu_linear import infer as infer_linear
from mmlu_accounting import infer as infer_accounting
from mmlu_atoms import infer as infer_atoms
from mmlu_design import infer as infer_design
from mmlu_discourse import infer as infer_discourse
from mmlu_electrical import infer as infer_electrical
from mmlu_motion import infer as infer_motion
from mmlu_thermofluid import infer as infer_thermofluid
from mmlu_waves import infer as infer_waves
from mmlu_finance import infer as infer_finance
from mmlu_emfield import infer as infer_emfield
from mmlu_computing import infer as infer_computing
from mmlu_number_theory import infer as infer_number_theory
from mmlu_ode import infer as infer_ode
from mmlu_solution import infer as infer_solution
from mmlu_laplace import infer as infer_laplace
from mmlu_electronics import infer as infer_electronics
from mmlu_radix import infer as infer_radix
from mmlu_random_variables import infer as infer_random_variables
from mmlu_polynomial_roots import infer as infer_polynomial_roots
from mmlu_molecular import infer as infer_molecular
from mmlu_decay import infer as infer_decay
from mmlu_information import infer as infer_information
from mmlu_microeconomics import infer as infer_microeconomics
from mmlu_population_genetics import infer as infer_population_genetics
from mmlu_phase_equilibrium import infer as infer_phase_equilibrium
from mmlu_work import infer as infer_work
from mmlu_laplace_extended import infer as infer_laplace_extended
from mmlu_monochromatic import infer as infer_monochromatic
from mmlu_quantum_spin import infer as infer_quantum_spin
from mmlu_stoichiometric import infer as infer_stoichiometric
from mmlu_cashflows import infer as infer_cashflows
from mmlu_ode_model import infer as infer_ode_model
from mmlu_discrete import infer as infer_discrete
from mmlu_logic import infer as infer_logic
from mmlu_language import infer as infer_language
from mmlu_mechanics import infer as infer_mechanics
from mmlu_stats import infer as infer_stats
from mmlu_distribution_model import infer as infer_distribution_model
from mmlu_integral_geometry import infer as infer_integral_geometry
from mmlu_symbolic_calculus import infer as infer_symbolic_calculus
from mmlu_probability import infer as infer_probability
from mmlu_system_metrics import infer as infer_system_metrics
from mmlu_finite_models import infer as infer_finite_models
from mmlu_numerical_methods import infer as infer_numerical_methods
from mmlu_process_models import infer as infer_process_models
from mmlu_portfolio_models import infer as infer_portfolio_models
from mmlu_inferential_models import infer as infer_inferential_models
from mmlu_os_algorithms import infer as infer_os_algorithms
from mmlu_operational_models import infer as infer_operational_models
from mmlu_optimization import infer as infer_optimization
from mmlu_constraint_models import infer as infer_constraint_models
from mmlu_computer_architecture import infer as infer_computer_architecture
from mmlu_statement_models import infer as infer_statement_models
from mmlu_macro_equilibrium import infer as infer_macro_equilibrium
from mmlu_epidemiology_models import infer as infer_epidemiology_models
from mmlu_decision_models import infer as infer_decision_models
from mmlu_quantified_reasoning import infer as infer_quantified_reasoning
from mmlu_ordered_constraints import infer as infer_ordered_constraints
from mmlu_set_population import infer as infer_set_population
from mmlu_condition_entailment import infer as infer_condition_entailment
from mmlu_causal_graph import infer as infer_causal_graph
from mmlu_policy_rules import infer as infer_policy_rules
from mmlu_research_designs import infer as infer_research_designs
from mmlu_workflow_capacity import infer as infer_workflow_capacity
from mmlu_definition_scope import infer as infer_definition_scope
from mmlu_argument_forms import infer as infer_argument_forms
from mmlu_bias_mechanisms import infer as infer_bias_mechanisms
from mmlu_stratified_comparisons import infer as infer_stratified_comparisons
from mmlu_social_choice import infer as infer_social_choice
from mmlu_regression_effects import infer as infer_regression_effects
from mmlu_structural_counterfactual import infer as infer_structural_counterfactual
from mmlu_linguistic_mechanisms import infer as infer_linguistic_mechanisms
from mmlu_market_structure import infer as infer_market_structure
from mmlu_normative_reasoning import infer as infer_normative_reasoning
from mmlu_coalition_power import infer as infer_coalition_power
from mmlu_epistemic_models import infer as infer_epistemic_models
from mmlu_stable_matching import infer as infer_stable_matching
from mmlu_cognitive_mechanisms import infer as infer_cognitive_mechanisms
from mmlu_expanded_registry import infer as infer_expanded_registry


VERSION = "mmlu-pro-proof-v5-capabilities"
# NFKC would turn 10² into 102, or silently erase subscripts.
_UNSUPPORTED_DIGITS = re.compile("[⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]")
_MAX_NUMERATOR = 10**12
_MAX_AST_NODES = 64
_MAX_POLY_DEGREE = 12
_MAX_POLY_TERMS = 64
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
        text = re.sub(r"^\s*x\s*=\s*", "", text, flags=re.IGNORECASE)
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
        if match is None or tail[match.end():].strip(" ?.!"):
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


# Percentage arithmetic is sufficient only after the requested quantity is bound.
# A count of the remaining group requires an explicit, exhaustive partition.
_PERCENT_OF = re.compile(r"%\s*of\b", re.I)
_SCALAR_PERCENT = re.compile(
    rf"(?:(?:what is|calculate|compute|evaluate|find|how much is)\s+)?"
    rf"(?P<p>{_NUMBER})\s*%\s*of\s*(?P<n>{_NUMBER})[.?]?"
)
_COUNT_PERCENT = re.compile(
    rf"(?P<p>{_NUMBER})\s*%\s*of\s+(?P<n>{_NUMBER})\s+"
    r"(?P<group>[a-z]+)\s+are\s+(?P<given>[a-z]+)\.\s+"
    r"(?:(?:all (?:the )?others|the rest|all remaining (?P=group)) are (?P<rest>[a-z]+)\.\s+)?"
    r"how many (?:(?P=group) )?are (?P<target>[a-z]+)\?"
)
# Do not infer that two distinct adjectives denote disjoint classes.
_EXCLUSIVE = {frozenset(pair) for pair in (
    ("running", "stopped"), ("open", "closed"), ("active", "inactive"),
    ("online", "offline"), ("occupied", "vacant"), ("enabled", "disabled"),
)}


@dataclass(frozen=True)
class _PercentageTask:
    rate: Fraction
    total: Fraction
    group: str = ""
    given: str = ""
    rest: str = ""
    target: str = ""

    @property
    def rule(self) -> str:
        if not self.group:
            return "percentage_of"
        return "percentage_count" if self.target == self.given else "percentage_remainder"

    def witness(self) -> str:
        if not self.group:
            return f"{self.rate}% of {self.total}"
        return json.dumps({
            "group": self.group, "total": str(self.total), "rate_pct": str(self.rate),
            "given": self.given, "all_others": self.rest or None, "target": self.target,
            "formula": "N*p/100" if self.target == self.given else "N-N*p/100",
        }, sort_keys=True, separators=(",", ":"))


def _literal(text: str) -> Fraction | None:
    if len(text) > 48 or not re.fullmatch(_NUMBER, text):
        return None
    value = Fraction(text.replace(",", ""))
    return value if _bounded(value) else None


def _percentage_task(question: str) -> _PercentageTask | None:
    text = _canonical(question).replace("−", "-")
    m = _SCALAR_PERCENT.fullmatch(text) or _COUNT_PERCENT.fullmatch(text)
    if not m:
        return None
    rate, total = _literal(m["p"]), _literal(m["n"])
    if rate is None or total is None:
        return None
    if m.re is _SCALAR_PERCENT:
        return _PercentageTask(rate, total)
    if not 0 <= rate <= 100 or total <= 0 or total.denominator != 1:
        return None
    if (total * rate / 100).denominator != 1:
        return None
    given, rest, target = m["given"], m["rest"] or "", m["target"]
    if given in {"not", "unknown", "unspecified", "missing"}:
        return None
    if rest and frozenset((given, rest)) not in _EXCLUSIVE:
        return None
    if target != given and (not rest or target != rest):
        return None
    return _PercentageTask(rate, total, m["group"], given, rest, target)


def _percentage_values(task: _PercentageTask, choices: tuple[str, ...]) -> list[Fraction] | None:
    values = []
    for choice in choices:
        text = re.sub(r"^[a-z]\s*[.)]\s*", "", _canonical(choice)).replace("−", "-")
        if task.group and text.endswith(" " + task.group):
            text = text.removesuffix(" " + task.group)
        value = _literal(text)
        if value is None:
            return None
        values.append(value)
    return values


def _percentage_of(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    task = _percentage_task(question)
    if task is None:
        return None
    part = task.total * task.rate / 100
    value = task.total - part if task.rule == "percentage_remainder" else part
    if not _bounded(value):
        return None
    values = _percentage_values(task, choices)
    if not values or values.count(value) != 1:
        return None
    return MMLUProof(values.index(value), task.rule, task.witness(), str(value),
                     _json_digest(question), _json_digest(choices))


def _verify_percentage(question: str, choices: tuple[str, ...], proof: MMLUProof) -> bool:
    # Rebind the target, then substitute each option into the original constraint.
    # This shares the grammar with the proposer and does not call the solver.
    if (not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26
            or not all(isinstance(c, str) for c in choices)
            or type(proof.index) is not int or not 0 <= proof.index < len(choices)
            or proof.input_sha256 != _json_digest(question)
            or proof.choices_sha256 != _json_digest(choices)):
        return False
    task = _percentage_task(question)
    if task is None or proof.rule != task.rule or proof.expression != task.witness():
        return False
    values = _percentage_values(task, choices)
    if values is None or str(values[proof.index]) != proof.value:
        return False
    hits = []
    for i, candidate in enumerate(values):
        observed = task.total - candidate if task.group and task.target == task.rest else candidate
        if 100 * observed == task.total * task.rate:
            hits.append(i)
    return hits == [proof.index]


def _word_sum_or_product(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    match = re.fullmatch(
        rf"\s*(?:(?:what is|compute|determine|find|calculate|evaluate)\s+)?(?:the\s+)?(?:sum|total|product)\s+of\s+({_NUMBER})\s+(?:and|,)?\s*({_NUMBER})\s*[?.]?\s*",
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
    match = re.fullmatch(
        rf"\s*(?:(?:what is|compute|determine|find|calculate|evaluate)\s+)?(?:the\s+)?(?P<stat>mean|average|median)\s+of\s+(?P<values>{_NUMBER}(?:\s*(?:,\s*and|,|and)\s*{_NUMBER})+)\s*[?.]?\s*",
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


def _poly_add(left: dict[int, Fraction], right: dict[int, Fraction], scale: int = 1) -> dict[int, Fraction] | None:
    result = left.copy()
    for degree, coefficient in right.items():
        value = result.get(degree, Fraction(0)) + scale * coefficient
        if not _bounded(value):
            return None
        if value:
            result[degree] = value
        else:
            result.pop(degree, None)
    return result if len(result) <= _MAX_POLY_TERMS else None


def _poly_multiply(left: dict[int, Fraction], right: dict[int, Fraction]) -> dict[int, Fraction] | None:
    result: dict[int, Fraction] = {}
    for left_degree, left_coefficient in left.items():
        for right_degree, right_coefficient in right.items():
            degree = left_degree + right_degree
            if degree > _MAX_POLY_DEGREE:
                return None
            value = result.get(degree, Fraction(0)) + left_coefficient * right_coefficient
            if not _bounded(value):
                return None
            if value:
                result[degree] = value
            else:
                result.pop(degree, None)
    return result if len(result) <= _MAX_POLY_TERMS else None


def _polynomial_from_ast(node: ast.AST) -> dict[int, Fraction] | None:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        try:
            value = Fraction(str(node.value))
        except (ValueError, ZeroDivisionError):
            return None
        return {0: value} if _bounded(value) else None
    if isinstance(node, ast.Name):
        return {1: Fraction(1)} if node.id == "x" else None
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _polynomial_from_ast(node.operand)
        if value is None:
            return None
        return value if isinstance(node.op, ast.UAdd) else {degree: -coefficient for degree, coefficient in value.items()}
    if not isinstance(node, ast.BinOp):
        return None
    left = _polynomial_from_ast(node.left)
    right = _polynomial_from_ast(node.right)
    if left is None or right is None:
        return None
    if isinstance(node.op, ast.Add):
        return _poly_add(left, right)
    if isinstance(node.op, ast.Sub):
        return _poly_add(left, right, -1)
    if isinstance(node.op, ast.Mult):
        return _poly_multiply(left, right)
    if isinstance(node.op, ast.Div):
        divisor = right.get(0)
        if divisor is None or len(right) != 1 or divisor == 0:
            return None
        result = {degree: coefficient / divisor for degree, coefficient in left.items()}
        return result if all(_bounded(value) for value in result.values()) else None
    if isinstance(node.op, ast.Pow):
        if (not isinstance(node.right, ast.Constant) or type(node.right.value) is not int
                or not 0 <= node.right.value <= 8):
            return None
        result = {0: Fraction(1)}
        for _ in range(node.right.value):
            multiplied = _poly_multiply(result, left)
            if multiplied is None:
                return None
            result = multiplied
        return result
    return None


def _parse_polynomial(expression: str) -> dict[int, Fraction] | None:
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 180:
        return None
    text = normalize("NFKC", expression)
    text = text.replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    text = re.sub(r"\\(?:left|right)\b", "", text)
    text = re.sub(r"\\(?:cdot|times)\b", "*", text)
    text = re.sub(r"\\div\b", "/", text)
    text = re.sub(r"\\(?:d?frac)\s*\{\s*(-?\d+)\s*\}\s*\{\s*(-?\d+)\s*\}", r"(\1/\2)", text)
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = re.sub(r"\bx([2-9])(?=\W|$)", r"x**\1", text, flags=re.IGNORECASE)
    text = re.sub(r"(?<=[0-9])\s*(?=x\b)", "*", text, flags=re.IGNORECASE)
    text = re.sub(r"(?<=x)\s*(?=\()", "*", text, flags=re.IGNORECASE)
    text = re.sub(r"(?<=\))\s*(?=[x(])", "*", text, flags=re.IGNORECASE)
    text = text.replace("X", "x").replace("^", "**").strip()
    if not re.fullmatch(r"[0-9x+*/^().\-\s]+", text):
        return None
    try:
        tree = ast.parse(text, mode="eval")
    except (SyntaxError, ValueError):
        return None
    if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
        return None
    return _polynomial_from_ast(tree.body)


def _read_brace_group(text: str, start: int) -> tuple[str, int] | None:
    if start >= len(text) or text[start] != "{":
        return None
    depth = 1
    index = start + 1
    while index < len(text):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:index], index + 1
        index += 1
    return None


def _rewrite_tex_math(expression: str) -> str | None:
    text = normalize("NFKC", expression).replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = re.sub(r"\\(?:left|right)\b", "", text)
    text = text.replace(r"\!", "")
    commands = {
        r"\arctan": "atan", r"\arcsin": "asin", r"\arccos": "acos",
        r"\sin": "sin", r"\cos": "cos", r"\tan": "tan",
        r"\exp": "exp", r"\ln": "log", r"\log": "log",
        r"\pi": "pi", r"\cdot": "*", r"\times": "*", r"\div": "/",
    }
    result: list[str] = []
    index = 0
    while index < len(text):
        if text.startswith(r"\dfrac", index) or text.startswith(r"\frac", index):
            index += 6 if text.startswith(r"\dfrac", index) else 5
            while index < len(text) and text[index].isspace():
                index += 1
            numerator = _read_brace_group(text, index)
            if numerator is None:
                return None
            index = numerator[1]
            while index < len(text) and text[index].isspace():
                index += 1
            denominator = _read_brace_group(text, index)
            if denominator is None:
                return None
            top = _rewrite_tex_math(numerator[0])
            bottom = _rewrite_tex_math(denominator[0])
            if top is None or bottom is None:
                return None
            result.append(f"(({top})/({bottom}))")
            index = denominator[1]
            continue
        if text.startswith(r"\sqrt", index):
            index += len(r"\sqrt")
            while index < len(text) and text[index].isspace():
                index += 1
            group = _read_brace_group(text, index)
            if group is None:
                return None
            radicand = _rewrite_tex_math(group[0])
            if radicand is None:
                return None
            result.append(f"sqrt({radicand})")
            index = group[1]
            continue
        if text.startswith(r"\mathrm", index):
            index += len(r"\mathrm")
            while index < len(text) and text[index].isspace():
                index += 1
            group = _read_brace_group(text, index)
            if group is None:
                return None
            inner = _rewrite_tex_math(group[0])
            if inner is None:
                return None
            result.append(inner)
            index = group[1]
            continue
        if text[index] == "\\":
            command = next((name for name in sorted(commands, key=len, reverse=True) if text.startswith(name, index)), None)
            if command is None:
                return None
            result.append(commands[command])
            index += len(command)
            continue
        if text[index] == "^":
            index += 1
            if index < len(text) and text[index] == "{":
                group = _read_brace_group(text, index)
                if group is None:
                    return None
                exponent = _rewrite_tex_math(group[0])
                if exponent is None:
                    return None
                result.append(f"**({exponent})")
                index = group[1]
            else:
                result.append("**")
            continue
        if text[index] == "_":
            return None
        result.append(text[index])
        index += 1

    rewritten = "".join(result)
    function_call = r"(?:exp|sin|cos|tan|atan|asin|acos|sqrt|log)\s*\("
    rewritten = re.sub(r"(?<=[0-9])\s*(?=x\b)", "*", rewritten, flags=re.IGNORECASE)
    rewritten = re.sub(r"(?<=[0-9])\s*(?=\()", "*", rewritten)
    rewritten = re.sub(r"(?<=[0-9])\s*(?=e\s*\*\*)", "*", rewritten)
    rewritten = re.sub(rf"(?<=[0-9])\s*(?={function_call})", "*", rewritten, flags=re.IGNORECASE)
    rewritten = re.sub(rf"(?<=[x)])\s*(?=(?:x\b|e\b|\(|{function_call}))", "*", rewritten, flags=re.IGNORECASE)
    return rewritten.strip()


def _dual_expression(node: ast.AST, x_value: float) -> tuple[float, float] | None:
    try:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = float(node.value)
            return (value, 0.0) if math.isfinite(value) and abs(value) <= _MAX_NUMERATOR else None
        if isinstance(node, ast.Name):
            if node.id == "x":
                return x_value, 1.0
            if node.id == "e":
                return math.e, 0.0
            if node.id == "pi":
                return math.pi, 0.0
            return None
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = _dual_expression(node.operand, x_value)
            if value is None:
                return None
            sign = 1.0 if isinstance(node.op, ast.UAdd) else -1.0
            return sign * value[0], sign * value[1]
        if isinstance(node, ast.BinOp):
            left = _dual_expression(node.left, x_value)
            right = _dual_expression(node.right, x_value)
            if left is None or right is None:
                return None
            a, da = left
            b, db = right
            if isinstance(node.op, ast.Add):
                value = a + b, da + db
            elif isinstance(node.op, ast.Sub):
                value = a - b, da - db
            elif isinstance(node.op, ast.Mult):
                value = a * b, da * b + a * db
            elif isinstance(node.op, ast.Div):
                if b == 0:
                    return None
                value = a / b, (da * b - a * db) / (b * b)
            elif isinstance(node.op, ast.Pow):
                if a == 0 and db == 0 and b > 0 and b.is_integer():
                    powered = a**int(b)
                    derivative = 0.0 if b == 0 or b > 1 else da if b == 1 else 0.0
                    value = powered, derivative
                elif a < 0 and db == 0 and b.is_integer():
                    powered = a**int(b)
                    value = powered, b * (a ** (b - 1)) * da
                elif a > 0:
                    powered = a**b
                    value = powered, powered * (db * math.log(a) + b * da / a)
                else:
                    return None
            else:
                return None
            return value if all(math.isfinite(item) and abs(item) <= _MAX_NUMERATOR for item in value) else None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords and len(node.args) == 1:
            argument = _dual_expression(node.args[0], x_value)
            if argument is None:
                return None
            x, dx = argument
            if node.func.id == "exp":
                result = math.exp(x)
                value = result, result * dx
            elif node.func.id == "sin":
                value = math.sin(x), math.cos(x) * dx
            elif node.func.id == "cos":
                value = math.cos(x), -math.sin(x) * dx
            elif node.func.id == "tan":
                result = math.tan(x)
                value = result, (1.0 + result * result) * dx
            elif node.func.id == "atan":
                value = math.atan(x), dx / (1.0 + x * x)
            elif node.func.id == "asin":
                if abs(x) >= 1:
                    return None
                value = math.asin(x), dx / math.sqrt(1.0 - x * x)
            elif node.func.id == "acos":
                if abs(x) >= 1:
                    return None
                value = math.acos(x), -dx / math.sqrt(1.0 - x * x)
            elif node.func.id == "sqrt":
                if x <= 0:
                    return None
                result = math.sqrt(x)
                value = result, dx / (2.0 * result)
            elif node.func.id == "log":
                if x <= 0:
                    return None
                value = math.log(x), dx / x
            else:
                return None
            return value if all(math.isfinite(item) and abs(item) <= _MAX_NUMERATOR for item in value) else None
    except (ArithmeticError, OverflowError, ValueError):
        return None
    return None


def _top_level_formula(text: str) -> str:
    depth = {"(": 0, "{": 0, "[": 0}
    closing = {")": "(", "}": "{", "]": "["}
    clause = re.compile(r"\s*(?:what(?:'s|\s+is)|find|compute|evaluate|determine|calculate|where|at|such\s+that)\b", re.IGNORECASE)
    for index, character in enumerate(text):
        if character in depth:
            depth[character] += 1
        elif character in closing:
            depth[closing[character]] = max(0, depth[closing[character]] - 1)
        elif not any(depth.values()):
            if character in ";?\n":
                return text[:index]
            if character == "," and re.match(r"\s*\d{3}(?:\D|$)", text[index + 1:]) is None:
                return text[:index]
            if character == "." and re.match(r"\d", text[index + 1:index + 2]) is None:
                if re.match(r"\s+[A-Za-z]", text[index + 1:]):
                    return text[:index]
            if clause.match(text[index:]):
                return text[:index]
    return text


def _numeric_derivative_at_point(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question) or not re.search(
        r"\b(?:derivative|differentiate|differentiation)\b|\\frac\s*\{\s*\\partial|\bd\s*/\s*d\s*x\b",
        question,
        re.IGNORECASE,
    ):
        return None
    normalized = normalize("NFKC", question)
    assignments = list(re.finditer(r"\b(?P<name>[A-WY-Za-wy-z])\s*(?:\(\s*x\s*\))?\s*=", normalized))
    if len(assignments) != 1:
        return None
    point_matches = list(re.finditer(r"\bat\s*\$?\s*x\s*=\s*(?P<point>[+\-]?\d+(?:,\d{3})*(?:\.\d+)?)", normalized, re.IGNORECASE))
    if len(point_matches) != 1:
        return None
    point = _eval_numeric_expression(point_matches[0].group("point"))
    if point is None:
        return None
    raw_formula = _top_level_formula(normalized[assignments[0].end():]).strip().strip(" .:$\t\r\n")
    formula = _rewrite_tex_math(raw_formula)
    if formula is None or not formula or len(formula) > 180:
        return None
    try:
        tree = ast.parse(formula, mode="eval")
    except (SyntaxError, ValueError):
        return None
    if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
        return None
    derivative = _dual_expression(tree.body, float(point))
    if derivative is None:
        return None
    value = derivative[1]

    candidates: list[tuple[float, float, str]] = []
    units: set[str] = set()
    decimal_choice = re.compile(rf"^\s*(?P<number>{_NUMBER})\s*(?P<unit>.*?)\s*$")
    for choice in choices:
        text = normalize("NFKC", choice).strip()
        text = re.sub(r"^[A-Z]\s*[.)]\s*", "", text, flags=re.IGNORECASE)
        match = decimal_choice.fullmatch(text)
        if match is None:
            return None
        number_text = match.group("number")
        parsed = _eval_numeric_expression(number_text)
        if parsed is None:
            return None
        number_plain = number_text.replace(",", "")
        places = len(number_plain.partition(".")[2]) if "." in number_plain else 0
        tolerance = 0.5 * 10.0 ** (-places)
        unit = " ".join(match.group("unit").casefold().split())
        units.add(unit)
        candidates.append((float(parsed), tolerance, unit))
    if len(units) != 1:
        return None
    hits = []
    for index, (candidate, tolerance, _unit) in enumerate(candidates):
        rounding_margin = 8.0 * max(math.ulp(value), math.ulp(candidate))
        if rounding_margin >= tolerance:
            continue
        if abs(value - candidate) <= tolerance - rounding_margin:
            hits.append(index)
    if len(hits) != 1:
        return None
    proof = MMLUProof(
        index=hits[0],
        rule="numeric_derivative_at_point",
        expression=f"d/dx ({formula}) at x={point}",
        value=format(value, ".15g"),
        input_sha256=_json_digest(question),
        choices_sha256=_json_digest(choices),
    )
    return proof


def _format_fraction(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _format_polynomial(value: dict[int, Fraction]) -> str:
    terms = []
    for degree in sorted(value, reverse=True):
        coefficient = value[degree]
        if not coefficient:
            continue
        magnitude = abs(coefficient)
        if degree == 0:
            body = _format_fraction(magnitude)
        else:
            variable = "x" if degree == 1 else f"x**{degree}"
            body = variable if magnitude == 1 else f"{_format_fraction(magnitude)}*{variable}"
        sign = "-" if coefficient < 0 else "+"
        terms.append((sign, body))
    if not terms:
        return "0"
    sign, first = terms[0]
    result = ("-" if sign == "-" else "") + first
    for sign, body in terms[1:]:
        result += f" {sign} {body}"
    return result


def _trim_math_tail(text: str) -> str:
    text = re.split(
        r"\b(?:with\s+respect\s+to|where|such\s+that|at\s+x\s*=|for\s+x\b|and\s+evaluate)\b",
        text,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    text = re.sub(r"^\s*(?:f|g|h)\s*\(\s*x\s*\)\s*=\s*", "", text, flags=re.IGNORECASE)
    return text.strip().strip(" \t\r\n,;:.$")


def _question_polynomial(question: str, operation: str) -> dict[int, Fraction] | None:
    normalized = normalize("NFKC", question)
    cues = {
        "derivative": r"\b(?:differentiate|derivative\s+of|derivative\s+for)\b|\b(?:f|g|h)\s*['′]\s*\(\s*x",
        "integral": r"\b(?:integrate|integral\s+of|antiderivative\s+of)\b",
        "simplify": r"\b(?:simplify|expand|factor)\b",
    }
    cue = re.search(cues[operation], normalized, re.IGNORECASE)
    if cue is None:
        return None

    assignment_pattern = re.compile(
        r"\b(?:f|g|h)\s*\(\s*x\s*\)\s*=\s*(?P<expression>[^?;\n]+)", re.IGNORECASE
    )
    assignment_before = assignment_pattern.search(normalized[:cue.start()])
    if assignment_before is not None:
        raw = re.split(
            r"(?<=[0-9x)])\.\s+|;\s+|,\s*(?=(?:and|then|what|find|compute|determine|the\s+derivative)\b)",
            assignment_before.group("expression"),
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0]
        return _parse_polynomial(_trim_math_tail(raw))

    assignment = re.search(r"\b(?:f|g|h)\s*\(\s*x\s*\)\s*=\s*", normalized[cue.start():], re.IGNORECASE)
    if assignment is not None:
        raw = normalized[cue.start() + assignment.end():]
    else:
        raw = normalized[cue.end():]
        raw = re.sub(r"^\s+(?:the\s+)?(?:function|expression)\s+", "", raw, flags=re.IGNORECASE)
    expression = _trim_math_tail(raw)
    return _parse_polynomial(expression)


def _polynomial_choices(choices: tuple[str, ...], ignore_constant: bool = False) -> list[dict[int, Fraction]] | None:
    parsed = []
    for choice in choices:
        text = normalize("NFKC", choice).strip()
        text = re.sub(r"^[A-Z]\s*[.)]\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"^\s*(?:(?:f|g|h)\s*\(\s*x\s*\)|dy\s*/\s*dx)\s*=\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*[+-]\s*(?:C|constant)\s*$", "", text, flags=re.IGNORECASE)
        value = _parse_polynomial(text)
        if value is None:
            return None
        if ignore_constant:
            value.pop(0, None)
        parsed.append(value)
    return parsed


def _proof_for_polynomial(
    question: str,
    choices: tuple[str, ...],
    expected: dict[int, Fraction],
    rule: str,
    expression: str,
    *,
    ignore_constant: bool = False,
) -> MMLUProof | None:
    candidates = _polynomial_choices(choices, ignore_constant=ignore_constant)
    if candidates is None:
        return None
    target = expected.copy()
    if ignore_constant:
        target.pop(0, None)
    hits = [index for index, candidate in enumerate(candidates) if candidate == target]
    if len(hits) != 1:
        return None
    return MMLUProof(
        index=hits[0],
        rule=rule,
        expression=expression,
        value=_format_polynomial(expected),
        input_sha256=_json_digest(question),
        choices_sha256=_json_digest(choices),
    )


def _symbolic_derivative(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    source = _question_polynomial(question, "derivative")
    if source is None:
        return None
    result = {degree - 1: coefficient * degree for degree, coefficient in source.items() if degree > 0}
    if not all(_bounded(value) for value in result.values()):
        return None
    return _proof_for_polynomial(question, choices, result, "polynomial_derivative", _format_polynomial(source))


def _symbolic_integral(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question) or re.search(r"\bdefinite\b|\bfrom\b.+\bto\b", question, re.IGNORECASE):
        return None
    source = _question_polynomial(question, "integral")
    if source is None:
        return None
    result = {degree + 1: coefficient / (degree + 1) for degree, coefficient in source.items()}
    if not all(degree <= _MAX_POLY_DEGREE and _bounded(value) for degree, value in result.items()):
        return None
    return _proof_for_polynomial(
        question, choices, result, "polynomial_antiderivative", _format_polynomial(source), ignore_constant=True
    )


def _symbolic_simplification(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    source = _question_polynomial(question, "simplify")
    if source is None:
        return None
    return _proof_for_polynomial(question, choices, source, "polynomial_simplification", _format_polynomial(source))


def _linear_equation(question: str, choices: tuple[str, ...]) -> MMLUProof | None:
    if _NEGATIVE_PROMPT.search(question):
        return None
    # An evaluation point x = a in a question asking for another quantity
    # is not an equation whose solution is the requested answer.
    prompt = re.fullmatch(
        r"(?:solve(?:\s+(?:the\s+)?(?:linear\s+)?equation)?(?:\s+for\s+x)?|"
        r"(?:find|determine|what\s+is)\s+(?:the\s+value\s+of\s+)?x(?:\s+(?:if|when|in))?)"
        r"\s*[:]?\s*([0-9x+*/^().\-\s]{1,80})=([0-9x+*/^().\-\s]{1,80})"
        r"(?:\s+for\s+x)?[?]?",
        normalize("NFKC", question).strip().replace("−", "-").removesuffix("."),
        re.I,
    )
    if not prompt:
        return None
    raw = f"{prompt[1]}={prompt[2]}"
    left, right = _parse_polynomial(prompt[1]), _parse_polynomial(prompt[2])
    if left is None or right is None:
        return None
    difference = _poly_add(left, right, -1)
    if difference is None or any(degree > 1 for degree in difference):
        return None
    coefficient = difference.get(1, Fraction(0))
    if coefficient == 0:
        return None
    value = -difference.get(0, Fraction(0)) / coefficient
    if not _bounded(value):
        return None
    return _proof_for_value(question, choices, value, "linear_equation", raw.replace(" ", ""))


def _dimensional_choices(question, choices):
    """Only the geometry parser handles squared and cubed unit suffixes.

    A scalar exponent or subscript must never reach a parser using NFKC.
    Keep the original strings in both the geometry call and the proof.
    """
    if _UNSUPPORTED_DIGITS.search(question):
        return False
    units = set()
    for choice in choices:
        m = re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?\s*(.+)", choice.strip())
        if not m:
            return False
        unit = m[1]
        tex = re.fullmatch(r"\$\\mathrm\{([a-z]+\^[23])\}\$", unit)
        unit = tex[1] if tex else unit.replace("²", "^2").replace("³", "^3")
        if not re.fullmatch(r"(?:mm|cm|m|km|in|ft|yd)\^[23]", unit):
            return False
        units.add(unit)
    return len(units) == 1


def find_proof(question: str, choices: tuple[str, ...] | list[str]) -> MMLUProof | None:
    """Return a sealed proof only when one calculation uniquely matches a choice."""
    if not isinstance(question, str) or not question.strip():
        return None
    if not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26:
        return None
    normalized_choices = tuple(choices)
    if any(not isinstance(choice, str) or not choice.strip() for choice in normalized_choices):
        return None
    if len(set(normalized_choices)) < 2 or len(question) > 20000 or any(len(c) > 4096 for c in choices):
        return None
    if any(_UNSUPPORTED_DIGITS.search(text) for text in (question, *normalized_choices)):
        if not _dimensional_choices(question, normalized_choices):
            return None
        match = infer_geometry(question, normalized_choices)
        if match is None or type(match[0]) is not int or not 0 <= match[0] < len(normalized_choices):
            return None
        return MMLUProof(*match, _json_digest(question), _json_digest(normalized_choices))
    # Domain modules bind the whole task before arithmetic can see subexpressions.
    derived = []
    for infer in (infer_logic, infer_graph, infer_counting, infer_stats, infer_probability, infer_interest,
                  infer_language, infer_mechanics, infer_applied, infer_discrete, infer_physics, infer_circuits,
                  infer_economics, infer_thermal, infer_optics, infer_commerce, infer_numeric, infer_markets, infer_geometry,
                  infer_series, infer_sampling, infer_linear,
                  infer_accounting, infer_atoms, infer_design, infer_discourse, infer_electrical, infer_motion,
                  infer_thermofluid, infer_waves, infer_finance, infer_emfield, infer_computing, infer_number_theory, infer_ode, infer_solution, infer_laplace, infer_electronics, infer_radix, infer_random_variables, infer_polynomial_roots, infer_molecular, infer_decay, infer_information, infer_microeconomics, infer_population_genetics, infer_phase_equilibrium, infer_work, infer_laplace_extended, infer_monochromatic, infer_quantum_spin, infer_stoichiometric, infer_cashflows, infer_ode_model):
        match = infer(question, normalized_choices)
        if match is not None:
            index, rule, expression, value = match
            if type(index) is not int or not 0 <= index < len(normalized_choices):
                return None
            derived.append(MMLUProof(index, rule, expression, value,
                                     _json_digest(question), _json_digest(normalized_choices)))
    # A further distribution model is evaluated only when existing domain
    # witnesses have not already established a result. Their legacy numerical
    # representations are preserved rather than conflating rounded floats.
    if not derived:
        match = infer_distribution_model(question, normalized_choices)
        if match is not None:
            derived.append(MMLUProof(*match, _json_digest(question), _json_digest(normalized_choices)))
    if not derived:
        match = infer_integral_geometry(question, normalized_choices)
        if match is not None:
            derived.append(MMLUProof(*match, _json_digest(question), _json_digest(normalized_choices)))
    if derived:
        if len({(p.index, p.value) for p in derived}) != 1:
            return None
        primary = derived[0]
    elif _PERCENT_OF.search(_canonical(question)):
        # A percentage occurring in a larger problem can be intermediate.
        percent_proof = _percentage_of(question, normalized_choices)
        if percent_proof is not None:
            return percent_proof
        model = infer_expanded_registry(question, normalized_choices, numeric_only=True)
        return MMLUProof(*model, _json_digest(question), _json_digest(normalized_choices)) if model is not None else None
    else:
        solvers = (
            _explicit_expression, _word_sum_or_product, _mean_or_median,
            _symbolic_derivative, _numeric_derivative_at_point,
            _symbolic_integral, _symbolic_simplification, _linear_equation,
        )
        proofs = [p for solver in solvers if (p := solver(question, normalized_choices)) is not None]
        if len({(p.index, p.value) for p in proofs}) > 1:
            return None
        primary = proofs[0] if proofs else None
    # Exact algebra can rediscover an older result using a different
    # representation (e.g. a coefficient tuple). Preserve the first proof
    # when both derivations identify the same candidate.
    alternate = infer_algebra(question, normalized_choices)
    if alternate is None:
        alternate = infer_rate_ledger(question, normalized_choices)
    if alternate is None:
        if primary is not None:
            return primary
        # General symbolic equality and calculus on exact expression trees.
        # It cannot override any already established domain observation.
        match = infer_symbolic_calculus(question, normalized_choices)
        if match is None:
            # New models only enter genuinely unproved inputs. Competing
            # established witnesses above still cause suspension.
            observations = [p for solver in (infer_system_metrics, infer_finite_models)
                            if (p := solver(question, normalized_choices)) is not None]
            # Do not alter any old positive proof or an old model conflict.
            if not observations:
                observations = [p for solver in (infer_numerical_methods, infer_process_models)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_portfolio_models, infer_inferential_models,
                                                 infer_os_algorithms, infer_operational_models)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_optimization, infer_constraint_models,
                                                 infer_computer_architecture)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_statement_models, infer_macro_equilibrium,
                                                 infer_epidemiology_models, infer_decision_models,
                                                 infer_quantified_reasoning)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_ordered_constraints, infer_set_population)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_condition_entailment, infer_causal_graph, infer_policy_rules, infer_research_designs, infer_workflow_capacity)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_definition_scope, infer_argument_forms, infer_bias_mechanisms, infer_stratified_comparisons)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_social_choice, infer_regression_effects, infer_structural_counterfactual, infer_linguistic_mechanisms, infer_market_structure, infer_normative_reasoning)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                observations = [p for solver in (infer_coalition_power, infer_epistemic_models, infer_stable_matching, infer_cognitive_mechanisms)
                                if (p := solver(question, normalized_choices)) is not None]
            if not observations:
                expanded = infer_expanded_registry(question, normalized_choices)
                observations = [expanded] if expanded is not None else []
            if len(observations) != 1:
                return None
            match = observations[0]
        return MMLUProof(*match, _json_digest(question), _json_digest(normalized_choices))
    index, rule, expression, value = alternate
    if type(index) is not int or not 0 <= index < len(normalized_choices):
        return None
    if primary is not None:
        return primary if primary.index == index else None
    return MMLUProof(index, rule, expression, value,
                     _json_digest(question), _json_digest(normalized_choices))


def verify_proof(question: str, choices: tuple[str, ...] | list[str], proof: MMLUProof) -> bool:
    """Recompute the proposal against the exact input and ordered choice tuple."""
    if (not isinstance(proof, MMLUProof) or proof.version != VERSION
            or type(proof.index) is not int or not isinstance(question, str)
            or not isinstance(choices, (list, tuple))
            or not isinstance(proof.rule, str) or any(not isinstance(t, str) for t in choices)):
        return False
    if any(_UNSUPPORTED_DIGITS.search(t) for t in (question, *choices)) and (
            not proof.rule.startswith("geometry_") or not _dimensional_choices(question, choices)):
        return False
    if proof.rule.startswith("percentage_") and _PERCENT_OF.search(_canonical(question)):
        return _verify_percentage(question, choices, proof)
    recomputed = find_proof(question, choices)
    if recomputed is None or proof != recomputed:
        return False
    reverse = find_proof(question, tuple(reversed(choices)))
    return (reverse is not None and reverse.index == len(choices) - 1 - proof.index
            and (reverse.rule, reverse.value) == (proof.rule, proof.value))


def proof_digest(proof: MMLUProof) -> str:
    return _json_digest(asdict(proof))


__all__ = ["MMLUProof", "VERSION", "find_proof", "proof_digest", "verify_proof"]
