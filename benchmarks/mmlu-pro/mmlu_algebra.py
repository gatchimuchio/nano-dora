# SPDX-License-Identifier: Apache-2.0
"""Bounded, exact arithmetic and sparse polynomial identities.

Monomials are sorted strings of single-letter indeterminates, with the empty
string denoting the constant term. No evaluation of supplied code is used.
The parser consumes the entire expression and divides only by constants.
"""
from __future__ import annotations

import ast
from fractions import Fraction as F
import math
import operator
import re
import statistics

_ASK = r"(?:find|compute|calculate|determine|what is) "
_N = r"(?:\d{1,16}(?:\.\d{1,16})?|\.\d{1,16})"
_TOKEN = re.compile(_N + r"|[a-z]|[-+*/^()]")
_INVALID = (ValueError, ArithmeticError, SyntaxError, IndexError, TypeError, KeyError)


def _bound(p):
    if (len(p) > 64 or any(len(k) > 24 or
            max(v.numerator.bit_length(), v.denominator.bit_length()) > 4096
            for k, v in p.items())):
        raise ValueError
    return {k: v for k, v in p.items() if v}


def _const(n):
    return {"": F(n)} if n else {}


def _scalar(p):
    if p.keys() - {""}:
        raise ValueError
    return p.get("", F(0))


def _op(p, op, q):
    if op in ("+", "-"):
        return _bound({k: p.get(k, 0) + (q.get(k, 0) if op == "+" else -q.get(k, 0))
                       for k in sorted(p.keys() | q.keys())})
    if op == "/":
        return _op(p, "*", _const(1 / _scalar(q)))
    if op == "^":
        n = _scalar(q)
        if n.denominator != 1 or not (0 <= n <= 2048):
            raise ValueError
        if not p and not n:
            raise ValueError
        if not p.keys() - {""}:
            a = _scalar(p)
            if max(a.numerator.bit_length(), a.denominator.bit_length()) * n > 8192:
                raise ValueError
            return _bound(_const(a ** int(n)))
        if n > 24:
            raise ValueError
        result = _const(1)
        for _ in range(int(n)):
            result = _op(result, "*", p)
        return result
    if op != "*" or len(p) * len(q) > 1024:
        raise ValueError
    result = {}
    for a, u in p.items():
        for b, v in q.items():
            k = "".join(sorted(a + b))
            result[k] = result.get(k, 0) + u * v
    return _bound(result)


def _poly(expr, env=None, *, times=False):
    s = expr.replace(r"\left", "").replace(r"\right", "").replace("~", " ")
    s = re.sub(r"\\(?:cdot|times)\b|[•×]", "*", s)
    s = re.sub(r"\\div\b|÷|\bover\b", "/", s)
    s = re.sub(r"(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])",
               lambda m: m[0].replace(",", ""), s)
    if times:
        s = re.sub(r"(?<=[0-9)]) *x *(?=[0-9(])", "*", s)
    for _ in range(6):
        if "frac" not in s:
            break
        s = re.sub(r"\\[dc]?frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", r"((\1)/(\2))", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", s)
    if re.search(r"\d\s+\d|[a-z]{3,}|[a-z]\d|\.\d*\.", s):
        raise ValueError
    s = s.replace(" ", "")
    tokens = _TOKEN.findall(s)
    if "".join(tokens) != s or not 1 <= len(tokens) <= 90:
        raise ValueError
    pos = 0

    def parse(min_prec=0):
        nonlocal pos
        token = tokens[pos]
        pos += 1
        if token == "(":
            value = parse()
            if tokens[pos] != ")":
                raise ValueError
            pos += 1
        elif token in ("+", "-"):
            value = _op(_const(-1 if token == "-" else 1), "*", parse(3))
        elif token.isalpha():
            value = _const(env[token]) if env and token in env else {token: F(1)}
        else:
            value = _const(F(token))
        while pos < len(tokens) and tokens[pos] != ")":
            char = tokens[pos]
            implicit = char == "(" or char.isalpha()
            op = "*" if implicit else char
            prec = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 4}[op]
            if prec < min_prec:
                break
            if implicit and pos > 1 and tokens[pos-2] == "/":
                # e.g. a/2x admits two competing conventions
                raise ValueError
            pos += int(not implicit)
            value = _op(value, op, parse(prec + int(op != "^")))
        return value

    answer = parse()
    if pos != len(tokens):
        raise ValueError
    return answer


def _number(s):
    if m := re.fullmatch(r"(\d+) and (\d+) over (\d+)", s):
        return F(m[1]) + F(m[2]) / F(m[3])
    if m := re.fullmatch(r"(-?\d+(?:\.\d+)?)%", s):
        return F(m[1]) / 100
    return _scalar(_poly(s, times=True))


def _choose(c, tag, proof, result, parser=_number):
    matches = []
    for i, choice in enumerate(c):
        try:
            if parser(choice) == result:
                matches.append(i)
        except _INVALID:
            continue
    if len(matches) == 1:
        return matches[0], "algebra_" + tag, proof, str(result)
    return None


def _equations(q, c):
    if m := re.fullmatch(r"if ([a-z]) *\( *([a-z]) *\) *= *(.+?), "
                         r"(?:find|what is) (?:the value of )?\1 *\( *(-?[0-9.]+) *\)", q):
        value = _scalar(_poly(m[3], {m[2]: F(m[4])}))
        return _choose(c, "evaluate", f"substitute {m[2]}={m[4]} into {m[3]}", value)
    if m := re.fullmatch(r"what is the coefficient of (.+) (?:for the formula|in) (.+)", q):
        term, poly = map(_poly, m.groups())
        if len(term) == 1 and list(term.values()) == [1]:
            return _choose(c, "coefficient", f"expanded {m[2]} at {m[1]}", poly.get(next(iter(term)), 0))
    if m := re.fullmatch(r"what is the inverse of f\(x\) *= *(.+)", q):
        p = _poly(m[1])
        if p.keys() - {"x", ""} or not p.get("x"):
            return None
        inv = _op(_op(_poly("x"), "-", _const(p.get("", 0))), "/", _const(p["x"]))
        return _choose(c, "inverse", "for ax+b invert by subtracting b and dividing by a", inv, _poly)
    patterns = (
        r"what value of ([a-z]) makes (.+) true",
        r"identify a solution for the equation ()(.+) from the given numbers",
        r"(?:use mental math to )?solve(?: for ([a-z]) *:)? *(.+)",
        r"find the number that makes the statement ()(.+) true",
    )
    if m := re.fullmatch(r"let (.+)\. what value of ([a-z]) makes the equation true", q):
        q = f"what value of {m[2]} makes {m[1]} true"
    for pattern in patterns:
        if m := re.fullmatch(pattern, q):
            if m[2].count("?") > 1:
                return None
            a, b = m[2].replace("?", "x").split("=")
            p = _op(_poly(a), "-", _poly(b))
            keys = p.keys() - {""}
            if len(keys) != 1:
                return None
            var = next(iter(keys))
            if len(var) != 1 or (m[1] and m[1] != var):
                return None
            x = -p.get("", 0) / p[var]
            if _poly(a, {var: x}) == _poly(b, {var: x}):
                return _choose(c, "linear", f"zero of {p[var]}*{var}+{p.get('',0)} by substitution", x)
    if m := re.fullmatch(r"if ([^=]+=[^=]+) and ([^=]+=[^=]+), what is the value of (.+)", q):
        def diff(eq):
            a, b = eq.split("=")
            return _op(_poly(a), "-", _poly(b))
        p, r = map(diff, (m[1], m[2]))
        x, y = sorted((p.keys() | r.keys()) - {""})
        if len(x) != 1 or len(y) != 1:
            return None
        a, b, u = (p.get(k, F(0)) for k in (x, y, ""))
        d, e, v = (r.get(k, F(0)) for k in (x, y, ""))
        det = a*e - b*d
        sub = {x: (b*v - e*u)/det, y: (d*u - a*v)/det}
        return _choose(c, "system", f"det={det}; {sub}", _scalar(_poly(m[3], sub)))


def _arithmetic(q, c):
    if m := re.fullmatch(_ASK + r"the opposite of (?:the number )?(.+)", q):
        return _choose(c, "negate", "additive inverse", -_number(m[1]))
    if m := re.fullmatch(r"which (?:expression|number written in exponential notation) is "
                         r"(?:equivalent to|another way to show|equal to) (.+)", q):
        p = _poly(m[1], times=True)
        return _choose(c, "identity", f"coefficient equality with {m[1]}", p,
                       lambda s: _poly(s, times=not (p.keys() - {""})))
    q = q.removesuffix(". use a calculator, paper and pencil, or mental math")
    m = re.fullmatch(r"(?:use a number line to )?(?:" + _ASK +
                     r"(?:the (?:exact answer:|(?:quotient|sum|product|difference|value) "
                     r"(?:of|for)(?: the expression)?) )?|simplify |(?:add|divide|multiply|subtract)\. )(.+)", q)
    if not m:
        return None
    expr = m[1]
    if z := re.fullmatch(r"(\d[\d,]*) *(?:÷|/) *(\d+)", expr):
        a = int(_number(z[1]))
        b = int(z[2])
        def quotient(s):
            if t := re.fullmatch(r"([\d,]+) *(?:r|remainder) *(\d+)", s):
                rem = int(t[2])
                if rem < b:
                    return _number(t[1]) + F(rem, b)
                return None
            return _number(s)
        return _choose(c, "division", f"{a} = {a//b}*{b}+{a%b}", F(a, b), quotient)
    if not re.search(r"[-+÷*/×•^]|\bover\b|\d *x *\d|\\(?:[dc]?frac|div|cdot)", expr):
        return None
    p = _poly(expr, times=not q.startswith("simplify "))
    if p.keys() - {""}:
        if q.startswith("simplify "):
            return _choose(c, "expand", f"expand {expr} over rationals", p, _poly)
        return None
    return _choose(c, "rational", f"exact precedence evaluation of {expr}", _scalar(p))


def _integers(q, c):
    if m := re.fullmatch(_ASK + r"the (gcd|lcm|greatest common divisor|least common multiple) "
                         r"of (.+?) and (.+)", q):
        a, b = _number(m[2]), _number(m[3])
        if a.denominator == b.denominator == 1:
            op = math.gcd if m[1].startswith("g") else math.lcm
            return _choose(c, op.__name__, f"{op.__name__}({a},{b})", op(int(a), int(b)))
    if m := re.fullmatch(_ASK + r"the (?:ones|units) digit (?:of|in the standard decimal expansion of "
                         r"(?:the number )?)(.+)", q):
        n = _number(m[1])
        if n.denominator == 1:
            return _choose(c, "units_digit", "reduce the absolute value modulo ten", abs(int(n)) % 10)
    if m := re.fullmatch(r"(?:using fermat's theorem, )?" + _ASK +
                         r"(?:(?:the remainder (?:when|of) )?(.+?) "
                         r"(?:(?:when it )?is divided by|mod) ([1-9]\d{0,5}))", q):
        d = int(m[2])
        if t := re.fullmatch(r"(\d+)\^(\d+)", m[1]):
            if " remainder " in q or " mod " in q:
                return _choose(c, "remainder", f"modular exponentiation modulo {d}", pow(int(t[1]), int(t[2]), d))
        n = _number(m[1])
        if n.denominator == 1 and (" remainder " in q or " mod " in q):
            return _choose(c, "remainder", f"{m[1]} modulo {d}", int(n) % d)
    if m := re.fullmatch(r"compute the product in (?:the given ring\. )?\((-?\d+)\)\((-?\d+)\) in z_(\d+)", q):
        a, b, d = map(int, m.groups())
        return _choose(c, "ring", f"canonical residue of {a}*{b} modulo {d}", (a*b) % d)
    if m := re.fullmatch(r"find the maximum possible order (?:for|of) (?:some |an )?element of "
                         r"(z_\d+(?: x z_\d+)+)", q):
        ns = [int(s) for s in re.findall(r"\d+", m[1])]
        if all(ns):
            return _choose(c, "cyclic_product", f"coordinate generators attain lcm{ns}", math.lcm(*ns))
    if m := re.fullmatch(r"the element \(([\d, -]+)\) of (z_\d+(?: x z_\d+)+) has order", q):
        xs = list(map(int, m[1].split(",")))
        ns = list(map(int, re.findall(r"\d+", m[2])))
        if all(ns) and len(ns) == len(xs):
            orders = [n // math.gcd(n, x) for n, x in zip(ns, xs)]
            return _choose(c, "element", f"lcm of additive orders {orders}", math.lcm(*orders))
    if m := re.fullmatch(r"(?:find the number of elements in the indicated cyclic group: )?"
                         r"the cyclic subgroup of z_(\d+) generated by (-?\d+)", q):
        n, a = map(int, m.groups())
        if n:
            return _choose(c, "cyclic", f"additive order={n}/gcd({n},{a})", n // math.gcd(n, a))
    if m := re.fullmatch(r"what is the order of (?:the element )?(\d+) in u_(\d{1,5})", q):
        a, d = map(int, m.groups())
        if d >= 2 and math.gcd(a, d) == 1:
            x = 1
            for k in range(1, d):
                x = (x*a) % d
                if x == 1:
                    return _choose(c, "unit", f"first positive exponent with {a}^k = 1 mod {d}", k)
    if m := re.fullmatch(r"(?:what's|what is|find) phi\((\d{1,5})\)(?: where phi is euler's totient function)?", q):
        n = int(m[1])
        if n:
            count = sum(math.gcd(n, x) == 1 for x in range(1, n+1))
            return _choose(c, "totient", f"count positive integers through {n} coprime to {n}", count)
    if m := re.fullmatch(r"find the sum of all positive integers less than (\d{1,5}) and relatively prime to (\d+)", q):
        n, d = map(int, m.groups())
        total = sum(x for x in range(1, n) if math.gcd(d, x) == 1)
        return _choose(c, "coprime", f"sum x in [1,{n}) with gcd(x,{d})=1", total)
    if m := re.fullmatch(r"find which digit is at (\d+)(?:th|st|nd|rd) place after the decimal point "
                         r"in the decimal expansion of (?:the fraction )?(\d+)/(\d+)", q):
        k, a, b = map(int, m.groups())
        if k and b:
            r = a * pow(10, k-1, b) % b
            return _choose(c, "decimal_digit", f"next quotient digit after partial remainder {r} mod {b}", 10*r // b)
    if q == "which of the following decimal numbers has an exact representation in binary notation":
        def dyadic(s):
            d = _number(s).denominator
            return (d & (d-1)) == 0
        return _choose(c, "dyadic", "reduced denominator must be a power of two", True, dyadic)


def _relations(q, c):
    if m := re.fullmatch(r"find the number that makes the statement (\d+) over (\d+) = (\d+) over \? true", q):
        a, b, d = map(int, m.groups())
        if a and b and d:
            return _choose(c, "proportion", f"cross-multiply {a}*x={b}*{d}", F(b*d, a))
    if m := re.fullmatch(_ASK + r"(.+) when ([a-z]) *= *(-?[\d.]+)", q):
        v = _scalar(_poly(m[1], {m[2]: F(m[3])}))
        return _choose(c, "substitution", f"evaluate at {m[2]}={m[3]}", v)
    if m := re.fullmatch(r"if (\d+) ([a-z]+) = (\d+) ([a-z]+), and (\d+) \4 = (\d+) ([a-z]+), "
                         r"how many \2 equal (\d+) \7", q):
        a, b, d, e, n = (int(m[i]) for i in (1, 3, 5, 6, 8))
        if len({m[2], m[4], m[7]}) == 3 and min(a, b, d, e) > 0:
            return _choose(c, "chain", f"cancel {m[4]}: {n}*{d}/{e}*{a}/{b}", F(n*d*a, e*b))
    if m := re.fullmatch(r"if ([a-z])=(\d+) and ([a-z])=(\d+), what is the number of "
                         r"(even|odd) positive integers less than \1\3", q):
        n = int(m[2])*int(m[4])
        if n > 0 and m[1] != m[3]:
            return _choose(c, "parity", f"count {m[5]} members of [1,{n})", (n-int(m[5] == "even"))//2)
    if m := re.fullmatch(r"what value of ([a-z]) satisfies (.+?) *= *(\d+)\^\1", q):
        v, base = _number(m[2]), int(m[3])
        if v > 0 and base > 1:
            n = 0
            while v > 1 and n < 4096:
                v /= base
                n += 1
            if v == 1:
                return _choose(c, "exponent", f"repeated exact division by {base}", n)
    if m := re.fullmatch(r"when a certain number is divided by (\d+), the answer is (\d+) "
                         r"with a remainder of (\d+)\. what is the number", q):
        a, b, r = map(int, m.groups())
        if r < a:
            return _choose(c, "dividend", f"dividend = {a}*{b}+{r}", a*b+r)
    if m := re.fullmatch(r"when (\d{1,3})! is computed, it ends in (\d+) zeros\. find the digit "
                         r"that immediately precedes these zeros", q):
        n, z = map(int, m.groups())
        if 0 < z < n:
            k, r = divmod(math.factorial(n), 10**z)
            if not r and k % 10:
                return _choose(c, "trailing", f"last digit after stripping {z} zeros from {n}!", k % 10)
    if m := re.fullmatch(r"what is the largest factor of ([\d,]+) that is less than \1", q):
        n = int(_number(m[1]))
        if 2 <= n <= 10**9:
            d = next((k for k in range(2, math.isqrt(n)+1) if n % k == 0), n)
            return _choose(c, "factor", f"{n} divided by least prime divisor {d}", n // d)
    if m := re.fullmatch(r"find the maximum possible order (?:for|of) an element of s_n for n *= *(\d+)", q):
        n = int(m[1])
        if 1 <= n <= 25:
            def orders(total, cap):
                if total == 0:
                    yield 1
                for k in range(1, min(total, cap)+1):
                    for rest in orders(total-k, k):
                        yield math.lcm(k, rest)
            return _choose(c, "cycle_partition", f"max lcm of cycle lengths partitioning {n}", max(orders(n, n)))
    if m := re.fullmatch(r"find the degree for the given field extension q\((.+)\) over q", q):
        # For positive square roots the degree is the number of square classes
        # generated by the radicands in Q*/(Q*)^2, including the identity.
        span = {1}
        for generator in m[1].split(", "):
            d = 1
            for term in generator.split("*"):
                t = re.fullmatch(r"sqrt\(([1-9]\d{0,4})\)", term)
                if not t:
                    return None
                n = int(t[1])
                for p in range(2, math.isqrt(n)+1):
                    while n % (p*p) == 0:
                        n //= p*p
                d = d*n // math.gcd(d, n)**2
            span |= {x*d // math.gcd(x, d)**2 for x in span}
            if len(span) > 1024:
                return None
        return _choose(c, "quadratic_extension", "count independent products modulo rational squares", len(span))
    if m := re.fullmatch(r"(?:if )?p\(([a-z])\) *= *([\d. /]+), p\(([a-z])\) *= *([\d. /]+),? "
                         r"and p\(\1 *\\(cup|cap) *\3\) *= *([\d. /]+)\. what is p\(\1 *\\(cup|cap) *\3\)", q):
        a, b, v = (_number(m[k]) for k in (2, 4, 6))
        if m[1] != m[3] and m[5] != m[7] and 0 <= a <= 1 and 0 <= b <= 1:
            union = v if m[5] == "cup" else a+b-v
            if max(a, b) <= union <= min(a+b, 1):
                return _choose(c, "inclusion", "union plus intersection equals sum of marginals", a+b-v)
    if m := re.fullmatch(r"let ([a-z]) and ([a-z]) be independent events with p\(\1\) *= *([\d. /]+) "
                         r"and p\(\2\) *= *([\d. /]+)\. (?:compute|find) p\(\1 *\\(cap|cup) *\2\)", q):
        a, b = _number(m[3]), _number(m[4])
        if m[1] != m[2] and 0 <= a <= 1 and 0 <= b <= 1:
            return _choose(c, "independence", f"independent intersection {a}*{b}", a*b if m[5] == "cap" else a+b-a*b)
    if m := re.fullmatch(r"how many (?:different possible )?committees of (\d+) people can be chosen "
                         r"from a group of (\d+) people", q):
        k, n = map(int, m.groups())
        if 0 < k <= n <= 1000:
            return _choose(c, "committee", f"unordered subset C({n},{k})", math.comb(n,k))
    if m := re.fullmatch(_ASK + r"\\d?binom\{(\d+)\}\{(\d+)\}", q):
        n, k = map(int, m.groups())
        if k <= n <= 1000:
            return _choose(c, "binomial", f"binomial coefficient C({n},{k})", math.comb(n,k))
    if m := re.fullmatch(r"how many different (\d+)-letter arrangements can be made from "
                         r"the letters in the word ([a-z]+)", q):
        n = int(m[1])
        if n == len(m[2]) <= 120:
            counts = sorted(m[2].count(ch) for ch in set(m[2]))
            return _choose(c, "multiset", f"{n}! divided by factorials of multiplicities {counts}",
                           math.factorial(n)//math.prod(map(math.factorial, counts)))
    if m := re.fullmatch(r"in how many ways can (\d+) people be seated at (\d+) identical round tables\? "
                         r"each table must have at least (?:1|one) person seated", q):
        n, k = map(int, m.groups())
        if 1 <= k <= n <= 100:
            counts = [1] + [0]*k
            for size in range(1, n+1):
                for j in reversed(range(1, k+1)):
                    counts[j] = counts[j-1] + (size-1)*counts[j]
                counts[0] = 0
            return _choose(c, "cycles", f"unsigned Stirling first kind c({n},{k}); rotations identified", counts[k])
    if m := re.fullmatch(r"what is the measure, in degrees, of an angle that is equivalent to ([\d/]+) of a circle", q):
        return _choose(c, "degrees", "multiply revolutions by 360 degrees", 360*_number(m[1]))
    if m := re.fullmatch(r"how many diagonals are in a regular ([a-z]+)", q):
        names = "triangle quadrilateral pentagon hexagon heptagon octagon nonagon decagon".split()
        if m[1] in names:
            n = 3 + names.index(m[1])
            return _choose(c, "diagonals", f"unordered vertex pairs less {n} sides", n*(n-3)//2)
    if m := re.fullmatch(r"in parallelogram ([a-z]{4}), angle ([a-z]) measures (\d+)\^\\circ\. "
                         r"what is the number of degrees in the measure of angle ([a-z])", q):
        labels, given, size, asked = m.groups()
        if len(set(labels)) == 4 and 0 < int(size) < 180:
            adj = (labels.index(given) - labels.index(asked)) % 2
            return _choose(c, "parallelogram", "adjacent angles supplementary, opposite angles equal",
                           180 - int(size) if adj else int(size))
    if m := re.fullmatch(r"the mean of (\d+) numbers is ([-\d.]+)\. when an? (\d+)(?:th|st|nd|rd) "
                         r"number is added, the mean (increases|decreases) to ([-\d.]+)\. what is the "
                         r"\3(?:th|st|nd|rd) number", q):
        n, a, b = int(m[1]), F(m[2]), F(m[5])
        if n and n+1 == int(m[3]) and a != b and (b > a) == (m[4] == "increases"):
            return _choose(c, "mean_update", "difference of totals from sample sizes and means", b*(n+1)-a*n)
    if m := re.fullmatch(r"estimate ([-+ \d.]+)\. the difference is between which numbers", q):
        n = _number(m[1])
        def contains(s):
            a, b = s.split(" and ")
            return _number(a) < n < _number(b)
        return _choose(c, "difference_interval", f"test interval against exact difference {n}", True, contains)
    if m := re.fullmatch(r"([a-z]+) come in packages of (\d+)\. if you need (\d+) \1, "
                         r"how many packages should you buy", q):
        a, b = int(m[2]), int(m[3])
        return _choose(c, "packages", f"minimum whole packages to cover {b} at {a} each", (b+a-1)//a)


def _lists(q, c):
    def sequence(s):
        if re.fullmatch(r"[-\d., ]+", s) is None:
            raise ValueError
        sep = r", " if ", " in s else r" |,"
        return tuple(map(_number, re.split(sep, s)))

    if m := re.fullmatch(r"find the (mean|median) (?:in|of) the set of data (.+)", q):
        seq = sequence(m[2])
        v = statistics.mean(seq) if m[1] == "mean" else statistics.median(seq)
        return _choose(c, m[1], f"{m[1]} of {len(seq)} values, total={sum(seq)}", v)
    if m := re.fullmatch(r"order the numbers (.+) from (least to greatest|greatest to least)", q):
        seq = tuple(sorted(sequence(m[1]), reverse=m[2].startswith("greatest")))
        return _choose(c, "sort", f"order preserving multiplicities, {m[2]}", seq, sequence)
    if m := re.fullmatch(r"which (?:list|group) of numbers is (?:ordered|in order) from "
                         r"(least to greatest|greatest to least)", q):
        def sorted_sequence(s):
            seq = sequence(s)
            return len(seq) > 1 and tuple(sorted(seq, reverse=m[1].startswith("greatest"))) == seq
        return _choose(c, "ordered", "monotonicity: " + m[1], True, sorted_sequence)
    if m := re.fullmatch(r"if the value of ([a-z]) is between ([-\d.]+) and ([-\d.]+), "
                         r"which of the following could be \1", q):
        lo, hi = F(m[2]), F(m[3])
        return _choose(c, "between", f"{lo} < {m[1]} < {hi}", True, lambda s: lo < _number(s) < hi)
    if m := re.fullmatch(r"two numbers added together are ([-\d.]+)\. their product is ([-\d.]+)\. "
                         r"what are the two numbers", q):
        def sum_product(s):
            a, b = sequence(s)
            return a+b, a*b
        return _choose(c, "vieta", "verify pair by sum and product", tuple(map(F, m.groups())), sum_product)
    if m := re.fullmatch(r"find the number that makes the statement true: ([\d.]+) "
                         r"([khdcm]?)(m|g|l) = (?:_|box) ([khdcm]?)\3", q):
        exp = {"k": 3, "h": 2, "": 0, "d": -1, "c": -2, "m": -3}
        shift = exp[m[2]] - exp[m[4]]
        return _choose(c, "metric", f"same dimension; prefix ratio 10^{shift}", F(m[1])*F(10)**shift)


def _literal_op(node, env, *, literal=False):
    """Interpret a small closed algebra of integers, strings, lists and sets."""
    def child(expr):
        return _literal_op(expr, env, literal=literal)

    if isinstance(node, ast.Constant) and type(node.value) in (int, str):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        n = child(node.operand)
        if type(n) is int:
            return -n
    if isinstance(node, (ast.List, ast.Set)):
        xs = [child(e) for e in node.elts]
        if not all(type(x) in (int, str) for x in xs):
            raise ValueError
        if isinstance(node, ast.List):
            return xs
        if len(set(xs)) == len(xs):
            return set(xs)
    if literal:
        raise ValueError
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Subscript):
        seq = child(node.value)
        if not isinstance(seq, (str, list)):
            raise ValueError
        idx = node.slice
        if isinstance(idx, ast.Slice):
            return seq[slice(*(child(x) if x else None for x in (idx.lower, idx.upper, idx.step)))]
        return seq[child(idx)]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
        fn = {"max": max, "min": min, "sum": sum, "set": set, "len": len}[node.func.id]
        if node.func.id in env:
            raise ValueError
        return fn(child(node.args[0]))
    if isinstance(node, ast.BinOp):
        a, b = child(node.left), child(node.right)
        if type(a) is int and type(b) is int:
            if isinstance(node.op, (ast.Pow, ast.LShift, ast.RShift)) and not 0 <= b <= 64:
                raise ValueError
            op = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                  ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv,
                  ast.LShift: operator.lshift, ast.RShift: operator.rshift}[type(node.op)]
            value = op(a, b)
            if value.bit_length() <= 512:
                return value
        if isinstance(node.op, ast.Add) and type(a) is type(b) and isinstance(a, (list, str)):
            if len(a) + len(b) <= 128:
                return a+b
        if isinstance(node.op, ast.Mult):
            if type(a) is int:
                a, b = b, a
            if isinstance(a, (list, str)) and type(b) is int and 0 <= b <= 128 and len(a)*b <= 128:
                return a*b
    raise ValueError


def _python(q, c):
    def expr(s, literal=False):
        if len(s) > 160 or re.search(r"[#\\\n;]", s):
            raise ValueError
        tree = ast.parse(s, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 60:
            raise ValueError
        return _literal_op(tree.body, env, literal=literal)

    env = {}
    q = q.strip().removesuffix("?")
    if m := re.fullmatch(r"Let ([a-z]) = (.+?)\. (.+)", q, re.I):
        env[m[1]] = expr(m[2], True)
        q = m[3]
    if m := re.fullmatch(r"in python *3, ([a-z]) = (.+?); print\((.+)\) outputs what", q, re.I):
        env[m[1]] = expr(m[2], True)
        raw = m[3]
    else:
        m = re.fullmatch(r"(?:in python *3, what is (?:the output of |a possible output of )?|"
                         r"what is the value of this python expression: )(.+)", q, re.I)
        if not m:
            m = re.fullmatch(r"what is (?:the output of (?:the statement )?)?(.+) in python(?: *3)?", q, re.I)
        if not m:
            return None
        raw = m[1]
    result = expr(raw)
    if isinstance(result, str):
        parse = str
    else:
        parse = lambda s: expr(s, True)
    return _choose(c, "literal", "bounded Python literal operators, no code execution", result, parse)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 400 or
            not isinstance(choices, tuple) or not 2 <= len(choices) <= 26 or
            not all(isinstance(s, str) and 1 <= len(s) <= 200 for s in choices)):
        return None

    def clean(s):
        s = s.lower().replace("−", "-").replace("–", "-").replace("$", "")
        return " ".join(s.split()).removesuffix(".").removesuffix("?").strip()

    try:
        if "python" in question.lower():
            return _python(question, tuple(s.strip() for s in choices))
        q = clean(question)
        if not re.match(r"find |what |which |if |solve |order |use |simplify |compute |calculate |"
                        r"let |identify |the (?:cyclic|element) |using |determine |what's |"
                        r"in |how many |estimate |when |the mean |[a-z]+ come in |two numbers |(?:subtract|add|divide|multiply)\. ", q):
            return None
        c = tuple(map(clean, choices))
        if not q or any(not s for s in c):
            return None
        for solve in (_relations, _lists, _integers, _equations, _arithmetic):
            result = solve(q, c)
            if result is not None:
                return result
    except _INVALID:
        return None
    return None
