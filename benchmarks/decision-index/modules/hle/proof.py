# SPDX-License-Identifier: Apache-2.0
"""Bounded exact evidence for the structured HLE canonical-decline reconstruction.

The entire question and every answer must parse. Unknown syntax, unmodelled
assumptions, multiple matches or zero matches leave the HDS fallback intact.
The explicit decline is never treated as a mathematical candidate.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import comb, perm
import re

from modules.evidence import Evidence
from modules.hle import finite, undirected_graph


_DECLINE = "I don't know"
_FLAGS = re.IGNORECASE | re.ASCII
_INTEGER = r"[+-]?(?:0|[1-9][0-9]*)"
_REQUEST = r"(?:what is|find|determine|calculate|compute) (?:the )?"
_FUNCTIONS = re.compile(
    r"(?:how many|(?:what is|find|determine|calculate|compute) the number of) "
    r"(surjective|onto|injective|one-to-one|bijective) (?:functions|maps|mappings)"
    r"(?: are there| exist)? from (?:a|an) (?:set (?:of|with) (\$?[0-9]{1,3}\$?) elements"
    r"|(\$?[0-9]{1,3}\$?)-element set) to (?:a|an) (?:set (?:of|with) "
    r"(\$?[0-9]{1,3}\$?) elements|(\$?[0-9]{1,3}\$?)-element set)[?.]?", _FLAGS,
)
_PROPERTY = r"(determinant|rank|nullity|trace)"
_MATRIX = re.compile(_REQUEST + _PROPERTY + r" of (?:the (?:following )?matrix[:]? )?(.+?)[?.]?", _FLAGS)
_NAMED = re.compile(
    r"(?:let|given) (?-i:A)\s*=\s*(.+?)[.,] " + _REQUEST + _PROPERTY + r" of (?-i:A)[?.]?",
    _FLAGS,
)
_LOGIC = re.compile(
    r"which of the following (?:propositional )?(?:formulas|formulae|statements|propositions) "
    r"is (?:(a tautology|a contradiction|satisfiable|unsatisfiable)|"
    r"(?:logically )?equivalent to (.+?))[?]?", _FLAGS,
)


def _unwrap(text):
    text = text.strip().replace("−", "-")
    for left, right in (("$$", "$$"), ("$", "$"), (r"\(", r"\)"), (r"\[", r"\]")):
        if text.startswith(left) and text.endswith(right) and len(text) > len(left) + len(right):
            return text[len(left):-len(right)].strip()
    return text


def _number(text):
    """No float conversion, NFKC folding, inferred units or approximate ties."""
    text = _unwrap(text)
    latex = re.fullmatch(r"\\(?:d?frac)\{(" + _INTEGER + r")\}\{([1-9][0-9]*)\}", text)
    if latex:
        return Fraction(int(latex[1]), int(latex[2]))
    if not re.fullmatch(_INTEGER + r"(?:/[1-9][0-9]*|\.[0-9]+)?", text):
        raise ValueError("not a scalar")
    return Fraction(text)


def _functions(match, audit):
    family, m1, m2, n1, n2 = match.groups()
    m, n = int(_unwrap(m1 or m2)), int(_unwrap(n1 or n2))
    if not (1 <= m <= 128 and 1 <= n <= 128):
        raise ValueError("outside cardinality bounds")
    family = {"onto": "surjective", "one-to-one": "injective"}.get(family.lower(), family.lower())
    if audit:
        # Independently distribute the m labelled inputs over exactly k
        # distinct outputs. A new input either reuses one or introduces one.
        ways = [1] + [0] * n
        for _ in range(m):
            ways = [0] + [k * ways[k] + (n - k + 1) * ways[k - 1] for k in range(1, n + 1)]
        if family == "surjective":
            value = ways[n]
        elif family == "injective":
            value = ways[m] if m <= n else 0
        else:
            value = ways[n] if m == n else 0
    elif family == "surjective":
        value = sum((-1) ** j * comb(n, j) * (n - j) ** m for j in range(n + 1))
    elif family == "injective":
        value = perm(n, m)
    else:
        value = perm(n, n) if m == n else 0
    return "hle.functions." + family, value, (f"domain={m}", f"codomain={n}", "labelled sets")


def _entries(text):
    text = _unwrap(text)
    tex = re.fullmatch(r"\\begin\{([bp]?matrix)\}(.+)\\end\{\1\}", text)
    if tex:
        rows = [row.split("&") for row in tex[2].split(r"\\")]
    elif text.startswith("[[") and text.endswith("]]"):
        rows = [row.split(",") for row in re.split(r"\]\s*,\s*\[", text[2:-2])]
    else:
        raise ValueError("unknown matrix notation")
    m, n = len(rows), len(rows[0])
    if not (1 <= m <= 6 and 1 <= n <= 6 and all(len(row) == n for row in rows)):
        raise ValueError("bad dimensions")
    if any(len(x) > 32 for row in rows for x in row):
        raise ValueError("long matrix entry")
    return tuple(tuple(_number(x) for x in row) for row in rows)


def _eliminate(matrix):
    a = [list(row) for row in matrix]
    m, n = len(a), len(a[0])
    rank, signed_product = 0, Fraction(1)
    for col in range(n):
        pivot = next((i for i in range(rank, m) if a[i][col]), None)
        if pivot is None:
            continue
        if pivot != rank:
            a[rank], a[pivot] = a[pivot], a[rank]
            signed_product *= -1
        signed_product *= a[rank][col]
        for i in range(rank + 1, m):
            scale = a[i][col] / a[rank][col]
            for j in range(col, n):
                a[i][j] -= scale * a[rank][j]
        rank += 1
    return rank, signed_product if rank == n == m else 0


def _det(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1) ** j * x * _det(tuple(row[:j] + row[j+1:] for row in matrix[1:]))
               for j, x in enumerate(matrix[0]) if x)


def _minor_rank(a):
    m, n = len(a), len(a[0])
    for size in range(min(m, n), 0, -1):
        for rows in combinations(range(m), size):
            for cols in combinations(range(n), size):
                if _det(tuple(tuple(a[i][j] for j in cols) for i in rows)):
                    return size
    return 0


def _matrix(prop, text, audit):
    a = _entries(text)
    m, n = len(a), len(a[0])
    if prop in ("determinant", "trace") and m != n:
        raise ValueError("not square")
    if prop == "trace":
        value = sum(a[i][i] for i in range(m))
    elif prop == "determinant":
        value = _det(a) if audit else _eliminate(a)[1]
    else:
        rank = _minor_rank(a) if audit else _eliminate(a)[0]
        value = n - rank if prop == "nullity" else rank
    rows = ";".join(",".join(str(x) for x in row) for row in a)
    return "hle.matrix." + prop, value, (f"shape={m}x{n}", f"entries={rows}", "exact rational arithmetic")


_OPERATORS = {
    r"\neg": "¬", r"\lnot": "¬", "~": "¬", "!": "¬",
    r"\land": "∧", r"\wedge": "∧", "&": "∧",
    r"\lor": "∨", r"\vee": "∨", "|": "∨",
    r"\to": "→", r"\rightarrow": "→", r"\implies": "→", "->": "→", "⇒": "→",
    r"\leftrightarrow": "↔", r"\iff": "↔", "<->": "↔", "⇔": "↔",
}
_TOKEN = re.compile(r"\\[a-zA-Z]+|<->|->|[()a-zA-Z¬∧∨→↔⇒⇔~!&|]|\s+")


def _formula(text):
    """Require grouping for mixed binary connectives and repeated implications."""
    raw = _unwrap(text)
    parts = _TOKEN.findall(raw)
    if "".join(parts) != raw or len(parts) > 160:
        raise ValueError("invalid propositional formula")
    tokens = [_OPERATORS.get(t, t) for t in parts if not t.isspace()]
    variables = set()
    pos = 0

    def atom():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        if tok == "¬":
            return tok, atom()
        if tok == "(":
            inner = expr()
            if tokens[pos] != ")":
                raise ValueError("unclosed formula")
            pos += 1
            return inner
        if len(tok) == 1 and tok.isascii() and tok.isalpha() and tok not in ("T", "F"):
            variables.add(tok)
            return tok
        raise ValueError("unknown atom")

    def expr():
        nonlocal pos
        tree, previous = atom(), None
        while pos < len(tokens) and tokens[pos] != ")":
            op = tokens[pos]
            if op not in ("∧", "∨", "→", "↔") or (
                previous and (op != previous or op not in ("∧", "∨"))
            ):
                raise ValueError("unsupported or ambiguous connective")
            pos += 1
            tree, previous = (op, tree, atom()), op
        return tree

    tree = expr()
    if pos != len(tokens):
        raise ValueError("trailing tokens")
    return tree, variables


def _truth(node, assignment, mask):
    """Compute all valuations in parallel, one bit per valuation."""
    if isinstance(node, str):
        return assignment[node]
    op, x, *rest = node
    left = _truth(x, assignment, mask)
    if op == "¬":
        return mask ^ left
    right = _truth(rest[0], assignment, mask)
    if op == "∧":
        return left & right
    if op == "∨":
        return left | right
    if op == "→":
        return (mask ^ left) | right
    return mask ^ (left ^ right)


def _holds(node, row):
    """Independent Boolean audit of a single valuation."""
    if isinstance(node, str):
        return bool(row[node])
    if node[0] == "¬":
        return not _holds(node[1], row)
    left, right = _holds(node[1], row), _holds(node[2], row)
    if node[0] == "→":
        return (not left) or right
    if node[0] == "↔":
        return left == right
    return (left and right) if node[0] == "∧" else (left or right)


def _logic(match, answers, audit):
    target = match[2]
    mode = match[1].lower() if not target else "equivalent"
    parsed = [_formula(text) for _, text in answers]
    if target:
        parsed.append(_formula(target))
    variables = sorted(set().union(*(item[1] for item in parsed)))
    if len(variables) > 8:
        return None
    count = 1 << len(variables)
    mask = (1 << count) - 1
    rows = [{v: (r >> j) & 1 for j, v in enumerate(variables)} for r in range(count)]
    if audit:
        values = [sum(_holds(node, row) << k for k, row in enumerate(rows)) for node, _ in parsed]
    else:
        table = {v: sum(row[v] << k for k, row in enumerate(rows)) for v in variables}
        values = [_truth(node, table, mask) for node, _ in parsed]
    if target:
        expected = values.pop()
        valid = [v == expected for v in values]
    elif mode == "satisfiable":
        valid = [bool(v) for v in values]
    else:
        valid = [v == (mask if mode == "a tautology" else 0) for v in values]
    matches = [i for i, ok in enumerate(valid) if ok]
    if len(matches) != 1:
        return None
    k = matches[0]
    facts = (f"test={target or mode}", f"formula={answers[k][1]}",
             "variables(lsb-first)=" + ",".join(variables),
             f"valuations={count}", f"truth_bits={values[k]:x}",
             f"matching_formulas=1/{len(answers)}")
    return Evidence(answers[k][0], "hle.logic.truth_table", facts)


_POWER = re.compile(
    r"(?:let|given) (?-i:A)\s*=\s*(.+?)[.,] " + _REQUEST +
    r"(trace|determinant) of (?-i:A)\^(?:([0-9]{1,2})|\{([0-9]{1,2})\})[?.]?", _FLAGS,
)
_FIXED = re.compile(
    r"(?:how many|what is the number of) permutations of (?:a set of )?"
    r"([0-9]{1,3}) (?:distinct )?(?:objects|elements|items) (?:have|with) "
    r"(no|exactly [0-9]{1,3}) fixed points?[?.]?", _FLAGS,
)


_SIZE = r"(0|[1-9][0-9]{0,2})"
_COLOR = r"(red|blue|green|yellow|black|white|orange|purple)"
_URN = re.compile(
    r"(?:an urn|a bag|a box) contains " + _SIZE + " " + _COLOR + r" (balls?|marbles?) and "
    + _SIZE + " " + _COLOR + r" (balls?|marbles?)\. " + _SIZE +
    r" (balls?|marbles?) (?:is|are) drawn (?:one at a time )?uniformly at random "
    r"(with|without) replacement\. " + _REQUEST +
    r"probability that (exactly|at least|at most) " + _SIZE +
    r"(?: of (?:them|the drawn (balls|marbles)))? (?:is|are) " + _COLOR + r"[?.]?", _FLAGS,
)
_PARTITIONS = re.compile(
    r"(?:in how many ways can (?:a|an) (?:set of " + _SIZE + r" elements|" + _SIZE +
    r"-element set) be partitioned into|how many partitions of (?:a|an) (?:set of "
    + _SIZE + r" elements|" + _SIZE + r"-element set) into) (?:exactly )?" + _SIZE +
    r" (?:unlabelled |unlabeled |unordered )?(?:non-?empty )?(?:blocks|subsets)"
    r"(?:,? each (?:of size at least |containing at least )" + _SIZE +
    r"(?: elements?)?)?(?: are there)?[?.]?", _FLAGS,
)
_SUM_COUNT = re.compile(
    r"(?:how many|(?:find|calculate|compute) the number of) "
    r"(positive|non-?negative) integer solutions (?:are there )?to "
    r"([a-z](?:\s*\+\s*[a-z]){1,15})\s*=\s*" + _SIZE +
    r"(?:(?:,? (?:with|where|subject to) )"
    r"(?:each (?:variable|summand) (?:is )?at most " + _SIZE +
    r"|([a-z]\s*(?:<=|≤)\s*\d{1,3}(?:(?:, | and |, and )[a-z]\s*(?:<=|≤)\s*\d{1,3}){0,15})))?"
    r"[?.]?", _FLAGS,
)


def _sum_count(match, audit):
    """Count labelled bounded compositions. Each variable occurs exactly once."""
    names = re.split(r"\s*\+\s*", match[2])
    if len(set(names)) != len(names):
        raise ValueError("repeated variable")
    total = int(match[3])
    lower = int(match[1].lower() == "positive")
    bounds = {}
    if match[5]:
        for name, upper in re.findall(r"([a-zA-Z])\s*(?:<=|≤)\s*([0-9]+)", match[5]):
            if name not in names or name in bounds:
                raise ValueError("unbound or duplicate constraint")
            bounds[name] = int(upper)
    limit = int(match[4]) if match[4] else total
    caps = tuple(bounds.get(name, limit) for name in names)
    terms = tuple(cap - lower for cap in caps)
    target = total - lower * len(names)
    if target < 0 or min(terms) < 0 or target > sum(terms):
        result = 0
    elif audit:
        # Inclusion-exclusion over variables exceeding their upper bound.
        # Unbounded variables are omitted, since they can never overflow.
        offsets = [c + 1 for c in terms if c < target]
        separators = len(names) - 1
        result = 0
        for k in range(len(offsets) + 1):
            for subset in combinations(offsets, k):
                remainder = target - sum(subset)
                if remainder >= 0:
                    result += (-1)**k * comb(remainder + separators, separators)
    else:
        # Multiply the finite generating functions via sliding sums.
        coeff = [1] + [0] * target
        for cap in terms:
            new = []
            window = 0
            for i, value in enumerate(coeff):
                window += value
                if i > cap:
                    window -= coeff[i - cap - 1]
                new.append(window)
            coeff = new
        result = coeff[target]
    return "hle.bounded_compositions", result, (
        f"total={total}", f"lower={lower}", f"caps={tuple(zip(names, caps))}")


def _urn_probability(match, audit):
    (count1, color1, noun1, count2, color2, noun2, draws, noun3,
     mode, relation, limit, event_noun, color) = (s.lower() for s in match.groups(""))
    n, m, d, k = map(int, (count1, count2, draws, limit))
    if (len({s.rstrip("s") for s in (noun1, noun2, noun3, event_noun) if s}) != 1 or color1 == color2
            or color not in (color1, color2) or not 0 < n+m <= 128 or d > 80):
        raise ValueError("invalid urn, draw size, or event")
    good, rest = (n, m) if color == color1 else (m, n)
    replace = mode == "with"
    if not replace and d > n+m:
        raise ValueError("not enough objects for sampling without replacement")
    if audit:
        # Count ordered histories. At each draw count the remaining objects
        # of each type rather than using the closed probability formula.
        counts = [1]
        for step in range(d):
            nxt = [0]*(step+2)
            for hits, weight in enumerate(counts):
                if weight:
                    nxt[hits+1] += weight*(good if replace else good-hits)
                    nxt[hits] += weight*(rest if replace else rest-step+hits)
            counts = nxt
        total = sum(counts)
        if total != ((n+m)**d if replace else perm(n+m, d)):
            raise ValueError("history count mismatch")
    elif replace:
        counts = [comb(d, j)*good**j*rest**(d-j) for j in range(d+1)]
        total = (n+m)**d
    else:
        counts = [comb(good, j)*comb(rest, d-j) for j in range(d+1)]
        total = comb(n+m, d)
    if relation == "exactly":
        favorable = counts[k] if k <= d else 0
    elif relation == "at least":
        favorable = sum(counts[k:])
    else:
        favorable = sum(counts[:k+1])
    return "hle.urn." + mode, Fraction(favorable, total), (
        f"{color1}={n}", f"{color2}={m}", f"uniform draws={d}", mode + " replacement",
        f"event={relation} {k} {color}")


def _partitions(match, audit):
    # Partition a finite set into exactly k nonempty, unordered blocks.
    n = int(next(x for x in match.group(1, 2, 3, 4) if x is not None))
    k, minimum = int(match[5]), int(match[6] or "1")
    if not (n <= 80 and k <= 80 and 1 <= minimum <= 80):
        raise ValueError("invalid or excessive set size or lower bound")
    prev = [1] + [0]*n
    for groups in range(1, k+1):
        curr = [0]*(n+1)
        for size in range(minimum*groups, n+1):
            if audit:
                # Label the blocks. Choose all elements of the last block
                # and distribute the rest among the other labelled blocks.
                curr[size] = sum(comb(size, taken) * prev[size-taken]
                                 for taken in range(minimum, size-(groups-1)*minimum+1))
            else:
                # Remove a distinguished element. Its block either stays
                # legal, or had exactly the minimum cardinality.
                curr[size] = (groups*curr[size-1]
                              + comb(size-1, minimum-1)*prev[size-minimum])
        prev = curr
    answer = prev[n]
    if audit:
        answer, remainder = divmod(answer, perm(k, k))
        if remainder:
            raise ValueError("inconsistent labelled block count")
    return "hle.set_partitions", answer, (
        f"distinct elements={n}", f"unordered blocks={k}", f"minimum size={minimum}")


def _fixed_points(match, audit):
    n = int(match[1])
    k = 0 if match[2].lower() == "no" else int(match[2].split()[-1])
    if not 0 <= k <= n <= 120:
        raise ValueError("invalid cardinality")
    m = n - k
    if audit:
        # Count permutations with none of the remaining m positions fixed.
        remainder = sum((-1)**j * comb(m, j) * perm(m-j, m-j) for j in range(m+1))
    else:
        a, remainder = 0, 1
        for size in range(1, m+1):
            a, remainder = remainder, (size-1) * (remainder+a)
    return "hle.permutations.fixed", comb(n, k) * remainder, (
        f"size={n}", f"fixed={k}", f"fixed-subsets={comb(n,k)}", f"derangements={remainder}")


def _matrix_power(match, audit):
    matrix = _entries(match[1])
    n, exponent = len(matrix), int(match[3] or match[4])
    prop = match[2].lower()
    if n != len(matrix[0]) or exponent > 32:
        raise ValueError("power out of bounds")
    # Restrict denominator growth independently of the input text length.
    if any(max(abs(v.numerator), v.denominator) > 10000 for row in matrix for v in row):
        raise ValueError("entry out of bounds")

    def product(x, y):
        cols = tuple(zip(*y))
        return tuple(tuple(sum(a*b for a, b in zip(row, col)) for col in cols) for row in x)

    if audit and prop == "determinant":
        value = _det(matrix) ** exponent
    elif audit:
        # Apply A repeatedly to each basis vector and sum its own component.
        value = 0
        for j in range(n):
            vector = [int(k == j) for k in range(n)]
            for _ in range(exponent):
                vector = [sum(x*y for x, y in zip(row, vector)) for row in matrix]
            value += vector[j]
    else:
        result = tuple(tuple(Fraction(i == j) for j in range(n)) for i in range(n))
        base, k = matrix, exponent
        while k:
            if k & 1:
                result = product(result, base)
            k >>= 1
            if k:
                base = product(base, base)
        value = _eliminate(result)[1] if prop == "determinant" else sum(result[i][i] for i in range(n))
    rows = ";".join(",".join(map(str, row)) for row in matrix)
    return "hle.power." + prop, value, (f"entries={rows}", f"exponent={exponent}", "A^0=identity")


def _derive(question, choices, materials, kind, audit):
    if kind != "choice" or materials or not isinstance(question, str) or len(question) > 4096:
        return None
    if not 6 <= len(choices) <= 26 or any(not isinstance(c, str) or len(c) > 256 for c in choices):
        return None
    answers = [(i, c.strip()) for i, c in enumerate(choices) if c.strip() != _DECLINE]
    if len(answers) != len(choices) - 1:
        return None
    q = " ".join(question.split())
    try:
        if match := _FUNCTIONS.fullmatch(q):
            rule, value, facts = _functions(match, audit)
        elif match := _URN.fullmatch(q):
            rule, value, facts = _urn_probability(match, audit)
        elif match := _PARTITIONS.fullmatch(q):
            rule, value, facts = _partitions(match, audit)
        elif match := _SUM_COUNT.fullmatch(q):
            rule, value, facts = _sum_count(match, audit)
        elif match := _POWER.fullmatch(q):
            rule, value, facts = _matrix_power(match, audit)
        elif match := _FIXED.fullmatch(q):
            rule, value, facts = _fixed_points(match, audit)
        elif match := _MATRIX.fullmatch(q):
            rule, value, facts = _matrix(match[1].lower(), match[2], audit)
        elif match := _NAMED.fullmatch(q):
            rule, value, facts = _matrix(match[2].lower(), match[1], audit)
        elif match := _LOGIC.fullmatch(q):
            return _logic(match, answers, audit)
        elif witness := (finite.derive(q, audit) or undirected_graph.derive(q, audit)):
            rule, value, facts = witness
        else:
            return None
        matches = [i for i, text in answers if _number(text) == value]
        if len(matches) == 1:
            return Evidence(matches[0], rule, facts + (f"result={value}",))
    except (ValueError, IndexError):
        return None
    return None


def propose(question, choices, materials, kind) -> Evidence | None:
    """Return a witness, never a decision. The caller retains every choice."""
    return _derive(question, choices, materials, kind, False)


def verify(question, choices, materials, kind, proof) -> bool:
    """Recompute using the audit path and rebind the original candidate after reversal."""
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < len(choices):
        return False
    reflected = Evidence(len(choices) - 1 - proof.index, proof.rule, proof.facts)
    return (_derive(question, choices, materials, kind, True) == proof and
            propose(question, choices[::-1], materials, kind) == reflected)
