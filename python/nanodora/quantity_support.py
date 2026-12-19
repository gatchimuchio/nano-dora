# SPDX-License-Identifier: Apache-2.0
"""Bind a core-issued arithmetic observation to exact numeric relations.

Only closed, explicitly written scalar expressions are supported here.
The executor never receives candidates. The relation evaluates each candidate
independently; the existing MINIDORA model and HDS decide the terminal.
"""
import ast
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import math
import re

from minidora.コア.値 import 署名
from minidora.模型 import 関係寄与

# Restrict this adapter to closed arithmetic, not word-problem expressions
# whose lowering can omit conditions, units or requested quantities.
_EXPRESSION = re.compile(r"(?:calculate|compute|evaluate|what is)\s+([0-9.()+*/\- ×÷]+)\s*[?.!]?\s*", re.I)
_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:/[+-]?\d+(?:\.\d*)?)?")


def _number(text):
    s = str(text).strip()
    if not _NUMBER.fullmatch(s) or len(s) > 100:
        return None
    try:
        if "/" in s:
            a, b = s.split("/")
            return Fraction(Decimal(a)) / Fraction(Decimal(b))
        return Fraction(Decimal(s))
    except (InvalidOperation, ValueError, ZeroDivisionError, OverflowError):
        return None


def _exact_expression(question):
    match = _EXPRESSION.fullmatch(question)
    if match is None:
        return None
    expression = match[1].strip().replace("×", "*").replace("÷", "/")
    if len(expression) > 160:
        return None
    try:
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 48:
            return None
        def evaluate(node):
            if isinstance(node, ast.Constant) and type(node.value) in {int, float}:
                value = _number(ast.get_source_segment(expression, node))
                if value is None:
                    raise ValueError("non-numeric literal")
            elif isinstance(node, ast.UnaryOp) and type(node.op) in {ast.UAdd, ast.USub}:
                value = evaluate(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
            elif isinstance(node, ast.BinOp) and type(node.op) in {ast.Add, ast.Sub, ast.Mult, ast.Div}:
                a, b = evaluate(node.left), evaluate(node.right)
                if isinstance(node.op, ast.Add):
                    value = a + b
                elif isinstance(node.op, ast.Sub):
                    value = a - b
                elif isinstance(node.op, ast.Mult):
                    value = a * b
                else:
                    value = a / b
            else:
                raise ValueError("unsupported operation")
            if max(value.numerator.bit_length(), value.denominator.bit_length()) > 256:
                raise ValueError("arithmetic boundary")
            return value
        return evaluate(tree.body)
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
        return None


class 観測演算器:
    """Capture only actual HDS-executed results, not independently solved items."""
    def __init__(self, executor):
        self.executor = executor
        self.observed = {}

    def 計算実行(self, ir, state):
        initial = dict(state)
        result = self.executor.計算実行(ir, state)
        key = "compute:" + 署名((ir.名称, ir.版, initial, result.出力))
        self.observed[key] = result.出力
        return result


class 数量等価作用:
    名称 = "参照関係寄与:数量等価"

    def __init__(self, executor, plan, question, candidate_contract):
        self.executor = executor
        self.plan = plan
        self.question = question
        self.candidate_contract = candidate_contract

    def 評価群(self, context, candidates):
        if context.現在.表層 != self.question or not self.executor.observed:
            return {}
        expected = _exact_expression(self.question)
        if expected is None:
            return {}
        if self.plan is None or self.plan.参照必須 or self.plan.計算IR.名称 != "算術":
            return {}
        if self.candidate_contract.状態 != "実行可能":
            return {}
        # Only compare fully numerical, dimensionless choices. Equal values
        # appearing twice are not evidence of a unique solution.
        parsed = [(cid, _number(c.表層)) for cid, c in candidates]
        if any(v is None for _, v in parsed):
            return {}
        trusted = []
        for ref in context.参照状態:
            if ref.証拠利用可 and ref.識別子 in self.executor.observed:
                value = _number(self.executor.observed[ref.識別子])
                expected_id = "compute:" + 署名((self.plan.計算IR.名称, self.plan.計算IR.版,
                                                self.plan.初期状態, self.executor.observed[ref.識別子]))
                # Compare the actual floating ABI result to the correctly
                # rounded exact rational. No relative tolerances permit a
                # different computed value. Choice equivalence remains exact.
                raw = self.executor.observed[ref.識別子]
                rounded = type(raw) is float and math.isfinite(raw) and raw == float(expected)
                if (value == expected or rounded) and ref.識別子 == expected_id:
                    trusted.append((ref.識別子, expected))
        if len(trusted) != 1 or sum(candidate == trusted[0][1] for _, candidate in parsed) != 1:
            return {}
        identifier, value = trusted[0]
        return {cid: 関係寄与(self.名称, 1, (identifier, f"exact:{value}"))
                for cid, candidate in parsed if candidate == value}
