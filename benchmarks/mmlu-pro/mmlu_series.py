# SPDX-License-Identifier: Apache-2.0
"""Elementary real analysis: local Taylor coefficients, sums and integrals.

Only explicit operators in the bounded expression grammar below are
interpreted. Numeric alternatives must agree to displayed precision, with
a relative cap. A tie, an unsupported domain or contradictory demands
cannot select an option.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re

from mmlu_algebra import _number, _op, _poly, _scalar

_N = r"(?:\d{1,9}(?:\.\d{1,10})?|\.\d{1,10})"
_BAD = (ArithmeticError, IndexError, KeyError, TypeError, ValueError)
_TOKENS = re.compile(_N + r"|sin|cos|ln|log|exp|sqrt|pi|[exyztpn]|[-+*/^()]")


def _clean(s):
    s = " ".join(s.lower().replace("$", "").split()).strip(" .?")
    s = s.replace("−", "-").replace("–", "-").replace("′", "'").replace("’", "'")
    s = s.replace(r"\pi", "pi").replace("π", "pi").replace(r"\cdot", "*")
    s = s.replace(r"\infty", "infty").replace(r"\rightarrow", "->").replace(r"\to", "->")
    s = re.sub(r"\\(sin|cos|ln|log|exp|sqrt)\b", r"\1", s)
    s = re.sub(r" *([=^*/]) *", r"\1", s)
    return s


def _expression(s):
    """Pratt parser producing only arithmetic nodes and unary real functions."""
    if len(s) > 200 or re.search(r"\d +\d|\*\*|//", s):
        raise ValueError
    for _ in range(6):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", s)
    s = s.replace("{", "(").replace("}", ")").replace(" ", "")
    tokens = _TOKENS.findall(s)
    if "".join(tokens) != s or not 1 <= len(tokens) <= 85:
        raise ValueError
    pos = 0
    def parse(minimum):
        nonlocal pos
        t = tokens[pos]
        pos += 1
        if t == "(":
            left = parse(0)
            if tokens[pos] != ")":
                raise ValueError
            pos += 1
        elif t in ("+", "-"):
            left = ("*", float(t + "1"), parse(3))
        elif t in ("sin", "cos", "sqrt", "log", "ln", "exp"):
            if tokens[pos] != "(":
                raise ValueError
            left = (t, parse(5))
        elif t in ("pi", "e"):
            left = math.pi if t == "pi" else math.e
        elif t.isalpha():
            left = t
        else:
            left = float(t)
        while pos < len(tokens) and tokens[pos] != ")":
            token = tokens[pos]
            implied = token == "(" or token.isalpha()
            op = "*" if implied else token
            rank = {"+":1, "-":1, "*":2, "/":2, "^":4}[op]
            if rank < minimum:
                break
            if implied and pos >= 2 and tokens[pos - 2] == "/":
                raise ValueError
            pos += int(not implied)
            right = parse(rank if op == "^" else rank + 1)
            left = (op, left, right)
        return left
    tree = parse(0)
    if pos != len(tokens):
        raise ValueError
    return tree


def _jet(tree, env, variable="", order=0):
    """Return f^(k)/k! at the given point by truncated power-series operations."""
    Z = [0.] * order
    def multiply(a, b):
        return [sum(a[j] * b[i - j] for j in range(i + 1)) for i in range(order + 1)]

    def divide(a, b):
        out = []
        for i in range(order + 1):
            out.append((a[i] - sum(b[j] * out[i - j] for j in range(1, i + 1))) / b[0])
        return out

    def apply(t):
        if isinstance(t, float):
            return [t] + Z
        if isinstance(t, str):
            out = [float(env[t])] + Z
            if order and variable == t:
                out[1] = 1.
            return out
        op = t[0]
        a = apply(t[1])
        if len(t) == 3:
            b = apply(t[2])
            if op in ("+", "-"):
                sign = 1 if op == "+" else -1
                return [u + sign * v for u, v in zip(a, b)]
            if op == "*":
                return multiply(a, b)
            if op == "/":
                return divide(a, b)
            if op != "^":
                raise ValueError
            if t[1] == math.e:
                return exponential(b)
            if any(b[1:]) or abs(b[0]) > 100:
                raise ValueError
            power = b[0]
        elif op == "sqrt":
            power = .5
        elif op in ("log", "ln"):
            derivative = [(k + 1) * v for k, v in enumerate(a[1:])] + [0.]
            d = divide(derivative, a)
            return [math.log(a[0])] + [d[k - 1] / k for k in range(1, order + 1)]
        elif op == "exp":
            return exponential(a)
        elif op in ("sin", "cos"):
            sn, cs = [math.sin(a[0])], [math.cos(a[0])]
            for i in range(1, order + 1):
                sn.append(sum(k * a[k] * cs[i - k] for k in range(1, i + 1)) / i)
                cs.append(-sum(k * a[k] * sn[i - k] for k in range(1, i + 1)) / i)
            return sn if op == "sin" else cs
        else:
            raise ValueError
        if a[0] == 0:
            if power <= 0 or (order and not power.is_integer()):
                raise ValueError
            if power > order:
                return [0.] + Z
            out = [1.] + Z
            for _ in range(int(power)):
                out = multiply(out, a)
            return out
        # A B' = power * B A' for B=A^power.
        out = [math.pow(a[0], power)]
        for i in range(1, order + 1):
            out.append(sum(((power + 1) * k - i) * a[k] * out[i - k] for k in range(1, i + 1)) / (i * a[0]))
        return out

    def exponential(a):
        out = [math.exp(a[0])]
        for i in range(1, order + 1):
            out.append(sum(k * a[k] * out[i - k] for k in range(1, i + 1)) / i)
        return out
    result = apply(tree)
    if not all(math.isfinite(x) for x in result):
        raise ValueError
    return result


def _value(s):
    try:
        return _number(s)
    except _BAD:
        return _jet(_expression(s), {})[0]


def _agree(s, x):
    y = _value(s)
    if isinstance(x, F) and isinstance(y, F):
        return x == y
    if math.isclose(x, y, rel_tol=1e-10, abs_tol=1e-12):
        return True
    if not re.fullmatch(r"-?\d*\.\d+", s) or abs(x - y) > .01 * abs(x):
        return False
    return abs(x - y) <= .5 * 10** - len(s.split(".")[-1]) + 1e-12


def _choose(c, tag, trace, x, *, test=None):
    hits = []
    for i, s in enumerate(c):
        try:
            if (test(s) if test else _agree(s, x)):
                hits.append(i)
        except _BAD:
            continue
    if len(hits) == 1:
        return hits[0], "series_" + tag, trace, str(x)


def _derivatives(q, c):
    if m := re.fullmatch(rf"let ([a-z])\(x\)=(.+?)[.,] what is \1('+?)\(x\) when x=(-?{_N})", q):
        k = len(m[3])
        if k <= 5:
            jet = _jet(_expression(m[2]), {"x":float(m[4])}, "x", k)
            return _choose(c, "taylor_derivative", f"{m[2]} at {m[4]}, Taylor coefficients {jet}, multiply by {k}!", jet[k] * math.factorial(k))
    if m := re.fullmatch(rf"if ([a-z])\((-?{_N})\)=(-?{_N}) and \1'\(\2\)=(-?{_N}) then \1\((-?{_N})\) is approximately", q):
        a, y, d, b = map(F, m.groups()[1:])
        return _choose(c, "linearization", f"{y}+({b}-{a})*({d})", y + (b - a) * d)
    if m := re.fullmatch(r"use the linear approximation to estimate (.+)", q):
        terms = re.findall(rf"\(({_N})\)\^(\{{-?\d+\}}|-?\d+)", m[1])
        if not terms or " ".join(f"({a})^{b}" for a, b in terms) != m[1]:
            return None
        base, delta = F(1), F(0)
        for a, b in terms:
            x, k = F(a), int(b.strip("{}"))
            center = round(x)
            if not center or abs(x - center) > F(1, 10) or abs(k) > 12:
                return None
            base *= F(center)**k
            delta += k * (x - center) / center
        return _choose(c, "product_differential", f"nearest integer base {base}, relative differential {delta}", base * (1 + delta))
    if m := re.fullmatch(rf"if f is a continuously differentiable real-valued function defined on the open interval \((-?{_N}), *(-?{_N})\) such that f\((-?{_N})\)=(-?{_N}) and f'\(x\) (≥|≤) (-?{_N}) for all x, what is the (greatest|least) possible value of f\((-?{_N})\)", q):
        lo, hi, t, y, d, x = (F(m[i]) for i in (1, 2, 3, 4, 6, 8))
        greatest = (m[5] == "≥") == (x < t)
        if lo < min(t, x) <= max(t, x) < hi and (x == t or greatest == (m[7] == "greatest")):
            return _choose(c, "mean_value_bound", f"constant derivative {d} attains the bound from ({t},{y})", y + (x - t) * d)
    if m := re.fullmatch(rf"which of the following is an equation of the line tangent to the graph of y=(.+?) at x=(-?{_N})", q):
        a = float(m[2])
        b, d = _jet(_expression(m[1]), {"x":a}, "x", 1)
        def valid(s):
            if not s.startswith("y="):
                return False
            p = _poly(s[2:])
            return not p.keys() - {"", "x"} and math.isclose(p.get("x", 0), d) and math.isclose(p.get("", 0), b - a * d, abs_tol=1e-12)
        return _choose(c, "tangent", f"jet of {m[1]} at {a}", (b, d), test=valid)
    if m := re.fullmatch(r"what's the value of a > 0, such that the tangent line to the graph of f\(x\)=(.+?) at x=a passes through the origin", q):
        tree = _expression(m[1])
        def tangent(s):
            x = float(_value(s))
            y, d = _jet(tree, {"x":x}, "x", 1)
            return x > 0 and math.isclose(y, d * x, rel_tol=1e-10)
        return _choose(c, "origin_tangent", f"at a>0 require f(a)=a f'(a) for {m[1]}", True, test=tangent)
    if m := re.fullmatch(r"for equation (.+?)=0, and suppose y=f\(x\)\. then what is the derivat(?:iv)?e f'\((-?\d+)\) near the point \(\2, *(-?\d+)\) and the point \(\2, *(-?\d+)\)\? return the answer in a list", q):
        tree = _expression(m[1])
        slopes = []
        for y in [m[3], m[4]]:
            env = {"x":m[2], "y":y}
            val, dx = _jet(tree, env, "x", 1)
            if val != 0:
                return None
            slopes.append(-dx / _jet(tree, env, "y", 1)[1])
        def pair(s):
            a, b = s.strip("[]").split(",")
            return _agree(a.strip(), slopes[0]) and _agree(b.strip(), slopes[1])
        return _choose(c, "implicit", f"-Fx/Fy for {m[1]} at y={m[3]},{m[4]}", slopes, test=pair)
    if m := re.fullmatch(r"let g\(x\) be the inverse of f\(x\)=x *([+-]) *cos\(x\)\. what is g'\((-?\d+)\)", q):
        if F(m[2]) == (1 if m[1] == "+" else -1):
            tree = _expression("x" + m[1] + "cos(x)")
            y, d = _jet(tree, {"x":0}, "x", 1)
            return _choose(c, "inverse", f"strictly increasing, f(0)={y}, f'(0)={d}", 1 / d)


def _ode(q, c):
    """Explicit steps only. Check the target lies exactly on the indicated grid."""
    q = re.sub(r"\\frac\{\\partial ([a-z])\}\{\\partial x\}", r"d\1/dx", q)
    if m := re.fullmatch(rf"use euler's method to find the solution to the differential equation dy/dx=(.+?) at x=(-?{_N}) with the initial condition y\((-?{_N})\)=(-?{_N}) and step size h=({_N})\. what is y\(\2\)", q):
        rhs, end, start, initial, h = m.groups()
        method = "Euler"
    elif m := re.fullmatch(rf"suppose .+?differential equation with the initial condition: d([yp])/dx=(.+?) and \1\((-?{_N})\)=(-?{_N})\. use euler's method to approximate \1\((-?{_N})\), using step of ({_N})", q):
        var, rhs, start, initial, end, h = m.groups()
        if var != "y" and "y" in rhs:
            return None
        rhs = re.sub(rf"{var}(?![a-z])", "y", rhs)
        method = "Euler"
    elif m := re.fullmatch(rf"use the runge-kutta method with h=({_N}) to find approximate values (?:of|for) the solution of (?:the initial value problem )?(.+?) with y\((-?{_N})\)=(-?{_N})(?:\. what is y\((-?{_N})\)| at x=(-?{_N}))", q):
        h, equation, start, initial, end, other = m.groups()
        end = end or other
        lhs, rhs = equation.split("=")
        if lhs.endswith("*y'"):
            rhs = f"({rhs})/({lhs[:-3]})"
        elif lhs.startswith("y'"):
            rhs = f"({rhs})-({lhs[2:] or '0'})"
        else:
            return None
        method = "RK4"
    else:
        return None
    x0, target, step = map(F, (start, end, h))
    if target < x0:
        step = -step
    steps = (target - x0) / step
    if steps.denominator != 1 or not 1 <= steps <= 500:
        return None
    tree = _expression(rhs)
    def f(x, y):
        return _jet(tree, {"x":x, "y":y})[0]
    h, y = float(step), float(initial)
    for i in range(int(steps)):
        x = float(x0 + i * step)
        k1 = f(x, y)
        if method == "Euler":
            y += h * k1
        else:
            k2 = f(x + h / 2, y + h * k1 / 2)
            k3 = f(x + h / 2, y + h * k2 / 2)
            k4 = f(x + h, y + h * k3)
            y += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        if not math.isfinite(y) or abs(y) > 1e12:
            return None
    return _choose(c, "ode", f"{method} y'={rhs} from ({start},{initial}), {steps} steps of {step}", y)


def _root(q, c):
    if m := re.fullmatch(rf"use the birge-vieta method to find a real root correct to three decimals of the following equation: (.+?)=0, p=(-?{_N})", q):
        poly = _poly(m[1])
        if any(k.strip("x") for k in poly):
            return None
        terms = [float(poly.get("x" * k, 0)) for k in range(max(map(len, poly)), -1, -1)]
        p = float(m[2])
        for _ in range(50):
            value = slope = 0.
            for coeff in terms:
                slope = slope * p + value
                value = value * p + coeff
            if abs(value) < 1e-11 and abs(slope) > 1e-8:
                return _choose(c, "birge_vieta", f"Horner evaluation of {m[1]} starting at {m[2]}, residual {value}", p)
            p -= value / slope
            if not math.isfinite(p) or abs(p) > 1e6:
                break
    if m := re.fullmatch(r"given the following equation: (.+?)=0\. .+?smallest positive root\. use these to find the root correct to three decimal places with (regula-falsi|secant) method", q):
        expr, method = m.groups()
        tree = _expression(expr)
        if re.fullmatch(r"x *- *e\^\{-x\}", expr):
            proof = "positive derivative"
        else:
            p = _poly(expr)
            if any(k.strip("x") for k in p) or p.get("", 0) >= 0:
                return None
            signs = [v > 0 for k, v in sorted(p.items())]
            if signs != sorted(signs) or not signs[-1]:
                return None
            proof = "one coefficient sign change"
        def f(t):
            return _jet(tree, {"x":t})[0]
        lo, hi = 0., 1.
        while f(hi) < 0 and hi < 65536:
            hi *= 2
        if f(hi) < 0:
            return None
        for _ in range(80):
            a, b = f(lo), f(hi)
            x = (lo * b - hi * a) / (b - a)
            if x <= 0:
                return None
            if abs(f(x)) < 1e-11:
                return _choose(c, "positive_root", f"{proof}, {method} on {expr}, residual {f(x)}", x)
            if method == "secant":
                lo, hi = hi, x
            elif f(x) < 0:
                lo = x
            else:
                hi = x


def _sequence(q, c):
    if m := re.fullmatch(rf"a sequence of three real numbers forms an arithmetic progression with a first term of (-?{_N})\. if (-?{_N}) is added to the second term and (-?{_N}) is added to the third term, .+? form a geometric progression\. what is the (smallest|largest) possible value for the third term of the geometric progression", q):
        a, b, d = map(F, m.groups()[:3])
        # (a+r+b)^2=a(a+2r+d) implies (r+b)^2=a(d-2b).
        s = a * (d - 2 * b)
        if a and s >= 0:
            shift = math.sqrt(s) * (-1 if m[4] == "smallest" else 1) - b
            return _choose(c, "progressions", f"(step+{b})^2={s}, step={shift}", a + 2 * shift + d)
    if m := re.fullmatch(r"let \(x_n\) be a sequence defined by x_1=(\d+) and x_\{n\+1\}=(\d+) *\+ *(\d+)/\((\d+) *\+ *x_n\)\. if \(x_n\) converges, what must its limit be in decimals", q):
        initial, a, b, d = map(int, m.groups())
        if min(initial, a, b, d) > 0:
            root = (a - d + math.sqrt((a + d)**2 + 4 * b)) / 2
            return _choose(c, "fixed_point", f"positive root of (L-{a})(L+{d})={b}", root)
    if m := re.fullmatch(r"let x_1=(\d+) and x_\(n\+1\)=sqrt\((\d+)\+(\d+)x_n\) for all positive integers n\. if it is assumed that \{x_n\} converges, then lim x_n=", q):
        initial, a, b = map(int, m.groups())
        if a > 0:
            return _choose(c, "radical_fixed_point", f"nonnegative root of L^2={a}+{b}L", (b + math.sqrt(b * b + 4 * a)) / 2)
    if m := re.fullmatch(r"let f\(x\) be a function whose graph passes through the origin\. if f\((\d+)n\)=(.+?) *\+ *f\[\1\(n *- *1\)\] for every integer n, what is the value of f\((\d+)\)", q):
        n, r = divmod(int(m[3]), int(m[1]))
        p = _poly(m[2])
        if not r and 0 < n <= 10000 and all(not k.strip("n") for k in p):
            value = sum(v * i**len(k) for k, v in p.items() for i in range(1, n + 1))
            return _choose(c, "recurrence", f"starting at f(0)=0, sum {m[2]} from 1 to {n}", value)
    if m := re.fullmatch(r"the fibonacci sequence is the sequence (.+?) where each term is the sum of the previous two terms\. what is the remainder when the (\d+)\^\{\\mathrm\{th\}\} term of the sequence is divided by (\d+)", q):
        terms = [int(s) for s in re.findall(r"\d+", m[1])]
        n, mod = int(m[2]), int(m[3])
        if (2 <= len(terms) <= 20 and 1 <= n <= 10000 and mod > 0 and
                all(a + b == d for a, b, d in zip(terms, terms[1:], terms[2:]))):
            a, b = terms[:2]
            for _ in range(n - 1):
                a, b = b, a + b
            return _choose(c, "fibonacci", f"{n - 1} additions from {terms[:2]}, take remainder by {mod}", a % mod)
    if m := re.fullmatch(r"suppose (?:the )?sequence a_n satisfies 0<a_n<(\d+), and \(\1-a_n\)a_\{n\+1\}>(\d+)/(\d+) for all n, what is the limit of a_n as n goes to infinity", q):
        h, k = F(m[1]), F(m[2]) / F(m[3])
        if h > 0 and k == h * h / 4:
            return _choose(c, "squeeze", f"increasing since a(h-a)<={k}, bounded limit attains equality", h / 2)
    if m := re.fullmatch(rf"suppose lim_\{{n *-> *infty\}}a_n=(-?{_N}), what is the limit of \(a_1\+2a_2\+\.\.\.\+na_n\)/n\^2", q):
        return _choose(c, "weighted_average", f"weighted Cesaro limit {m[1]}, sum weights/n^2 tends to 1/2", F(m[1]) / 2)
    if m := re.fullmatch(r"what is the limit of the sequence a_n=(\d*)n/\(sqrt\{(\d*)n\^2 *\+ *(\d+)\}\)", q):
        a, b = int(m[1] or 1), int(m[2] or 1)
        if b > 0:
            return _choose(c, "normalization", f"cancel n and take {a}/sqrt({b})", a / math.sqrt(b))
    if m := re.fullmatch(r"what is the limit of \(n!\)\^\{1/n\}/(\d*)n as n goes to infinity(?:\? round the answer to the thousands decimal)?", q):
        k = int(m[1] or 1)
        return _choose(c, "stirling", f"log(n!)/n-log(n) tends to -1, divide by {k}", 1 / (k * math.e))


def _sums(q, c):
    if m := re.fullmatch(r"(?:find the sum of|evaluate the series s=) *\\sum_\{n=(\d+)\}\^\{infty\} *(.+)", q):
        start = int(m[1])
        if start > 1000:
            return None
        term = m[2].replace(" ", "")
        if p := re.fullmatch(r"\\frac\{(\d+)\}\{n\^2\+(\d+)n\+(\d+)\}", term):
            k, b, d = map(int, p.groups())
            delta = b * b - 4 * d
            gap = math.isqrt(delta)
            if gap and gap <= 1000 and gap * gap == delta:
                a = F(b - gap, 2)
                if a + start > 0:
                    total = sum(F(k, gap) / (a + start + i) for i in range(gap))
                    return _choose(c, "telescope", f"partial fractions with shift {a} and gap {gap}", float(total))
        if p := re.fullmatch(r"\(1/(e|\d+)\^n\+1/\(n\*\(n\+(\d+)\)\)\)", term):
            base = float(_value(p[1]))
            gap = int(p[2])
            if base > 1 and start > 0 and 0 < gap <= 1000:
                result = base**(-start) / (1 - 1 / base) + sum(F(1, gap * (start + i)) for i in range(gap))
                return _choose(c, "geometric_telescope", f"geometric ratio 1/{base}, telescope with gap {gap}", result)
        if p := re.fullmatch(r"\\frac\{(\d+)\}\{(\d+)\^n\}", term):
            k, b = map(int, p.groups())
            if b > 1:
                return _choose(c, "geometric", f"initial {k}/{b}^{start}, ratio 1/{b}", F(k, b**start) / (1 - F(1, b)))
    if m := re.fullmatch(r"what is the value of \\prod_\{n=(\d+)\}\^\{infty\}\(1\+\((.+)\)\^\{2\^n\}\)", q):
        start = int(m[1])
        x = _number(m[2])
        if abs(x) < 1 and start <= 10 and max(x.numerator.bit_length(), x.denominator.bit_length()) <= 64:
            return _choose(c, "binary_product", f"multiply by (1-x^(2^{start})) to telescope, x={x}", 1 / (1 - x**(2**start)))
    if m := re.fullmatch(r"what is the value of (.+?)\*\\prod_\{k=1\}\^\{infty\} *\\frac\{\(2\*k\)\^2\}\{\(2\*k-1\)\(2\*k\+1\)\}", q):
        return _choose(c, "wallis", f"Wallis product pi/2 times {m[1]}", _value(m[1]) * math.pi / 2)
    if m := re.fullmatch(rf"x=(-?{_N})\. what is the value of x\*\\prod_\{{n=1\}}\^(?:infty|\{{infty\}})\(1-\\frac\{{x\^2\}}\{{n\^2 pi\^2\}}\)/sin\(x\)", q):
        if abs(math.sin(float(m[1]))) > 1e-8:
            return _choose(c, "sine_product", f"Euler sine product equals sin({m[1]}) before division", 1)
    if m := re.fullmatch(r"sum the series \\sum_\{m=1\}\^\{infty\} \\sum_\{n=1\}\^\{infty\}\\frac\{m\^2 n\}\{(\d+)\^m\(n\1\^m\+m\1\^n\)\}", q):
        b = int(m[1])
        if b > 1:
            return _choose(c, "symmetric_sum", f"swap m,n then average, giving half the square of sum n/{b}^n", float(F(b, (b - 1)**2)**2 / 2))


def _simpson(f, a, b, n):
    if not 2 <= n <= 1024 or n % 2:
        raise ValueError
    h = (b - a) / n
    return h / 3 * math.fsum((1 if i in (0, n) else 4 if i % 2 else 2) * f(a + i * h) for i in range(n + 1))


def _integrals(q, c):
    if m := re.fullmatch(r"using n=(\d+) approximate the value of \\int_\{(-?\d+)\}\^(-?\d+) (.+?) dx using the simpson's rule", q):
        n, a, b, expr = m.groups()
        tree = _expression(expr)
        x = _simpson(lambda t:_jet(tree, {"x":t})[0], int(a), int(b), int(n))
        return _choose(c, "simpson", f"{n} intervals on [{a},{b}], integrand {expr}", x)
    if m := re.fullmatch(r"(?:what is|compute|evaluate|find) \\int_\{?(-?\d+)\}?\^\{?(-?\d+)\}? (.+?) *dx", q):
        a, b = F(m[1]), F(m[2])
        p = _poly(m[3])
        if any(k.strip("x") for k in p):
            return None
        total = sum(v * (b**(len(k) + 1) - a**(len(k) + 1)) / (len(k) + 1) for k, v in p.items())
        return _choose(c, "definite", f"power rule on {p} over [{a},{b}]", float(total))
    if m := re.fullmatch(r"find \\int_\{(-?\d+)\}\^\{(sqrt\{\d+\}|\d+)\} \\frac\{dx\}\{(\d+)\+x\^2\}", q):
        a, b, d = int(m[1]), float(_value(m[2])), math.sqrt(int(m[3]))
        return _choose(c, "arctangent", f"atan(x/{d})/{d} between {a} and {b}", (math.atan(b / d) - math.atan(a / d)) / d)
    if m := re.fullmatch(r"([a-z])\(z\)=\\int_([0-9])\^([0-9]) (e\^\{-[zt0-9^ *]+\}) dt, what is \1'\((-?\d+)\)", q):
        a, b, expr, z = int(m[2]), int(m[3]), m[4], int(m[5])
        tree = _expression(expr)
        def derivative(t):
            return _jet(tree, {"z":z, "t":t}, "z", 1)[1]
        u, v = [_simpson(derivative, a, b, k) for k in (256, 512)]
        if abs(u - v) < 1e-8:
            return _choose(c, "differentiate_integral", f"under integral sign at z={z}, Simpson 256/512 gives {u}, {v}", v)
    if m := re.fullmatch(r"what is the value of \\int_\{0\}\^pi \(sin\((\d+)\*x/2\)/sin\(x/2\)\)\^2dx(?:\? round .+)?", q):
        n = int(m[1])
        return _choose(c, "fourier_norm", f"squared modulus of {n} complex exponentials, orthogonality on [-pi,pi], halve by evenness", n * math.pi)
    if m := re.fullmatch(r"what is the value of \\int_\{-infty\}\^\{\+?infty\} sin\((\d+)\*t\)\*sin\(t/(.+?)\)/t\^2 dt", q):
        a, b = int(m[1]), 1 / float(_value(m[2]))
        if b > 0:
            return _choose(c, "sinc", f"Parseval overlap of frequency intervals of radii {a} and {b}", math.pi * min(a, b))
    if m := re.fullmatch(r"compute the real integral i=\\int_\{-infty\}\^\{\+?infty\} 1/\(x\^2 *\+ *(\d+)\)\^(\d+) dx", q):
        a, n = int(m[1]), int(m[2])
        if a > 0 and 1 <= n <= 40:
            result = math.pi / math.sqrt(a) * math.prod((2 * k - 1) / (2 * k * a) for k in range(1, n))
            return _choose(c, "rational_integral", f"start pi/sqrt({a}) then reduce power {n} by parts", result)
    if m := re.fullmatch(r"what is the value of the integral \\int_0\^\{pi/2\} 1/\(1\+\(tan\(x\)\)\^\{(.+?)\}\) dx", q):
        k = _value(m[1])
        return _choose(c, "reflection", f"tan(x)^{k} inverts under x -> pi/2-x, paired integrands sum to one", math.pi / 4)
    if m := re.fullmatch(r"what is the value of the integral \\int_(\d+)\^(\d+) \\frac\{sqrt\{log\((\d+)-x\)\}\}\{sqrt\{log\(\3-x\)\}\+sqrt\{log\(x\+(\d+)\)\}\} dx", q):
        a, b, d, e = map(int, m.groups())
        if a < b and a + b == d - e and a + e >= 1:
            return _choose(c, "reflection", f"substitution x->{a + b}-x interchanges numerator and complement", (b - a) / 2)
    if m := re.fullmatch(r"what is the value of \\int_([a-z])\^([a-z]) \\frac\{dx\}\{sqrt\{\(x-\1\)\(\2-x\)\}\}(?:\? round .+)?", q):
        if m[1] != m[2]:
            return _choose(c, "arcsine", f"assuming {m[1]}<{m[2]}, map interval to [-1,1] then use arcsin", math.pi)
    if m := re.fullmatch(r"compute \\int_\{\|z\|=(\d+)\} z\^(\d+) sin\(1/z\) dz\. the answer is ai with i denoting the imaginary unit, what is a", q):
        r, n = map(int, m.groups())
        if r > 0 and n <= 20:
            residue = 0 if n % 2 else (-1)**(n//2) / math.factorial(n + 1)
            return _choose(c, "residue", f"coefficient of z^-1 from sine term {n + 1}, positive orientation", 2 * math.pi * residue)
    if m := re.fullmatch(r"compute \\int_\{\|z\|=(\d+)\} \((.+?)\)/\(z\*\(z *- *(\d+)\)\) dz\. the answer is ai with i denoting the imaginary unit, what is a", q):
        radius, k = int(m[1]), int(m[3])
        if radius > 0 and radius != k and k:
            p = _poly(m[2])
            if not any(t.strip("z") for t in p):
                residue = -p.get("", 0) / k
                if k < radius:
                    residue += sum(v * k**len(t) for t, v in p.items()) / k
                return _choose(c, "simple_poles", f"residue sum {residue} within radius {radius}, positive orientation", 2 * math.pi * residue)


def _rectangles(q, c):
    if m := re.fullmatch(r"compute the integral \\iint_([a-z]) (.+?) da, where \1 is the rectangle defined by (-?\d+) <=x <=(-?\d+) and (-?\d+) <=y <=(-?\d+)", q):
        p = _poly(m[2])
        a, b, d, e = map(F, m.groups()[2:])
    elif m := re.fullmatch(r"compute the double integrals over indicated rectangles \\iint\\limits_\{r\}\{\{(.+?)\\,da\}\}, r=\[(-?\d+), *(-?\d+)\] \\times \[(-?\d+), *(-?\d+)\]", q):
        p = _poly(m[1].replace("{", "(").replace("}", ")"))
        a, b, d, e = map(F, m.groups()[1:])
    else:
        p = None
    if p is not None and a < b and d < e and all(not k.strip("xy") for k in p):
        def part(lo, hi, n):
            return (hi**(n + 1) - lo**(n + 1)) / (n + 1)
        value = sum(v * part(a, b, k.count("x")) * part(d, e, k.count("y")) for k, v in p.items())
        return _choose(c, "rectangle", f"product of monomial integrals on [{a},{b}] x [{d},{e}]", float(value))
    if m := re.fullmatch(rf"let rectangle r=\[(-?{_N}), *(-?{_N})\]\*\[(-?{_N}), *(-?{_N})\]\. calculate the riemann sum s_\{{(\d+),(\d+)\}} for \\int \\int_\{{r\}} (.+?) da for the integral, using the (lower|upper)-(left|right) vertex of rectangles as sample points", q):
        a, b, d, e = map(F, m.groups()[:4])
        n, k = int(m[5]), int(m[6])
        if 0 < n * k <= 5000 and a < b and d < e:
            dx, dy = (b - a) / n, (e - d) / k
            tree = _expression(m[7])
            value = sum(_jet(tree, {"x":a + (i + (m[9] == "right")) * dx, "y":d + (j + (m[8] == "upper")) * dy})[0]
                        for i in range(n) for j in range(k)) * dx * dy
            return _choose(c, "riemann", f"{n} by {k} partition of area elements {dx}*{dy}, {m[8]}-{m[9]}", value)
    if m := re.fullmatch(r"suppose i=\[0,(\d+)\]\\times\[0,(\d+)\], where exp is the exponential function\. what is the numeric of the double integral of the function f\(x,y\)=x\*y\^3 exp\^\{x\^2\+y\^2\} over i", q):
        a, b = map(int, m.groups())
        v = math.expm1(a * a) * ((b * b - 1) * math.exp(b * b) + 1) / 4
        return _choose(c, "separable_exp", f"substitute x^2 and y^2, integrate e^u and v e^v through {a * a} and {b * b}", v)


def _limits(q, c):
    s = q.replace(" ", "").replace(r"\lim", "lim")
    if m := re.fullmatch(r".*?lim_\{x->0\}\\frac\{(.+)\}\{x\^(\d+)\}(?:bothways)?", s):
        n = int(m[2])
        if 1 <= n <= 6 and (s.startswith(("showthat", "usingtaylor", "whatis", "evaluate", "lim_"))):
            jet = _jet(_expression(m[1]), {"x":0}, "x", n)
            if not any(jet[:-1]):
                return _choose(c, "taylor_limit", f"lower coefficients vanish, degree {n} coefficient of {m[1]}", jet[-1])
    if m := re.fullmatch(r"lim_\{x->c\}\(\((.+)\)/\(x-c\)\)exists\.whatisthevalueofc", s):
        p = _poly(m[1])
        if not p.keys() - {"", "x", "xx"} and "xx" in p:
            a, b, d = p["xx"], p.get("x", 0), p.get("", 0)
            delta = b * b - 4 * a * d
            if delta > 0:
                roots = sorted((-b + sign * math.sqrt(delta)) / (2 * a) for sign in (-1, 1))
                def pair(t):
                    return sorted(map(_value, t.strip("[]").split(","))) == roots
                return _choose(c, "removable", f"numerator must vanish at c: {p}", roots, test=pair)
    if m := re.fullmatch(r"lim_\{x->(-?\d+)\}\(1/\(x-\1\)-c/\((.+?)\)\)exists\.whatisthevalueofc", s):
        y, d = _jet(_expression(m[2]), {"x":m[1]}, "x", 1)
        if not y and d:
            return _choose(c, "residue_cancel", f"simple pole terms cancel for c=derivative of {m[2]} at {m[1]}", d)
    if m := re.fullmatch(r"whatislim_\{x(?:->|o)(\d+)\}\(\(x-\1\)/\(sqrt\{x\}-(\d+)\)\)", s):
        a, b = map(int, m.groups())
        if a == b * b and b:
            return _choose(c, "conjugate", f"rationalize to sqrt(x)+{b}", 2 * b)
    if m := re.fullmatch(r"whatislim_\{x->0\}\(x\\lfloor(-?\d+)/x(?:\\r)?floor\)", s):
        return _choose(c, "floor", f"error relative to {m[1]} bounded by |x|", int(m[1]))
    if re.fullmatch(r"lim_\{x->([a-z0-9])\}\|([a-z])\(x\)\|=0\.whatislim_\{x->\1\}\2\(x\)", s):
        return _choose(c, "absolute", "zero absolute-value limit implies zero limit by squeeze", 0)
    if m := re.fullmatch(r"whatislim_\{x->0\}\(csc\((\d*)x\)-cot\(\1x\)\)", s):
        if m[1] != "0":
            return _choose(c, "half_angle", "csc(u)-cot(u) = tan(u/2) near zero", 0)
    if m := re.fullmatch(r"whatislim_\{x->(-?\d+)\}\(\(x-\1\)(sin|cos)\((?:\(pi\)|\d+)/\(x-\1\)\)\)?", s):
        return _choose(c, "oscillation", f"bounded trigonometric factor times x-{m[1]}", 0)
    if m := re.fullmatch(r"whatislim_\{x->(.+?)\}\(cos\(x\)(cos|sin)\(tan\(x\)\)\)", s):
        point = float(_value(m[1]))
        if abs(math.cos(point)) < 1e-12:
            return _choose(c, "oscillation", f"bounded factor times cos(x) vanishing at {point}", 0)
    if m := re.fullmatch(r"whatisthelimitof\((\d+)n\)!!/\(\1n\+1\)!!asngoestoinfinity", s):
        if int(m[1]) > 0:
            return _choose(c, "wallis_ratio", "successive even/odd double factorial ratio decays as n^(-1/2)", 0)
    if m := re.fullmatch(r"whatisthelimitof(.+?)\*sqrt\{n\}\\int_0\^1\(1-x\^2\)\^ndxasngoestoinfinity", s):
        return _choose(c, "gaussian_limit", "rescale by sqrt(n), dominated by exp(-t^2) on positive half-line", _value(m[1]) * math.sqrt(math.pi) / 2)


def _functions(q, c):
    if m := re.fullmatch(r"(?:what is|find) the (?:absolute )?(minimum|maximum)(?: value)? of (?:the )?(?:function |expression )?(?:f\(x,y\)=)?(.+?)(?: as a function defined on r\^3)?,? subject to the constraint (.+?) *(<)?=(\d+)", q):
        obj = _poly(m[2])
        weight = _poly(m[3])
        radius = F(m[5])
        direction = -1 if m[1] == "minimum" else 1
        axes = {k[0] for k in weight if len(k) == 2 and k[0] == k[1]}
        if not axes or len(axes) != len(weight) or min(weight.values()) <= 0:
            return None
        if obj.keys() <= axes:
            norm = sum(v * v / weight[k + k] for k, v in obj.items())
            return _choose(c, "support", f"weighted Cauchy-Schwarz, squared dual norm {norm}, squared radius {radius}", direction * math.sqrt(norm * radius))
        if obj.keys() <= weight.keys():
            ratios = [obj.get(k, 0) / v for k, v in weight.items()]
            if m[4]:
                ratios.append(0)
            return _choose(c, "quadratic_ratio", f"extreme weighted coefficient ratio from {ratios}", radius * direction * max(direction * x for x in ratios))
    if m := re.fullmatch(r"the domain of the function [a-z]\(x\)=sqrt\{(\d+)-x\^2\}\+sqrt\{-\(x-(-?\d+)\)\} is an interval of what width", q):
        a, b = math.sqrt(int(m[1])), int(m[2])
        if b >= - a:
            return _choose(c, "radical_width", f"intersect [-{a},{a}] with x<={b}", min(a, b) + a)
    if m := re.fullmatch(r"what is the domain of the function [a-z]\(x\)=\\frac\{(.+?)\}\{sqrt\{(.+?)\}\}", q):
        num, p = _poly(m[1]), _poly(m[2])
        if any(k.strip("x") for k in num) or p.keys() - {"xx", "x", ""} or p["xx"] <= 0:
            return None
        a, b, d = (p.get(k, 0) for k in ("xx", "x", ""))
        disc = b * b - 4 * a * d
        if disc > 0:
            lo, hi = [(-b + sign * math.sqrt(disc)) / (2 * a) for sign in (-1, 1)]
            def valid(s):
                s = s.replace("infty", "inf").replace(r"\cup", "u").replace(" ", "")
                match = re.fullmatch(r"\(-inf,([^,]+)\)u\(([^,]+),inf\)", s)
                return bool(match) and _agree(match[1], lo) and _agree(match[2], hi)
            return _choose(c, "domain", f"strict positivity of radicand {p} outside roots", (lo, hi), test=valid)
    if m := re.fullmatch(r"what is the range of the function y=(-?\d+) *([+-]) *(\d+)\*(?:sin|cos)\((.+)\)", q):
        a, r = int(m[1]), int(m[3])
        phase = _poly(m[4].replace("pi", "0"))
        if phase.keys() - {"x", ""} or "x" not in phase:
            return None
        def bounds(s):
            left, right = s.split(" ≤ y ≤ ")
            return _number(left) == a - r and _number(right) == a + r
        return _choose(c, "amplitude", f"nonconstant linear phase, center {a} amplitude {r}", (a - r, a + r), test=bounds)
    if m := re.fullmatch(r"what is the range of the function [a-z]\(x\)=\\frac\{(-?\d+)\}\{(.+?)\}\? express your answer in interval notation", q):
        p = _poly(m[2])
        if int(m[1]) and "x" in p and not p.keys() - {"x", ""}:
            def covers(s):
                s = s.replace("infty", "inf").replace(r"\cup", "u").replace(" ", "")
                return s == "(-inf,0)u(0,inf)"
            return _choose(c, "reciprocal", "nonzero constant over nonconstant affine expression omits only 0", "R minus zero", test=covers)
    if m := re.fullmatch(r"if f\((\d+)x\)=(.+?) and f\(g\((\d+)\)\)=(-?\d+), then (\d+)\*g\(\3\)=", q):
        p = _poly(m[2])
        if int(m[1]) and not p.keys() - {"x", ""}:
            t = (F(m[4]) - p.get("", 0)) / p["x"]
            return _choose(c, "nested_affine", f"solve {m[2]}={m[4]} for x, g({m[3]})={m[1]}*x", F(m[5]) * F(m[1]) * t)


def infer(question: str, choices:tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not isinstance(choices, (tuple, list))
            or not 2 <= len(choices) <= 26 or not all(isinstance(x, str) and x.strip() for x in choices)):
        return None
    if len(question) > 470 or any(len(s) > 180 for s in choices):
        return None
    q = _clean(question)
    if not re.search(r"\b(?:runge-kutta|euler|sequence|series|term|approximation|root|integral|function|differential|derivative|converges|graph|limit)\b|[xyz]\)|\\(?:lim|int|iint|prod|sum)|\w+'\(", q):
        return None
    if re.search(r"\d{14}|\b(?:not|except|excluding|without|false|incorrect)\b", q):
        return None
    c = tuple(map(_clean, choices))
    for solver in (_derivatives, _ode, _root, _sequence, _sums, _integrals, _rectangles, _limits, _functions):
        try:
            if result:=solver(q, c):
                return result
        except _BAD:
            continue
    return None
