# SPDX-License-Identifier: Apache-2.0
"""Small real/rational matrices and vectors with checkable exact witnesses."""
from __future__ import annotations

from fractions import Fraction as F
import math
import re

from mmlu_algebra import _INVALID, _number, _op, _poly, _scalar
from mmlu_discrete import _det


_VEC = r"(\([^()]+\)|\[[^\[\]]+\])"
_ASK = r"(?:find|compute|evaluate|what is|determine) (?:the )?"


def _choose(c, tag, proof, result, parse=_number, *, reject_ties=False):
    hits = []
    for i, s in enumerate(c):
        try:
            if parse(s) == result:
                hits.append(i)
        except _INVALID:
            pass
    if reject_ties and len(hits) > 1:
        raise ValueError
    if len(hits) == 1:
        return hits[0], "linear_" + tag, proof, str(result)
    return None


def _vec(s, parse=_number):
    s = s.strip()
    if (s[0], s[-1]) not in (("(", ")"), ("[", "]")) or not 1 <= s.count(",") <= 7:
        raise ValueError
    return tuple(parse(t.strip()) for t in s[1:-1].split(","))


def _array(s, parse=_number):
    if m := re.fullmatch(r"\(?\\begin\{array\}\{([rlc]{1,8})\}(.+)\\end\{array\}\)?", s):
        if s.startswith("(") != s.endswith(")"):
            raise ValueError
        a = [tuple(parse(x.strip()) for x in row.split("&")) for row in re.split(r"\\{1,2}", m[2])]
        if any(len(row) != len(m[1]) for row in a):
            raise ValueError
    elif re.fullmatch(r"\[\[.+\]\]|\(\(.+\)\)", s):
        a = [_vec(row, parse) for row in re.split(r"(?<=[\])]) *, *(?=[\[(])", s[1:-1])]
    else:
        raise ValueError
    if not 1 <= len(a) <= 16 or len(set(map(len, a))) != 1:
        raise ValueError
    return a


def _dot(v, w):
    return sum(x * y for x, y in zip(v, w, strict=True))


def _image(columns, x):
    return tuple(_dot(row, x) for row in zip(*columns, strict=True))


def _reduce(a, b=None):
    """Rank and solution if the entire rectangular system is consistent and unique."""
    n = len(a[0])
    m = [list(row) + [0 if b is None else b[i]] for i, row in enumerate(a)]
    if any(len(row) != n + 1 for row in m) or b is not None and len(b) != len(a):
        raise ValueError
    r = 0
    for j in range(n):
        k = next((i for i in range(r, len(m)) if m[i][j]), None)
        if k is None:
            continue
        m[k], m[r] = m[r], m[k]
        m[r] = [F(x, m[r][j]) for x in m[r]]
        for i, row in enumerate(m):
            if i != r and row[j]:
                m[i] = [x - row[j] * v for x, v in zip(row, m[r])]
        r += 1
    answer = None
    if b is not None and r == n and not any(row[-1] for row in m[r:]):
        answer = tuple(row[-1] for row in m[:r])
        if tuple(_dot(row, answer) for row in a) != tuple(b):
            raise ValueError
    return r, answer


def _minimal(a):
    """First dependence among vec(I), vec(A), ..., vec(A^n)."""
    n = len(a)
    power = [tuple(int(i == j) for j in range(n)) for i in range(n)]
    columns = []
    for d in range(n + 1):
        v = [x for row in power for x in row]
        if d:
            _, coeffs = _reduce(list(zip(*columns)), [-x for x in v])
            if coeffs is not None:
                return (*coeffs, F(1))
        columns.append(v)
        power = [_image(a, row) for row in power]
    raise ValueError


def _matrices(q, c):
    if m := re.fullmatch(_ASK + r"(rank|row rank|column rank) of (?:the )?(?:following )?"
                         r"matrix[?:]? *(?:[a-z] *= *)?(.+)", q):
        a = _array(m[2])
        rank, _ = _reduce(a)
        return _choose(c, "rank", f"row reduction gives {rank} independent pivots", rank)
    if m := re.fullmatch(r"(?:for (?:the )?)?matrix ([a-z]) *= *(.+?)[,.] ((?:suppose|let|what|find|compute|determine|evaluate) .+)", q):
        a = _array(m[2])
        if re.fullmatch(_ASK + r"(?:its )?row rank and column rank", m[3]):
            rank, _ = _reduce(a)
            return _choose(c, "ranks", f"{rank} pivots; row rank equals column rank", (rank, rank), _vec)
        op = re.fullmatch(r"(?:let|suppose) ([a-z]) (?:is|be) the minimal polynomial of "
                          + m[1] + r"\. " + _ASK + r"\1\((-?\d{1,6})\)", m[3])
        if op and len(a) == len(a[0]) <= 5 and all(abs(x) <= 10000 for row in a for x in row):
            poly = _minimal(a)
            v = int(op[2])
            return _choose(c, "minimal", f"first monic dependence of matrix powers {poly} at {v}",
                           sum(b * v**k for k, b in enumerate(poly)))
    if m := re.fullmatch(r"if ([a-z]) is (?:the |a )?(.+?), and ([a-z]) is (?:the |a )?(.+?), "
                         + _ASK + r"(?:value of the sum )?det *\1 *([+-]) *det *\3", q):
        ds = []
        if m[1] == m[3]:
            return None
        for desc in (m[2], m[4]):
            match = re.fullmatch(r"([1-5]) (?:by|x|×) \1 matrix whose \(i, *j\) entry is (?:equal to )?(.+)", desc)
            if not match:
                return None
            indices = range(1, 1 + int(match[1]))
            a = [[_scalar(_poly(match[2], dict(i=i, j=j))) for j in indices] for i in indices]
            ds.append(_det(a))
        return _choose(c, "entries", f"1-based entry formulas; determinants {ds[0]} {m[5]} {ds[1]}",
                       ds[0] + ds[1] if m[5] == "+" else ds[0] - ds[1])
    return None


def _maps(q, c):
    # Infer the system size from the equations and listed unknowns.
    # Require all equations to hold even when the introductory count is wrong.
    if m := re.fullmatch(r"(?:for (?:the )?(?:\w+ )?linear equations |solve )(.+?) (?:with|iwth) variables "
                         r"([a-z, ]+)(?:\. use cramer's rule to solve (?:these )?(?:\w+ )?variables)?", q):
        variables = re.split(r",? and |, *", m[2])
        equations = re.split(r" and |, *", m[1])
        if (len(set(variables)) != len(variables) or not 2 <= len(equations) == len(variables) <= 5
                or any(len(v) != 1 for v in variables)):
            return None
        a, b = [], []
        for equation in equations:
            left, right = equation.split("=")
            p = _op(_poly(left), "-", _poly(right))
            if p.keys() - set(variables) - {""}:
                return None
            a.append(tuple(p.get(v, 0) for v in variables))
            b.append(-p.get("", 0))
        _, x = _reduce(a, b)
        if x:
            det = _det(a)
            nums = [_det([(*row[:j], y, *row[j + 1:]) for row, y in zip(a, b)]) for j in range(len(x))]
            if det and tuple(F(num, det) for num in nums) == x:
                return _choose(c, "cramer", f"{variables}: column determinants {nums}, determinant {det}", x, _vec)
    if m := re.fullmatch(r"let ([a-z]) *: *r\^2 *-> *r\^([2-8]) be (?:the |a )?linear transformation that maps "
                         rf"(?:the point )?{_VEC} to {_VEC} and (?:the point )?{_VEC} to {_VEC}\. "
                         rf"then \1 maps (?:the point )?{_VEC} to", q):
        v, u, w, z, t = map(_vec, m.groups()[2:])
        if len(v) == len(w) == len(t) == 2 and len(u) == len(z) == int(m[2]):
            _, x = _reduce(list(zip(v, w)), t)
            if x:
                return _choose(c, "image", f"apply basis coefficients {x} to both images", _image((u, z), x), _vec)
    if m := re.fullmatch(_ASK + r"orthogonal projection of (.+?) onto (?:the )?subspace of r\^([2-8]) "
                         r"spanned by (.+)", q):
        n = int(m[2])
        if unit := re.fullmatch(r"(-?\d*)e_([1-8])", m[1]):
            if int(unit[2]) > n:
                return None
            t = tuple(int(unit[1] or 1) * int(i + 1 == int(unit[2])) for i in range(n))
        else:
            t = _vec(m[1])
        columns = [_vec(x) for x in re.split(r",? and |(?<=[\])]), *", m[3])]
        if len(t) != n or not 1 <= len(columns) <= n or any(len(v) != n for v in columns):
            return None
        gram = [[_dot(v, w) for w in columns] for v in columns]
        _, x = _reduce(gram, [_dot(v, t) for v in columns])
        if x:
            return _choose(c, "projection", f"solve B^T B x=B^T t; x={x}", _image(columns, x), _vec)
    return None


def _basis(q, c):
    # Bind the ordered bases, columns and requested coordinate conversion.
    # Extra assertions before the basis definitions can change consistency.
    declaration = r"([a-z]\w*) *= *\{([\w, ]+)\} is (?:a|another) basis of ([a-z])"
    header = re.match(
        r"(?:(?:suppose |let )?([a-z]) (?:is|be) a (?:finite-dimensional )?vector space"
        r"(?: (?:on|over) [a-z])?\. )?" + declaration + r"[,.;] " + declaration +
        r"\. (?:suppose )?(?:the )?", q)
    if not header:
        return None
    space, first, a, w, second, b, other_space = header.groups()
    if w != other_space or (space and space != w) or first == second:
        return None
    names = {first: [s.strip() for s in a.split(",")], second: [s.strip() for s in b.split(",")]}
    n = len(names[first])
    if not 2 <= n <= 6 or any(
            len(basis) != n or len(set(basis)) != n or
            any(not re.fullmatch(r"[a-z]\w*", item) for item in basis)
            for basis in names.values()):
        return None
    m = re.fullmatch(r"coordinates of ([\w, ]+) under (\w+) are (.+?)\. (?:suppose )?the coordinate of "
                     r"(\w+)(?:\\in ([a-z]))? under (\w+) is " + _VEC +
                     r"\. what is the coordinate of \4 under (\w+)", q[header.end():])
    if not m or m[2] not in names or (m[5] and m[5] != w) or {m[6], m[8]} != names.keys():
        return None
    other, = names.keys() - {m[2]}
    source, target = names[m[2]], names[other]
    if target != [s.strip() for s in m[1].split(",")]:
        return None
    columns, labels = [], []
    for item in re.split(r"(?<=[\])]), *", m[3]):
        label, sep, vector = item.partition("=")
        if sep:
            labels.append(label.strip())
        columns.append(_vec(vector if sep else item))
    if labels and labels != target:
        # A distinct coordinate family c_i may describe vectors b_i.
        # Require a one-to-one index match in the stated order.
        if len(labels) != n or set(labels) & (set(source) | set(target) | {m[4], first, second, w}):
            return None
        pairs = [re.fullmatch(r"([a-z]+)_(\d+)", t) for t in target + labels]
        if (not all(pairs) or len({p[1] for p in pairs[:n]}) != 1
                or len({p[1] for p in pairs[n:]}) != 1
                or any(pairs[i][2] != pairs[n+i][2] for i in range(n))):
            return None
    v = _vec(m[7])
    if len(columns) != n or len(v) != n or any(len(t) != n for t in columns):
        return None
    # A named basis vector already has known coordinates. Its name cannot
    # be reused to supply an inconsistent column or query vector.
    known = {name: tuple(int(i == j) for j in range(n)) for i, name in enumerate(source)}
    for name, col in zip(target, columns):
        if name in known and known[name] != col:
            return None
        known[name] = col
    rank, x = _reduce(list(zip(*columns)), v)
    if rank != n:
        return None
    coords = v if m[6] == m[2] else _image(columns, v)
    if m[4] in known and coords != known[m[4]]:
        return None
    value = x if m[6] == m[2] else coords
    return _choose(c, "basis", f"{other} columns expressed in {m[2]}; convert {m[6]} to {m[8]}", value, _vec)


def _bars(body):
    """In a square display without column separators accept one digit per cell."""
    rows = re.findall(r"\\vert([0-9 +\-]+)\\vert", body)
    if not 2 <= len(rows) <= 4 or re.sub(r"\\vert[0-9 +\-]+\\vert", "", body).strip():
        raise ValueError
    a = []
    for row in rows:
        digits = re.findall(r"[-+]?\d", row.replace(" ", ""))
        if len(digits) != len(rows) or "".join(digits) != row.replace(" ", ""):
            raise ValueError
        a.append(tuple(map(int, digits)))
    return a


def _display(q, c):
    if m := re.fullmatch(_ASK + r"(?:determinant|determinate)(?: of matrix ([a-z]) (?:\1 *= *))? *(.+)", q):
        a = _bars(re.sub(r"\\delta *= *", "", m[2]))
        return _choose(c, "cofactor", f"det by cofactor expansion of {a}", _det(a))
    if m := re.fullmatch(_ASK + r"(?:the)?eigen ?values *of (?:the )?matrices (.+)", q):
        parts = re.split(r"\(([a-d])\)", m[1])
        labels = parts[1::2]
        if parts[0] or not 2 <= len(labels) <= 4 or "".join(labels) != "abcd"[:len(labels)]:
            return None
        matrices = [_bars(t) for t in parts[2::2]]
        # Compare two polynomials of degree n at n+1 distinct points.
        def fingerprint(a):
            return tuple(_det([tuple((i == j) * x - v for j, v in enumerate(row))
                               for i, row in enumerate(a)]) for x in range(len(a) + 1))

        def proposed(s):
            clauses = s.removeprefix("eigenvalues are ").split(";")
            values = []
            for term, ordinal, a in zip(clauses, ("first", "second", "third", "fourth")[:len(labels)],
                                      matrices, strict=True):
                roots = term.strip().removesuffix(" for the " + ordinal + " matrix")
                roots = _vec("(" + roots + ")")
                if len(roots) != len(a):
                    raise ValueError
                values.append(tuple(math.prod(x - v for v in roots) for x in range(len(a) + 1)))
            return tuple(values)
        return _choose(c, "spectra", "compare det(xI-A) and root products with multiplicities at 0..n",
                       tuple(map(fingerprint, matrices)), proposed)
    return None


def _rounded(c, result, tag, proof):
    """A displayed decimal may be rounded or truncated to its last place."""
    def read(s):
        x = _number(s)
        if re.fullmatch(r"-?\d+\.\d+", s):
            scale = 10**len(s.split(".")[1])
            if x * scale in (round(result * scale), int(result * scale)) and abs(x - result) <= abs(result) / 100:
                return result
        return x
    return _choose(c, tag, proof, result, read, reject_ties=True)


def _stats(q, c):
    if m := re.fullmatch(r"(?:assuming )?x and y are both ([2-8])-d random variables?\. "
                         r"the covariance matrix of x *= *(.+?), *y *= *(.+) is (\w+)\. what is "
                         r"(?:the trace|(?:the )?sum(?:mation)? of the eigenvalues?) of \4", q):
        a, b = _array(m[2]), _array(m[3])
        n = len(a)
        if len(b) != n or n < 2 or len(a[0]) != len(b[0]) or len(a[0]) != int(m[1]):
            return None
        centered = sum(_dot(x, y) for x, y in zip(a, b)) - _dot(tuple(map(sum, zip(*a))),
                                                               tuple(map(sum, zip(*b)))) / F(n)
        # If both normalizations have candidates, the convention is underspecified.
        hits = []
        for d in (n, n - 1):
            value = centered / d
            proof = f"trace = eigenvalue sum; centered dot sum {centered} / divisor {d}"
            if hit := _rounded(c, value, "cov_trace", proof):
                hits.append(hit)
        if hits and len({r[0] for r in hits}) == 1:
            return hits[0]
    return None


def _identities(q, c):
    if m := re.fullmatch(r"(?:if |let )?([a-z]) and ([a-z]) are (?:both )?orthogonal (?:square )?matrices,? "
                         r"and det *\1 *= *- *det *\2[.,] " + _ASK + r"det\(\1 *\+ *\2\)", q):
        if m[1] != m[2]:
            return _choose(c, "orthogonal", "det(A+B)=det(A)det(I+A^TB)=det(B)det(I+B^TA); "
                           "inner determinants agree by transposition, outer signs differ", 0)
    if m := re.fullmatch(r"(?:both |let )?([a-z]),? (?:and )?([a-z]) (?:are|be) (n|[1-9])(?:-by-| x )\3 "
                         r"matrices with rank\(\1\) *= *\3, *rank\(\1 *\*? *\2\) *= *([0-9])\. "
                         + _ASK + r"rank\(\2\)", q):
        if m[1] != m[2] and (m[3] == "n" or int(m[4]) <= int(m[3])):
            return _choose(c, "rank_product", "full rank square left factor preserves rank", int(m[4]))
    if re.fullmatch(r"let i *!= *([a-hj-z]) *!= *-i, where i is the identity matrix and \1 is a real "
                         r"2 [x×] 2 matrix\. if \1 *= *\1\^(?:\(-1\)|-1), then the trace of \1 is", q):
        return _choose(c, "involution", "minimal polynomial divides (x-1)(x+1); both signs occur in dimension 2", 0)
    # Identity plus a rank-one update. Evaluate the component functions
    # explicitly rather than constructing a large matrix.
    if m := re.fullmatch(r"(?:suppose |let )?(?:the )?(\d{1,2})-by-\1 matrix ([a-z]) has the form: "
                         r"if i (?:\\neq|!=) j, \2_\{i,j\} *= *([a-z])_i *\* *([a-z])_j; if i *= *j, "
                         r"\2_\{i,j\} *= *1 *\+ *\3_i *\* *\4_j for all 1 *<= *i,j *<= *\1\. "
                         r"(?:here )?\3_i *= *([^,]+), *\4_i *= *(.+?)\. " + _ASK + r"determinant of \2", q):
        n = int(m[1])
        if m[3] == m[4] or not 1 <= n <= 32 or not re.fullmatch(r"[-+*/() i0-9.]+", m[5] + m[6]):
            return None
        prod = sum(_scalar(_poly(m[5], dict(i=i))) * _scalar(_poly(m[6], dict(i=i))) for i in range(1, n + 1))
        return _rounded(c, 1 + prod, "det_lemma", f"det(I+uv^T)=1+v^T u; {n} terms sum to {prod}")
    return None


def _components(s, variables=""):
    p = _poly(re.sub(r"(?<=[xyzt])([ijk])", r"*\1", s))
    axes = "ijk"
    result = [{}, {}, {}]
    for term, v in p.items():
        coord = "".join(t for t in term if t in axes)
        if len(coord) != 1 or set(term) - set(axes + variables):
            raise ValueError
        result[axes.index(coord)][term.replace(coord, "")] = v
    return result


def _derivative(p, var):
    return {k.replace(var, "", 1): k.count(var) * x for k, x in p.items() if var in k}


def _vectors(q, c):
    if m := re.fullmatch(r"if ([a-z]) *= *(.+?) and ([a-z]) *= *(.+?), " + _ASK + r"\(([a-z]), *\5\)", q):
        if m[1] == m[3] or m[5] not in (m[1], m[3]):
            return None
        a, b = _array(m[2], _poly), _array(m[4], _poly)
        if len(a) != len(b) or any(len(row) != 1 or row[0].keys() - {"", "i"} for row in a + b):
            return None
        v = a if m[5] == m[1] else b
        squares = [sum(x * x for x in row[0].values()) for row in v]
        return _choose(c, "hermitian", f"conjugate self-product; squared moduli {squares}", sum(squares))
    if m := re.fullmatch(_ASK + r"angle (?:\\phi )?between (?:([a-z]) *= *)?(.+?) and (?:([a-z]) *= *)?(.+?)"
                         r"(?: *\? \(caution: ([^?]+)\))?", q):
        if m[1] and m[1] == m[3]:
            return None
        if m[5] and re.search(r"\d|=|radians?|complement|supplement|instead|opposite", m[5]):
            return None
        u, v = (tuple(map(_scalar, _components(s))) for s in (m[2], m[4]))
        dot = _dot(u, v)
        norm = _dot(u, u) * _dot(v, v)
        theta = math.degrees(math.acos(float(dot) / math.sqrt(norm)))
        def angle(s):
            raw = s.removesuffix("°").strip()
            if not re.fullmatch(r"\d+(?:\.\d+)?", raw):
                raise ValueError
            if round(theta, len(raw.partition(".")[2])) == float(raw):
                return theta
            return None
        return _choose(c, "angle", f"arccos({dot}/sqrt({norm})) = {theta} degrees", theta, angle)
    if m := re.fullmatch(r"if r\(t\) *= *(.+?), " + _ASK + r"binormal vector(?: as \[xi, *yj, *zk\]"
                         r"\. what are x, *y, *z)?", q):
        p = _components(m[1], "t")
        if any(poly.keys() - {"", "t", "tt"} for poly in p):
            return None
        u, v = [poly.get("t", 0) for poly in p], [2 * poly.get("tt", 0) for poly in p]
        cross = tuple(u[i - 2] * v[i - 1] - u[i - 1] * v[i - 2] for i in range(3))
        sq = F(_dot(cross, cross))
        norm = F(math.isqrt(sq.numerator), math.isqrt(sq.denominator))
        if norm and norm * norm == sq:
            return _choose(c, "binormal", f"r' cross r'' is constant {cross}; norm {norm}",
                           tuple(x / norm for x in cross), _vec)
    if m := re.fullmatch(_ASK + r"scalar potential (?:function )?of (?:the )?vector (?:function |field )?"
                         r"([a-z])(?:: \1)? *= *(.+)", q):
        p = _components(m[2], "xyz")
        def gradient(s):
            f = _poly(re.sub(r" *[+-] *c$", "", s))
            if any(set(k) - set("xyz") for k in f):
                raise ValueError
            return [_derivative(f, i) for i in "xyz"]
        return _choose(c, "potential", "match all partial derivatives of a scalar potential to the field", p, gradient)
    return None



def _cycle(q, c):
    """A full cycle of independent vectors v_i - t*v_(i+1) loses one rank iff t^n=1."""
    given = re.match(r"(?:([a-z]) is a vector space over (?:the )?real(?: field)?(?: r)?\. )?"
                     r"(?:it is known that )?(?:the )?(real )?(?:vector group|vectors?) "
                     r"([\w, ]+) in ([a-z]) are linearly independent\. ", q)
    if not given or not (given[1] or given[2]) or (given[1] and given[1] != given[4]):
        return None
    ask = re.fullmatch(r"(?:find(?:ing)?|determine|compute) (?:the )?rank of (?:the )?vector group "
                       r"\{([^{}]+)\} for (.+?)(?: separately)?", q[given.end():])
    if not ask:
        return None
    basis = [s.strip() for s in given[3].split(",")]
    n = len(basis)
    if not 2 <= n <= 8 or len(set(basis)) != n or not all(re.fullmatch(r"[a-z]_\d", v) for v in basis):
        return None
    edges = {}
    for term in ask[1].split(","):
        m = re.fullmatch(r" *(\w+) *- *\\lambda *\*? *(\w+) *", term)
        if not m or m[1] not in basis or m[2] not in basis or m[1] in edges:
            return None
        edges[m[1]] = m[2]
    seen = set()
    k = basis[0]
    for _ in basis:
        seen.add(k)
        k = edges[k]
    if k != basis[0] or len(seen) != n:
        return None
    ranks = []
    for item in re.split(r",? and |, *", ask[2]):
        m = re.fullmatch(r"\\lambda *= *(.+)", item)
        if not m:
            return None
        if radical := re.fullmatch(r"\\sqrt\{(\d+)\}", m[1]):
            singular = int(radical[1]) == 1
        else:
            x = _number(m[1])
            singular = x == 1 or (x == -1 and n % 2 == 0)
        ranks.append(n - int(singular))
    return _choose(c, "cycle", f"one cycle of length {n}: nullity 1 iff lambda^{n}=1", tuple(ranks), _vec)


def _work(q, c):
    if not q.startswith("let ") or "constant unit force" not in q:
        return None
    m = re.fullmatch(r"let ([a-z]) be a constant unit force (?:that is )?parallel to (?:the )?vector "
                     + _VEC + r"(?: in xyz-space)?\. " + _ASK + r"work done by \1 (?:on a particle that moves )?"
                     r"along (?:the )?path (?:given by )?" + _VEC + r" between (?:time )?t *= *(-?\d+) "
                     r"and (?:time )?t *= *(-?\d+)", q)
    if not m:
        return None
    direction = _vec(m[2])
    if not any(direction):
        return None
    def at(t):
        return _vec(m[3], lambda s:_scalar(_poly(s, dict(t=F(t)))))
    diff = tuple(x - y for x, y in zip(at(m[5]), at(m[4]), strict=True))
    # Parallel alone doesn't specify orientation. Zero work is independent of it.
    if not _dot(direction, diff):
        return _choose(c, "perpendicular", f"endpoint displacement {diff} orthogonal to {direction}", 0)
    return None


def _partials(q, c):
    # Differentiate the polynomial part in u,v; E stands for exp(v), dE/dv=E.
    if "partial derivative" not in q or "vector" not in q:
        return None
    m = re.fullmatch(r"(?:using the definition of the )?partial derivative[s]? of (?:the )?vector,? "
                     r"find: (.+) where ([a-z]) *= *" + _VEC + r"(?:\(1\))?", q)
    if not m:
        return None

    def parse(s):
        if not re.fullmatch(r"(?:e\^v|[ uv0-9.^*/+-])+", s):
            raise ValueError
        return _poly(s.replace("e^v", "w"))

    def derivative(p, var):
        d = _derivative(p, var)
        if var == "v":
            d = _op(d, "+", {k:k.count("w") * x for k, x in p.items() if "w" in k})
        return d

    def parse_options(s):
        return tuple(_vec(v, parse) for v in re.split(r"(?<=\)), *", s))

    a = _vec(m[3], parse)
    result = []
    for part in re.split(r" ?\d\)", m[1].replace(" ", "")):
        if not part:
            continue
        op = part.translate(str.maketrans("", "", "[]()")).replace(r"\partial", "d")
        match = re.fullmatch(r"d(\^2)?" + m[2] + r"/d([uv])(?:d([uv]))?", op)
        if not match or bool(match[1]) != bool(match[3]):
            return None
        value = tuple(derivative(x, match[2]) for x in a)
        if match[3]:
            value = tuple(derivative(x, match[3]) for x in value)
        result.append(value)
    if result:
        return _choose(c, "partials", "componentwise power rule and d(exp(v))/dv=exp(v); w=exp(v)",
                       tuple(result), parse_options)
    return None


def _channel(q, c):
    if "channel matrix" not in q or "equally probable" not in q:
        return None
    prefix, data = q.split("channel matrix, ")
    mat, suffix = data.split(" assuming ")
    if not re.fullmatch(r"a (\w+) input (?:information )?channel with all \1 input symbols "
                        r"equally probable,? is defined by the ", prefix):
        return None
    if not re.fullmatch(r"(?:that )?a maximum-likelihood decision rule is used, " + _ASK +
                        r"error probability(?:, p_e,)? of (?:the )?channel", suffix):
        return None
    rows = re.findall(r"\\vert([0-9. ]+)\\vert", mat)
    if re.sub(r"\\vert[0-9. ]+\\vert", "", mat).strip():
        return None
    count = prefix.split()[1]
    n = len(rows)
    if not 2 <= n <= 6 or count not in (str(n), ("two", "three", "four", "five", "six")[n - 2]):
        return None
    a = []
    for row in rows:
        values = row.split() if len(row.split()) > 1 else re.findall(r"[01]\.\d", row)
        if "".join(values) != row.replace(" ", ""):
            return None
        p = tuple(map(F, values))
        if not p or sum(p) != 1:
            return None
        a.append(p)
    best = tuple(map(max, zip(*a, strict=True)))
    return _choose(c, "channel", f"equiprobable inputs: correct probability sum{best}/{n}", 1 - sum(best) / n)


def _clean(s):
    t = s.lower().replace("$", "").replace("−", "-").replace("’", "'")
    t = t.replace(r"\left", "").replace(r"\right", "").replace(r"^{\circ}", "°")
    t = t.replace(r"^\ding{217}", "").replace("̂", "")
    t = re.sub(r"\\\^\{\\([ijk])\}", r"\1", t)
    for _ in range(2):
        t = re.sub(r"\\(?:mathrm|mathbf|hat|vec)\{([a-z])\}", r"\1", t)
    return " ".join(t.split()).rstrip(" .?")


def infer(question: str, choices: tuple[str, ...]):
    if not 2 <= len(choices) <= 26 or len(question) > 1100 or any(len(s) > 500 for s in choices):
        return None
    if not re.search(r"matri[xc]|vector|linear |^solve .*variables|\\begin\{array|angle .*between|"
                     r"unit force|projection|\\vec|\\mathbf|determinant|\\vert|basis", question, re.I):
        return None
    q = _clean(question)
    if re.search(r"\b(?:not|except|false|cannot|modulo|finite field)\b", q):
        return None
    q = re.sub(r"[.?] return (?:the numeric(?:al value)?(?: without explanation)?|"
               r"(?:them|the answer|the \w+ (?:coordinate values|numbers)) as a list)$", "", q)
    c = tuple(map(_clean, choices))
    for solver in (_matrices, _maps, _basis, _display, _stats, _identities, _vectors,
                   _cycle, _work, _partials, _channel):
        try:
            answer = solver(q, c)
        except _INVALID:
            continue
        if answer:
            return answer
    return None
