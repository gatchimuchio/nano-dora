# SPDX-License-Identifier: Apache-2.0
"""Bounded MMLU-Pro propositional proofs, independent of labels and other datasets.

Accept a formal task, parse the entire formula block and check every valuation.
In this grammar upper-case letters (including F and T) are propositional atoms.
A counterexample must satisfy *all* premises and falsify the conclusion.
Competing correct paraphrases, unparsed alternatives and missing evidence return
None. Admission, input binding and fallback are the caller's responsibility.
"""
from __future__ import annotations

from itertools import permutations
import re


_FLAGS = re.IGNORECASE | re.ASCII
_TABLE = r"(?:an? )?(?:complete |indirect |direct )?truth tables?"
_METHOD = (
    rf"(?:(?:construct|make|build) {_TABLE} for the following "
    rf"(?:arguments?|pairs? of propositions|statements?|propositions?)\. "
    rf"(?:then,? )?(?:using (?:the )?{_TABLE},? )?|use {_TABLE} to )?"
)
_TASK = _METHOD + r"(?:determine|decide|check) whether (?:the |each )?(?:following )?"
_VALIDITY = re.compile(
    _TASK + r"argument is valid(?: or invalid)?[.?:]?"
    r"(?: if the argument is invalid,? (?:choose|select|give|provide) "
    r"(?:(?:an|the) option (?:which|that) presents )?a counterexample\.?"
    r"(?: \(there may be other counterexamples(?: as well)?\.\))?)?", _FLAGS)
_CONSISTENCY = re.compile(
    _TASK + r"set of (?:propositions|statements) is consistent(?: or inconsistent)?[.?:]?"
    r"(?: if the set is consistent,? (?:choose|select|give|provide) "
    r"(?:(?:an|the) option with )?a consistent valuation\.?"
    r"(?: \(there may be other consistent valuations(?: as well)?\.\))?)?", _FLAGS)
_PAIR = re.compile(
    _TASK + r"(?:statements|propositions|formulas) are logically equivalent or contradictory\."
    r" if neither,? determine whether they are consistent or inconsistent[.?:]?"
    r"(?: justify your answers?\.)?", _FLAGS)
_SINGLE = re.compile(
    _TASK + r"(?:statement|proposition|formula) is (?:a )?tautology, (?:a )?contradiction,? "
    r"or (?:a contingency|contingent)[.?:]?", _FLAGS)
_IMMEDIATE = re.compile(
    r"which of the following (?:statements|propositions|formulas) is an? "
    r"(?:immediate \(one-step\)|immediate|one-step) consequence (?:in PL )?"
    r"of the (?:given|following) premises[?:]?", _FLAGS)
_OPS = str.maketrans({"~": "¬", "∼": "¬", "·": "∧", "•": "∧", "&": "∧",
                      "⊃": "→", "≡": "↔", "⇒": "→", "⇔": "↔"})
_CLOSE = {"(": ")", "[": "]", "{": "}"}


def _parse(text: str):
    """Require explicit grouping for mixed connectives and nested implications."""
    tokens = "".join(text.split()).replace("<->", "↔").replace("->", "→").translate(_OPS)
    if not 1 <= len(tokens) <= 128:
        raise ValueError("formula size")
    position = 0

    def atom():
        nonlocal position
        tok = tokens[position]
        position += 1
        if "A" <= tok <= "Z":
            return tok
        if tok == "¬":
            return tok, atom()
        if tok in _CLOSE:
            sub = expression()
            if tokens[position] != _CLOSE[tok]:
                raise ValueError("unbalanced grouping")
            position += 1
            return sub
        raise ValueError("unrecognized atom")

    def expression():
        nonlocal position
        tree, previous = atom(), None
        while position < len(tokens) and tokens[position] not in ")]}":
            op = tokens[position]
            if op not in "∧∨→↔" or (previous and (op != previous or op not in "∧∨")):
                raise ValueError("ambiguous connective")
            position += 1
            tree, previous = (op, tree, atom()), op
        return tree

    tree = expression()
    if position != len(tokens):
        raise ValueError("trailing symbol")
    return tree


def _evaluate(node, columns, mask):
    if isinstance(node, str):
        return columns[node]
    op = node[0]
    left = _evaluate(node[1], columns, mask)
    if op == "¬":
        return mask ^ left
    right = _evaluate(node[2], columns, mask)
    if op == "∧":
        return left & right
    if op == "∨":
        return left | right
    if op == "→":
        return (mask ^ left) | right
    return mask ^ (left ^ right)


def _one_step(premises, target):
    """Recognise a direct application, never close the premises under iteration."""
    for x, y in permutations(premises, 2):
        if isinstance(x, str) or len(x) != 3:
            continue
        op, a, b = x
        if op == "→":
            if y == a and target == b:
                return "modus_ponens"
            if y == ("¬", b) and target == ("¬", a):
                return "modus_tollens"
            if not isinstance(y, str) and y[:2] == ("→", b) and target == ("→", a, y[2]):
                return "hypothetical_syllogism"
        if op == "∨" and ((y == ("¬", a) and target == b) or (y == ("¬", b) and target == a)):
            return "disjunctive_syllogism"
    return None


# A conjunction of complete clauses. Reject missing, unknown or repeated atoms.
_SEPARATOR = r"(?:, (?:and )?| and )"
_GROUP = re.compile(
    rf"(?:both )?([A-Z](?:{_SEPARATOR}[A-Z])*) (?:is|are) (?:both |all )?(true|false)\b")
_NEXT = re.compile(_SEPARATOR)


def _witness(text, variables):
    if text in ("all are true", "all are false"):
        return (1 << len(variables)) - 1 if text.endswith("true") else 0
    pos, assignment = 0, {}
    while True:
        group = _GROUP.match(text, pos)
        if not group:
            raise ValueError("unparsed valuation")
        for name in re.findall("[A-Z]", group[1]):
            if name in assignment or name not in variables:
                raise ValueError("repeated or unknown atom")
            assignment[name] = group[2] == "true"
        if group.end() == len(text):
            break
        separator = _NEXT.match(text, group.end())
        if not separator:
            raise ValueError("extra conditions")
        pos = separator.end()
    if len(assignment) != len(variables):
        raise ValueError("partial valuation")
    return sum(int(assignment[name]) << j for j, name in enumerate(variables))


def _assignment_claim(text, variables, solutions, argument, required):
    """Return a verified claim, including its valuation when one was requested."""
    positive, negative, cue = (("Invalid", "Valid", "Counterexample") if argument else
                               ("Consistent", "Inconsistent", "Consistent valuation"))
    headline = re.match(r"([a-zA-Z]+)(?=$|[.,])", text)
    if not headline or headline[1].lower() not in {positive.lower(), negative.lower()}:
        raise ValueError("unrecognized answer")
    if bool(solutions) != (headline[1].lower() == positive.lower()):
        return None
    if not solutions:
        if text.lower() == negative.lower() or (argument and re.fullmatch(
                r"valid\. (?:no (?:possible )?counterexamples?(?: exists?)?|there are no counterexamples)",
                text, _FLAGS)):
            return negative.lower()
        raise ValueError("unverified extra statement")
    if not required and text.lower() == positive.lower():
        return positive.lower()
    match = re.fullmatch(rf"{positive}\. {cue} when (.+)", text, _FLAGS)
    if match is None:
        raise ValueError("no complete witness")
    row = _witness(match[1], variables)
    if not ((solutions >> row) & 1):
        return None
    values = ",".join(f"{name}={(row >> j) & 1}" for j, name in enumerate(variables))
    return f"{positive.lower()}[{values}]"


def _pair_claim(text, facts):
    text = text.lower()
    if text.startswith("neither "):
        denied, _, asserted = text[8:].partition(", but ")
        terms = re.split(r",? nor |, ", denied)
        if len(terms) < 2 or any(term not in facts for term in terms) or (asserted and asserted not in facts):
            raise ValueError("unknown relation")
        return not any(facts[term] for term in terms) and (not asserted or facts[asserted])
    return all(facts[term] for term in text.removeprefix("both ").split(" and "))


def _solve(header, lines, choices):
    if _VALIDITY.fullmatch(header):
        task = "validity"
        before, after = "\n".join(lines).split("/")
        formulas = [s for s in before.splitlines() if s.strip()] + [after.strip()]
        if len(formulas) < 2:
            return None
    elif _CONSISTENCY.fullmatch(header):
        task, formulas = "consistency", lines
    elif _PAIR.fullmatch(header):
        task = "pair"
        formulas = re.split(r"\s+and\s+", " ".join(lines), flags=_FLAGS)
        if len(formulas) != 2:
            return None
    elif _SINGLE.fullmatch(header):
        task, formulas = "classification", [" ".join(lines)]
    elif _IMMEDIATE.fullmatch(header):
        task, formulas = "one_step", lines
    else:
        return None
    if not 1 <= len(formulas) <= 24:
        return None
    trees = [_parse(s) for s in formulas]
    variables = sorted(set(re.findall(r"[A-Z]", "".join(formulas))))
    if not 1 <= len(variables) <= 10:
        return None
    size = 1 << len(variables)
    mask = (1 << size) - 1
    columns = {name: sum(((i >> j) & 1) << i for i in range(size)) for j, name in enumerate(variables)}
    values = [_evaluate(node, columns, mask) for node in trees]
    # Column j is row-index bit j. Bit i of an expression is its truth at row i.
    trace = f"vars(lsb)={''.join(variables)} rows={size} columns(hex)=" + ",".join(f"{v:x}" for v in values)
    matches = []
    if task in ("validity", "consistency"):
        argument = task == "validity"
        solutions = mask ^ values[-1] if argument else mask
        for v in (values[:-1] if argument else values):
            solutions &= v
        trace += f" {'counterexamples' if argument else 'models'}={solutions.bit_count()}"
        required = ("counterexample" if argument else "valuation") in header.lower()
        for i, text in enumerate(choices):
            claim = _assignment_claim(text, variables, solutions, argument, required)
            if claim is not None:
                matches.append((i, claim))
    elif task == "pair":
        a, b = values
        facts = {"logically equivalent": a == b, "contradictory": (a ^ b) == mask,
                 "consistent": bool(a & b), "inconsistent": not (a & b)}
        answer = ",".join(k for k, v in facts.items() if v)
        matches = [(i, answer) for i, text in enumerate(choices) if _pair_claim(text, facts)]
    elif task == "classification":
        answer = "tautology" if values[0] == mask else "contradiction" if not values[0] else "contingency"
        for i, text in enumerate(choices):
            label = text.lower().removeprefix("a ")
            label = {"contingent": "contingency", "tautological": "tautology",
                     "contradictory": "contradiction"}.get(label, label)
            if label not in ("tautology", "contradiction", "contingency"):
                return None
            if label == answer:
                matches.append((i, answer))
    else:
        premises = mask
        for value in values:
            premises &= value
        for i, text in enumerate(choices):
            target = _parse(text)
            if not premises or set(re.findall("[A-Z]", text)) - set(variables):
                return None
            # A lone semantic consequence is not enough. Require a syntactic
            # derivation in one step and refuse competing entailed statements.
            if not (premises & (mask ^ _evaluate(target, columns, mask))):
                law = _one_step(trees, target)
                if law is None:
                    return None
                matches.append((i, law))
    if len(matches) != 1:
        return None
    index, claim = matches[0]
    return index, "logic_" + task, trace, claim


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    """Propose (original index, law, replayable valuation trace, derived value)."""
    if not isinstance(question, str) or len(question) > 4096 or not 2 <= len(choices) <= 26:
        return None
    if any(not isinstance(c, str) or not c.strip() or len(c) > 512 for c in choices):
        return None
    lines = [s.strip() for s in question.splitlines() if s.strip()]
    if len(lines) < 2:
        return None
    header = " ".join(lines[0].split())
    clean = tuple(" ".join(c.split()).removesuffix(".") for c in choices)
    try:
        return _solve(header, lines[1:], clean)
    except (IndexError, ValueError, KeyError):
        return None
