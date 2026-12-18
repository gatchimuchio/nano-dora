# SPDX-License-Identifier: Apache-2.0
"""Planar incidence, coordinate geometry and sections of elementary solids.

Segment names are unoriented. Vertex order determines incidence and
correspondence, independently of the numerical values in the choices.
Lengths and polynomials are rational where possible. For irrational or
approximate quantities, require a unique match at displayed precision.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re

from mmlu_algebra import _poly, _scalar, _number, _op, _const

_N = r"(?:\d{1,9}(?:\.\d{1,9})?|\.\d{1,9})"
_POINT = rf"\( *(-?{_N}), *(-?{_N}) *\)"
_INVALID = (ValueError, IndexError, KeyError, ArithmeticError, TypeError)


def _clean(s):
    s = s.lower().replace("$", "").replace("–", "-").replace("−", "-")
    s = s.replace(r"^{\circ}", "°").replace("²", "^2").replace("³", "^3")
    s = s.replace(r"\pi", "π").replace(r"\angle", "∠").replace(r"\quad", " ")
    s = re.sub(r"\\mathrm\{~?([a-z0-9^-]+)\}", r"\1", s)
    s = re.sub(r"\^\{(-?[a-z0-9]+)\}", r"^\1", s)
    s = re.sub(r" *(=|\^|/) *", r"\1", s)
    s = re.sub(r"- +(?=\d)", "-", s)
    return " ".join(s.split()).rstrip(" .?")


def _match(c, rule, trace, value, parse=_number):
    matches = []
    for i, s in enumerate(c):
        try:
            if parse(s) == value:
                matches.append(i)
        except _INVALID:
            continue
    if len(matches) == 1:
        return matches[0], "geometry_" + rule, trace, str(value)


def _real(s):
    if m := re.fullmatch(r"(\d+)\+(.+sqrt.+)", s):
        return int(m[1]) + _real(m[2])
    if m := re.fullmatch(r"(-?\d*)\*?\\?sqrt(?:\{(\d+)\}|\((\d+)\))(?:/(\d+))?", s):
        coeff = -1 if m[1] == "-" else int(m[1] or "1")
        return coeff * math.sqrt(int(m[2] or m[3])) / int(m[4] or "1")
    # Rational multiples of pi, including TeX fractions.
    if "π" in s:
        p = _poly(s.replace("π", "p"))
        if set(p) == {"p"}:
            return p["p"] * math.pi
        raise ValueError
    return _number(s)


def _size(c, rule, trace, value, unit="", *, rounded=False):
    if not math.isfinite(value):
        return None
    def check(s):
        if unit and s.endswith(unit):
            s = s[:-len(unit)].strip()
        if unit.endswith(("^2", "^3")):
            s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
        x = _real(s)
        if isinstance(value, F) and isinstance(x, F) and not rounded:
            return x == value
        if math.isclose(x, value, rel_tol=1e-11, abs_tol=1e-12):
            return True
        if not re.fullmatch(rf"-?{_N}", s) or ("." not in s and not rounded):
            return False
        step = 10** - len(s.partition(".")[2])
        return abs(x - value) < min(step / 2 + 1e-12, abs(value) * .025)
    result = _match(c, rule, trace, True, check)
    if result:
        return (*result[:3], str(value))


def _edge(s):
    if not s.isalpha() or len(s) != 2 or s[0] == s[1]:
        raise ValueError
    return "".join(sorted(s))


def _sides(poly):
    if len(set(poly)) != len(poly) or len(poly) < 3:
        raise ValueError
    return [_edge(a + b) for a, b in zip(poly, poly[1:] + poly[:1])]


def _segments(text):
    """Collect assignments and equal-length chains, such as AB=BC=3."""
    lengths = {}
    pairs = []
    for clause in text.replace(", and ", ", ").split(", "):
        terms = clause.split("=")
        if len(terms) < 2:
            raise ValueError
        if re.fullmatch("[a-z]{2}", terms[-1]):
            edges = list(map(_edge, terms))
        else:
            edges = list(map(_edge, terms[:-1]))
            p = _poly(terms[-1])
            if any(len(k) > 1 for k in p):
                raise ValueError
            for e in edges:
                if lengths.setdefault(e, p) != p:
                    raise ValueError
        pairs.extend(zip(edges, edges[1:]))
    return lengths, pairs


def _linear(p):
    names = set(p) - {""}
    if len(names) != 1:
        raise ValueError
    name, = names
    if len(name) != 1:
        raise ValueError
    return {name: -p.get("", F(0)) / p[name]}


def _evaluate(p, env):
    return sum((v * (env[k] if k else 1) for k, v in p.items()), F(0))


def _similar(q, c):
    m = re.fullmatch(r"if polygon ([a-z]{3,12}) (?:~|is similar to) polygon ([a-z]{3,12}), (.+?), find (.+)", q)
    if not m or len(m[1]) != len(m[2]) or set(m[1]) & set(m[2]):
        return None
    left, right = _sides(m[1]), _sides(m[2])
    lengths, pairs = _segments(m[3])
    if (set(lengths) | {e for pair in pairs for e in pair}) - set(left + right):
        return None
    ratios = {_scalar(lengths[a]) / _scalar(lengths[b]) for a, b in zip(left, right)
              if a in lengths and b in lengths and not (set(lengths[a]) | set(lengths[b])) - {""}}
    if len(ratios) != 1:
        return None
    ratio, = ratios
    if ratio <= 0:
        return None
    env = {}
    constraints = pairs + list(zip(left, right))
    for a, b in constraints:
        if a not in lengths or b not in lengths:
            continue
        scale = 1 if (a, b) in pairs else ratio
        p = _op(lengths[a], "-", _op(_const(scale), "*", lengths[b]))
        if p:
            solution = _linear(p)
            if any(env.setdefault(k, v) != v for k, v in solution.items()):
                return None
    values = {k: _evaluate(p, env) for k, p in lengths.items()}
    for _ in range(len(constraints)):
        for a, b in constraints:
            scale = 1 if (a, b) in pairs else ratio
            if a in values:
                values.setdefault(b, values[a] / scale)
            if b in values:
                values.setdefault(a, values[b] * scale)
            if a in values and values[a] != values[b] * scale:
                return None
    for sides in (left, right):
        known = [values[e] for e in sides if e in values]
        if min(known) <= 0 or (len(known) == len(sides) and 2 * max(known) >= sum(known)):
            return None
    if target := re.fullmatch(r"the perimeter of polygon ([a-z]+)", m[4]):
        if target[1] not in (m[1], m[2]):
            return None
        answer = sum(values[k] for k in _sides(target[1]))
    elif target := re.fullmatch(r"the length of ([a-z]{2})", m[4]):
        answer = values[_edge(target[1])]
    else:
        answer = env[m[4]]
    return _match(c, "similarity", f"{m[1]}/{m[2]}={ratio}, {values}, {env}, {m[4]}", answer)


def _quadrilaterals(q, c):
    if m := re.fullmatch(r"the diagonals of (rhombus|kite) ([a-z]{4}) intersect at ([a-z])\. if (.+?), find (.+)", q):
        shape, poly, center, givens, target = m.groups()
        sides = _sides(poly)
        if center in poly:
            return None
        if shape == "rhombus" and (angles := re.fullmatch(r"m∠([a-z]{3})=(\d+)°?", givens)):
            def multiplier(angle):
                a, b, d = angle
                neighbors = {poly[(poly.index(b) + s) % 4] for s in (-1, 1)}
                if {a, d} == neighbors:
                    return 1
                if center in (a, d) and {a, d} & neighbors:
                    return 2
                raise ValueError
            src, dest = angles[1], target.removeprefix("m∠")
            angle = F(angles[2]) * multiplier(src)
            if not 0 < angle < 180:
                return None
            if (poly.index(src[1]) - poly.index(dest[1])) % 2:
                angle = 180 - angle
            return _match(c, "rhombus", f"opposites equal, adjacent supplementary, bisect at {dest[1]}",
                          angle / multiplier(dest), lambda s: _number(s.rstrip("°")))
        if _edge(target) in sides:
            lengths, _ = _segments(givens)
            a, b, d, e = [_scalar(lengths[_edge(k + center)]) for k in poly]
            if min(a, b, d, e) <= 0 or not (a == d or b == e):
                return None
            if shape == "rhombus" and (a != d or b != e):
                return None
            x, y = [_scalar(lengths[_edge(k + center)]) for k in target]
            return _size(c, "diagonals", f"perpendicular diagonals: sqrt({x}^2 + {y}^2)", math.hypot(x, y))
    if m := re.fullmatch(r"([a-z]{2}) is the midsegment of trapezoid ([a-z]{4})\. if (.+?), what is the length of ([a-z]{2})", q):
        mid = _edge(m[1])
        sides = _sides(m[2])
        lengths, _ = _segments(m[3])
        a, b = (k for k in lengths if k != mid)
        if (sides.index(a) - sides.index(b)) % 4 != 2:
            return None
        p = _op(_op(lengths[a], "+", lengths[b]), "-", _op(_const(2), "*", lengths[mid]))
        env = _linear(p)
        values = {k: _evaluate(v, env) for k, v in lengths.items()}
        if min(values.values()) > 0:
            return _match(c, "midline", f"2*{mid}={a}+{b} gives {env}", values[_edge(m[4])])
    if m := re.search(r"shape of a trapezoid\. the shorter base .*?is (\d+) (\w+) long and the longer base is "
                      r"(\d+) \2 long\. the distance between the two bases is (\d+) \2\. what is the area .+$", q):
        a, b, h = (F(m[i]) for i in (1, 3, 4))
        if 0 < a <= b and h > 0:
            return _size(c, "trapezoid", f"({a}+{b})*{h}/2", (a + b) * h / 2, m[2] + "^2")


def _triangles(q, c):
    if not (m := re.fullmatch(r"in triangle ([a-z]{3}), (.+)", q)):
        return None
    vertices, rest = m.groups()
    sides = _sides(vertices)
    if m := re.fullmatch(r"(.+?)\. find the measure of ([a-z]{2})", rest):
        lengths, pairs = _segments(m[1])
        (a, b), = pairs
        env = _linear(_op(lengths[a], "-", lengths[b]))
        values = {e: _evaluate(lengths[e], env) for e in sides}
        if 2 * max(values.values()) < sum(values.values()):
            return _match(c, "equal_sides", f"{a}={b} gives {env}", values[_edge(m[2])])
    if ". if " not in rest:
        return None
    setup, prompt = rest.split(". if ")
    locations = {p: _edge(edge) for p, edge in re.findall(r"\b([a-z]) is located on the side ([a-z]{2})", setup)}
    if set(locations) & set(vertices) or not set(locations.values()) <= set(sides):
        return None
    if m := re.search(r"([a-z]{2}) and ([a-z]{2}) are midsegments of △([a-z]{3})", setup):
        if set(m[3]) != set(vertices) or len(locations) != 3 or set(m[1] + m[2]) != set(locations) or len(set(locations.values())) != 3:
            return None
        # A midsegment is parallel to the side joining the two nonshared endpoints.
        def parallel(edge):
            a, b = edge
            return _edge("".join(set(locations[a]) ^ set(locations[b])))
        def basis(edge):
            return (edge, F(1)) if edge in sides else (parallel(edge), F(1, 2))
        known = {}
        for e, value in re.findall(r"length of side ([a-z]{2}) is ([\d.]+)", prompt):
            base, scale = basis(_edge(e))
            length = F(value) / scale
            if length <= 0 or known.setdefault(base, length) != length:
                return None
        if ask := re.search(r"what is the length of side ([a-z]{2})$", prompt):
            base, scale = basis(_edge(ask[1]))
            return _match(c, "midsegment", f"midpoints {locations}, {ask[1]}={scale}*{base}, {base}={known[base]}", scale * known[base])
        if ask := re.search(r"measure of angle ([a-z]{3}) is (\d+)°, what is the measure of ang(?:l)?e ([a-z]{3})$", prompt):
            # Compare directed rays using formal barycentric coordinates.
            def ray(start, end):
                def weight(k, v):
                    return int(v in locations[k]) if k in locations else 2 * int(k == v)
                return tuple(weight(end, v) - weight(start, v) for v in vertices)
            def rays(s):
                a, b, d = s
                return {ray(b, a), ray(b, d)}
            a, b = rays(ask[1]), rays(ask[3])
            x = int(ask[2])
            if set(ask[1] + ask[3]) - set(vertices) - set(locations) or any(len(set(s)) < 3 for s in (ask[1], ask[3])):
                return None
            if len(a) == len(b) == 2 and 0 < x < 180 and (a == b or {tuple(-v for v in r) for r in a} == b):
                return _match(c, "parallel_rays", f"rays agree up to simultaneous reversal {sorted(a)}", x)
    if m := re.fullmatch(r"(.+?), and ([a-z]{2}) ∥ ([a-z]{2}), what is the length of ([a-z]{2})", prompt):
        given, _ = _segments(m[1])
        apex, = set(vertices) - set(m[3])
        a, b = m[2]
        if apex not in locations[a] or apex not in locations[b]:
            return None
        if _edge(locations[a].replace(apex, "") + locations[b].replace(apex, "")) != _edge(m[3]):
            return None
        for first, second in [(a, b), (b, a)]:
            near = _edge(apex + first)
            full = locations[first]
            other = locations[second]
            far = _edge(other.replace(apex, "") + second)
            if {near, full, far} <= given.keys() and _edge(m[4]) == other:
                ratio = _scalar(given[near]) / _scalar(given[full])
                if 0 < ratio < 1 and _scalar(given[far]) > 0:
                    return _match(c, "parallel", f"{near}/{full}={ratio}, {far}=(1-{ratio})*{other}",
                                  _scalar(given[far]) / (1 - ratio))


def _point(s):
    m = re.fullmatch(_POINT, s)
    if not m:
        raise ValueError
    return tuple(map(F, m.groups()))


def _implicit(s):
    a, b = s.split("=")
    return _op(_poly(a), "-", _poly(b))


def _circle(s):
    p = _implicit(s)
    if p.keys() - {"xx", "yy", "x", "y", ""} or p["xx"] != p["yy"]:
        raise ValueError
    a, b = (-p.get(name, F(0)) / (2 * p["xx"]) for name in "xy")
    rr = a * a + b * b - p.get("", 0) / p["xx"]
    if rr <= 0:
        raise ValueError
    return a, b, rr


def _coordinates(q, c):
    if m := re.fullmatch(r"the circle (.+?) is inscribed (?:inside|in) a square(?: which .+?)?\. what is the area of the square", q):
        a, b, rr = _circle(m[1])
        return _size(c, "incircle", f"side = diameter, r^2={rr}", 4 * rr)
    if m := re.fullmatch(r"what is the shortest distance from the origin to the circle defined by (.+)", q):
        a, b, rr = _circle(m[1])
        return _size(c, "circle_distance", f"|norm({a},{b})-sqrt({rr})|", abs(math.hypot(a, b) - math.sqrt(rr)))
    if m := re.fullmatch(r"let ([a-z]) be the circle with equation (.+?)\. if \(a, *b\) is the center of \1 and r is its radius, what is the value of (.+)", q):
        a, b, rr = _circle(m[2])
        poly = _poly(m[3])
        if not poly.keys() - {"", "a", "b", "r"}:
            value = _evaluate(poly, {"a":a, "b":b, "r":math.sqrt(rr)})
            return _size(c, "circle_center", f"a={a}, b={b}, r^2={rr}, substitute in {m[3]}", value)
    if m := re.fullmatch(rf"(?:on a cartesian coordinate plane, )?points {_POINT} and {_POINT} are opposite vertices of a square\. what is the area of the square", q):
        a, b, x, y = map(F, m.groups())
        return _size(c, "square_diagonal", f"(({a}-{x})^2+({b}-{y})^2)/2", ((a - x)**2 + (b - y)**2) / 2)
    if m := re.fullmatch(rf"what is the slope of the line that passes through the points {_POINT} and {_POINT}", q):
        a, b, x, y = map(F, m.groups())
        return _size(c, "line_slope", f"({y}-{b})/({x}-{a})", float((y - b) / (x - a)))
    if m := re.fullmatch(rf"if f is a linear transformation from the plane to the real numbers and if f{_POINT}=(-?{_N}) and f{_POINT}=(-?{_N}), then f{_POINT}=", q):
        a, b, u, d, e, v, x, y = map(F, m.groups())
        det = a * e - b * d
        p, r = (u * e - v * b) / det, (v * a - u * d) / det
        return _match(c, "functional", f"solve for plane functional {p}*x+{r}*y at ({x},{y})", p * x + r * y)
    if m := re.fullmatch(rf"if ([a-z]) *\(x\)=([a-z]) *\((-?x)\) for all real numbers x, and if {_POINT} is a point on the graph of \1, which of the following points must be on the graph of \2", q):
        x, y = map(F, m.groups()[3:])
        point = (_scalar(_poly(m[3], {"x":x})), y)
        return _match(c, "reflect_input", f"substitute {x} into {m[3]} and keep {y}", point, _point)
    if m := re.fullmatch(rf"if the point {_POINT} is on the graph of y=([a-z])\(x\), and ([a-z])\(x\)=(.+?) for all x, then .+?graph of y=\4\(x\)\. what is the sum of the coordinates of that point", q):
        x, y = F(m[1]), F(m[2])
        expr = m[5].replace(m[3] + "(x)", "y")
        z = _scalar(_poly(expr, {"x":x, "y":y}))
        return _match(c, "map_output", f"{expr} at x={x}, y={y} gives {z}, add {x}", x + z)
    if m := re.fullmatch(r"if a \w+ [a-z] with vertices at (.+?) is reflected across the line y=(-?)x .*?one of the vertices of .*? is", q):
        sign = -1 if m[2] else 1
        points = sorted((sign * F(b), sign * F(a)) for a, b in re.findall(_POINT, m[1]))
        if len(points) >= 3:
            return _match(c, "reflect_line", f"y={m[2]}x reflection gives {points}", True, lambda s:_point(s) in points)
    if "strictly convex" in q and (m := re.search(rf"passes through {_POINT} and {_POINT}, what is the range of (?:all )?possible values (?:for|of) f\((-?{_N})\)", q)):
        a, b, x, y, t = map(F, m.groups())
        if min(a, x) < t < max(a, x):
            top = b + (t - a) * (y - b) / (x - a)
            return _match(c, "strict_chord", f"strict upper bound given by chord at {t}", top,
                          lambda s: _number(s.removeprefix("(-inf,").removesuffix(")")) if s.startswith("(-inf,") and s.endswith(")") else None)
    if m := re.fullmatch(r"suppose the graph of y=f\(x\) includes the points (.+?)\. .+?two points .+?y=f\(f\(x\)\)\. .+?\(a,b\) and \(c,d\), what is ab\+cd", q):
        points = re.findall(_POINT, m[1])
        f = {F(a):F(b) for a, b in points}
        composed = [(x, f[y]) for x, y in f.items() if y in f]
        if len(f) == len(points) and len(composed) == 2:
            return _match(c, "compose_points", f"sum coordinate products for {composed}", sum(x * y for x, y in composed))


def _shapes(q, c):
    if m := re.fullmatch(r"the longest side of a triangle is (\d+)\. which of the following could not be the lengths of the other two sides", q):
        d = int(m[1])
        def possible(s):
            x, y = map(_number, s.split(","))
            return min(x, y) > 0 and max(x, y) <= d and x + y > d
        return _match(c, "triangle_inequality", f"require 0<x,y<={d} and x+y>{d}", False, possible)
    if m := re.fullmatch(rf"an equilateral triangle has sides of ({_N}) \w+\. what is the approximate area of the triangle", q):
        a = F(m[1])
        return _size(c, "equilateral", f"sqrt(3)*{a}^2/4", math.sqrt(3) * a * a / 4, rounded=True)
    if m := re.fullmatch(rf"compute the area of the triangle whose altitudes have lengths ({_N}), ({_N}), and ({_N})", q):
        sides = [1 / F(z) for z in m.groups()]
        s = sum(sides) / 2
        if s > max(sides):
            area = math.sqrt(s * math.prod(s - z for z in sides))
            return _size(c, "altitudes", f"Heron on sides 1/h gives area {area}, then scale sides by twice target area", 1 / (4 * area))
    if m := re.fullmatch(r"find the area of triangle (.+?), correct to \w+ decimal places, if (.+)", q):
        parts = re.fullmatch(rf"\|([a-z]{{2}})\|=({_N})([a-z]+)\|([a-z]{{2}})\|=({_N})\3∠([a-z]{{3}})=({_N})°", m[2].replace(" ", ""))
        if parts:
            ab, u, unit, bc, v, angle, t = parts.groups()
            edges = {_edge(ab), _edge(bc)}
            if (len(set(angle)) == 3 and set(angle) == set(m[1].replace(" ", "")) and
                    edges == {_edge(angle[:2]), _edge(angle[1:])} and 0 < float(t) < 180):
                return _size(c, "included_angle", f"{u}*{v}*sin({t} degrees)/2",
                             float(u) * float(v) * math.sin(math.radians(float(t))) / 2, unit + "^2")
    if m := re.fullmatch(r"the maximum number of acute angles in a convex (\d+)-gon in the euclidean plane is", q):
        if int(m[1]) >= 3:
            return _match(c, "exterior_turn", "acute vertices consume >90 degrees of 360, perturb an edge of an acute triangle outward to attain the bound", math.ceil(360 / 90) - 1)
    if m := re.search(r"regular (\w+|\d+-gon)\. how many degrees are in the measure of an (interior|exterior) angle", q):
        names = "triangle quadrilateral pentagon hexagon heptagon octagon nonagon decagon".split()
        n = int(m[1][:-4]) if m[1].endswith("-gon") else names.index(m[1]) + 3
        if n >= 3:
            a = F(360, n)
            return _match(c, "regular", f"exterior = 360/{n}, interior is supplementary",
                          180 - a if m[2] == "interior" else a, lambda s:_number(s.rstrip("°")))
    if m := re.fullmatch(r"what is the area, in square units, of a square whose sides are the same length as the (radius|diameter) of a circle with a circumference of (\d+)π units", q):
        a = F(m[2]) / (2 if m[1] == "radius" else 1)
        return _match(c, "circumference", f"side={a} from circumference/pi and radius=diameter/2", a * a)
    if m := re.fullmatch(rf"(?:[^?]*?\. )?what is the volume, in cubic (\w+), of a cube with a side length of ({_N}) \1", q):
        return _match(c, "cube", f"{m[2]}^3", F(m[2])**3)
    if m := re.fullmatch(r"a total of ([a-z]) \w+ of fencing is to form (three|four) sides of a .+?rectangular .+?\. what is the maximum possible area .+?, in terms of \1", q):
        weight = 1 if m[2] == "three" else 2
        return _match(c, "fence", f"2a+{weight}b={m[1]}, maximize ab by equal shares",
                      {m[1] * 2:F(1, 8 * weight)}, _poly)
    if m := re.fullmatch(r"given that a rectangle with length (.+?) ([a-z]+) and width (.+?) \2 has the property that its area and perimeter have equal values, what is ([a-z])", q):
        def valid(s):
            env = {m[4]:_number(s)}
            a, b = (_scalar(_poly(expr, env)) for expr in [m[1], m[3]])
            return min(a, b) > 0 and a * b == 2 * (a + b)
        return _match(c, "area_perimeter", f"L={m[1]}, W={m[3]}, require L*W=2*(L+W) with positive sides", True, valid)


def _solids(q, c):
    if m := re.fullmatch(rf"a solid is cut out of a sphere of radius ({_N}) by two parallel planes each ({_N}) units? from the center\. the volume of this solid is", q):
        r, h = map(F, m.groups())
        if 0 < h < r:
            return _size(c, "sphere_slice", f"integrate pi*({r}^2-z^2) from -{h} to {h}", 2 * math.pi * h * (r * r - h * h / 3))
    if m := re.fullmatch(rf".*?volume of the described solid .+?a tetrahedron with .+?three mutually perpendicular edges with lengths ({_N}) ([a-z]+), ({_N}) \2, and ({_N}) \2", q):
        a, b, d = [F(m[i]) for i in (1, 3, 4)]
        return _size(c, "tetrahedron", f"{a}*{b}*{d}/6", a * b * d / 6, m[2] + "^3")
    if "isosceles right triangles with hypotenuse" in q and "volume" in q:
        if m := re.fullmatch(rf"the base of a solid is a circular disk with radius ({_N}) *\. find the volume .+?parallel cross-sections perpendicular to the base .+?hypotenuse lying along the base", q):
            r = F(m[1])
            return _match(c, "sections", f"integrate chord^2/4={r}^2-x^2 from -{r} to {r}", 4 * r**3 / 3)
        if m := re.search(r"elliptical region with boundary curve (.+?)\. cross-sections perpendicular to the ([xy])-axis are isosceles right triangles with hypotenuse in the base$", q):
            p = _implicit(m[1])
            if set(p) == {"xx", "yy", ""}:
                a, b = ("xx", "yy") if m[2] == "x" else ("yy", "xx")
                u, v = -p[""] / p[a], -p[""] / p[b]
                if min(u, v) > 0:
                    return _size(c, "sections", f"integrate {v}*(1-t^2/{u}) over ellipse diameter", 4 * math.sqrt(u) * v / 3)
    if m := re.fullmatch(rf"the base of a solid is the region bounded by x\^2=({_N})y and the line y=({_N}), and each plane section perpendicular to the y-axis is a square\. the volume of the solid is", q):
        a, b = map(F, m.groups())
        return _match(c, "square_sections", f"integrate 4*{a}y from 0 to {b}", 2 * a * b * b)
    if m := re.search(rf"circular with a ({_N})-([a-z]+) diameter\. the depth is constant along .+?lines and increases linearly from ({_N}) \2 at the south end to ({_N}) \2 at the north end\. find the volume", q):
        d, a, b = [F(m[i]) for i in (1, 3, 4)]
        return _size(c, "mean_depth", f"disk area pi*({d}/2)^2 times mean depth ({a}+{b})/2", math.pi * d * d * (a + b) / 8, m[2] + "^3")
    if m := re.fullmatch(r"find the volume of a solid bounded by the elliptical paraboloid z=(.+?), the plane x\+y=(\d+), and the coordinate planes", q):
        p = _poly(m[1])
        if set(p) <= {"xx", "yy", ""} and min(p.values()) > 0:
            a = F(m[2])
            volume = lambda i, j: a**(i + j + 2) * math.factorial(i) * math.factorial(j) / math.factorial(i + j + 2)
            return _match(c, "simplex", f"integrate {p} over x,y>=0, x+y<={a}",
                          sum(v * volume(k.count("x"), k.count("y")) for k, v in p.items()))


def _curves(q, c):
    if m := re.fullmatch(rf"find the curvature for f\(x\)=\\sqrt\{{(.+)\}}, x=(-?{_N})", q):
        a, b, rr = _circle(m[1] + "=y^2")
        if b == 0 and (F(m[2]) - a)**2 < rr:
            return _size(c, "curvature", f"circular arc with radius sqrt({rr})", 1 / math.sqrt(rr))
    if m := re.fullmatch(r"find the area of the region between the graphs of the functions f\(x\)=(.+?), g\(x\)=(.+?), (-?\d+) <=x <=(-?\d+)", q):
        p = _op(_poly(m[1]), "-", _poly(m[2]))
        a, b = F(m[3]), F(m[4])
        if p.keys() - {"", "x", "xx"} or a >= b:
            return None
        def primitive(x):
            return sum(v * x**(len(k) + 1) / (len(k) + 1) for k, v in p.items())
        u, v, w = (p.get(k, 0) for k in ("xx", "x", ""))
        roots = []
        if u and v * v >= 4 * u * w:
            roots = [(-v + sign * math.sqrt(v * v - 4 * u * w)) / (2 * u) for sign in (1, -1)]
        elif not u and v:
            roots = [-w / v]
        pts = [a] + sorted(x for x in roots if a < x < b) + [b]
        area = sum(abs(primitive(t) - primitive(s)) for s, t in zip(pts, pts[1:]))
        return _size(c, "between_graphs", f"integrate |{p}| splitting at {pts}", float(area))
    if m := re.fullmatch(rf"(.*?)approximate the area under the curve y=(.+?) between x=(-?{_N}) and x=(-?{_N}) using (?:the )?trapezoidal rule with n=(\d+) subintervals", q):
        intro, expr, lo, hi, n = m.groups()
        n = int(n)
        if not 1 <= n <= 200 or F(lo) >= F(hi):
            return None
        h = (F(hi) - F(lo)) / n
        if expr == "f(x)" and "f(x) is given by" in intro:
            entries = re.findall(rf"f\((-?{_N})\)=(-?{_N})", intro)
            table = {F(k):F(v) for k, v in entries}
            if len(table) != len(entries):
                return None
            values = [table[F(lo) + i * h] for i in range(n + 1)]
        elif not intro and re.fullmatch(r"\d+\^x", expr):
            if not (-100 <= F(lo) < F(hi) <= 100) or len(expr) > 5:
                return None
            values = [int(expr[:-2])**(F(lo) + i * h) for i in range(n + 1)]
        else:
            return None
        if min(values) >= 0:
            estimate = h * (sum(values) - (values[0] + values[-1]) / 2)
            return _size(c, "trapezoidal", f"step {h}, half weights at both ends for {expr}, n={n}", estimate)
    if m := re.fullmatch(rf"find the arc length of y=(.+?) over the interval \[(-?{_N}), *(-?{_N})\] using the (simpson's|trapezoidal) rule ([st])_(\d+)", q):
        expr, a, b, method, letter, n = m.groups()
        n = int(n)
        a, b = float(a), float(b)
        if not (1 <= n <= 1000 and a < b and method.startswith(letter)) or letter == "s" and n % 2:
            return None
        if expr == "x^-1" and a * b > 0:
            p = { - 1:1}
        else:
            poly = _poly(expr)
            if any(k.strip("x") for k in poly):
                return None
            p = {len(k):float(v) for k, v in poly.items()}
        h = (b - a) / n
        def speed(x):
            return math.hypot(1, sum(k * v * x**(k - 1) for k, v in p.items() if k))
        values = [speed(a + i * h) for i in range(n + 1)]
        if letter == "s":
            total = h / 3 * (values[0] + values[-1] + 4 * sum(values[1:n:2]) + 2 * sum(values[2:n:2]))
        else:
            total = h * (sum(values) - (values[0] + values[-1]) / 2)
        return _size(c, "arc_length", f"{method} with {n} panels on sqrt(1+({expr})'^2) in [{a},{b}]", total)
    if m := re.fullmatch(r"find the length of the curve y=ln x between the points where y=([\d/]+) and y=([\d/]+)", q):
        def primitive(s):
            y = float(_number(s))
            x = math.exp(y)
            u = math.hypot(x, 1)
            return u + y - math.log(1 + u)
        return _size(c, "log_length", f"integral of sqrt(1+exp(2y)) from {m[1]} to {m[2]}", abs(primitive(m[2]) - primitive(m[1])))
    if m := re.fullmatch(r"find the area bounded by the spiral r=ln θ on the interval (.+?) <=θ <=([\dπ/]+)", q):
        a, b = _real(m[1]), _real(m[2])
        if 1 <= a < b and b - a <= 2 * math.pi:
            def primitive(t):
                return t * (math.log(t)**2 - 2 * math.log(t) + 2) / 2
            return _size(c, "polar_area", f"integrate (log theta)^2/2 from {a} to {b}", primitive(b) - primitive(a))
    if m := re.fullmatch(r"the area bounded by the parabola y=x\^2 and the lines y=(\d+) and y=(\d+) equals", q):
        a, b = map(int, m.groups())
        return _size(c, "parabolic_slice", f"integral of 2*sqrt(y) between {a} and {b}", 4 / 3 * abs(b**1.5 - a**1.5))
    if m := re.fullmatch(r"the region bounded by the curves y=x and y=x\^(\d+) in the first quadrant of the xy-plane is rotated about the ([xy])-axis\. the volume of the resulting solid of revolution is", q):
        n = int(m[1])
        if n >= 2:
            factor = F(1, 3) - F(1, 2 * n + 1) if m[2] == "x" else 2 * (F(1, 3) - F(1, n + 2))
            return _size(c, "revolution", f"washers about {m[2]} between intersections 0 and 1, volume {factor}*pi", factor * math.pi)
    if m := re.fullmatch(rf"find the volume of the solid generated when the region bounded by the y-axis, y=e\^x, and y=({_N}) is rotated around the y-axis", q):
        y = float(m[1])
        v = abs(math.pi * (y * (math.log(y)**2 - 2 * math.log(y) + 2) - 2))
        return _size(c, "exp_revolution", f"integrate pi*log(y)^2 between 1 and {y}", v)
    if m := re.fullmatch(r"let [a-z] be the circle in the ([xyz]{2})-plane whose equation is (.+?)\. if [a-z] is revolved around the ([xyz])-axis, the surface generated is a torus\. what is the equation of this torus", q):
        axis = m[3]
        other, = set(m[1]) - {axis}
        p = _implicit(m[2])
        if p.keys() - {axis * 2, other * 2, other, ""} or p[axis * 2] != 1 or p[other * 2] != 1:
            return None
        r = -p[other] / 2
        offset = p[""]
        if 0 < offset < r * r:
            transverse = "+".join(k + "^2" for k in "xyz" if k != axis)
            formula = f"(x^2+y^2+z^2+{offset})^2={4 * r * r}*({transverse})"
            return _match(c, "torus", formula, _implicit(formula), _implicit)


_DIRECTIONS = {"east":(1, 0), "west":(-1, 0), "north":(0, 1), "south":(0, -1)}
_DIRECTION = "(?:" + "|".join(_DIRECTIONS) + ")"


def _distances(q, c):
    if m := re.fullmatch(rf".+? (?:walks|crawls|moves) straight from {_POINT} to the origin, and then continues straight on to {_POINT}\. how far does it travel", q):
        a, b, x, y = map(F, m.groups())
        return _size(c, "path", f"norm({a},{b})+norm({x},{y})", math.hypot(a, b) + math.hypot(x, y))
    if "starting point" in q and "approximately how far" in q:
        path = re.findall(rf"walked ({_N}) (\w+) to the ({_DIRECTION})", q)
        path += [(d, u, s) for s, d, u in re.findall(rf"turned ({_DIRECTION}) and walked ({_N}) (\w+)", q)]
        if len(path) >= 2 and len(path) == len(re.findall(_N, q)) and len({u for d, u, s in path}) == 1:
            x, y = [sum(F(d) * _DIRECTIONS[s][i] for d, u, s in path) for i in (0, 1)]
            return _size(c, "displacement", f"component sums ({x},{y})", math.hypot(x, y), path[0][1])
    if m := re.fullmatch(rf".+? walks due ({_DIRECTION}) on .+? at ({_N}) ([a-z]+/[a-z]+)\. .+? is moving ({_DIRECTION}) at a speed of ({_N}) \3\. find the speed .+?relative to the surface of the water", q):
        x, y = [_DIRECTIONS[m[1]][k] * F(m[2]) + _DIRECTIONS[m[4]][k] * F(m[5]) for k in (0, 1)]
        return _size(c, "relative_speed", f"velocity sum ({x},{y})", math.hypot(x, y), m[3])
    if m := re.fullmatch(rf".*?({_N})-mile race\. .+? first half of the race at ({_N}) mph and the second half of the race at ({_N}) mph, approximately how many hours .+?complete the race", q):
        d, u, v = map(F, m.groups())
        return _size(c, "split_time", f"({d}/2)*(1/{u}+1/{v})", d * (1 / u + 1 / v) / 2, "hours", rounded=True)
    if "ladder" in q and "away from" in q:
        m = re.search(rf"(?:({_N})-foot ladder|ladder ({_N}) meters in length) .+?away from .+?rate of ({_N}) (meters|feet) per second", q)
        if m and (m[4] == "feet") == bool(m[1]):
            length, rate = F(m[1] or m[2]), F(m[3])
            if z := re.search(rf"foot of the ladder is ({_N}) {m[4]} from .+?top is moving down at the rate", q):
                x = F(z[1])
                y = math.sqrt(length**2 - x * x)
            elif z := re.search(rf"sliding downward .+?top end is ({_N}) {m[4]} above the ground$", q):
                y = F(z[1])
                x = math.sqrt(length**2 - y * y)
            else:
                return None
            if x > 0 and y > 0:
                return _size(c, "ladder", f"x*x'+y*y'=0 gives descent speed {x}*{rate}/{y}", x * rate / y)
    if m := re.search(rf"circular track of radius ({_N}) ([a-z]+)\..+?origin at the center .+?x-coordinate is changing at a rate of (-?{_N}) \2/s .+? coordinates are {_POINT}\. find dy/dt", q):
        r, v, x, y = [F(m[i]) for i in (1, 3, 4, 5)]
        if x * x + y * y == r * r:
            return _size(c, "circular_rate", f"dy/dt = -{x}*({v})/{y}", float(-x * v / y))
    if m := re.search(rf"width of a ({_N})-inch .+?diagonal .+?ratio of the length to the height .+?is ({_N}) to ({_N}), how much shorter, to the nearest inch,.+?measure is made along the diagonal", q):
        d, w, h = map(float, m.groups())
        return _match(c, "aspect", f"round {d}*(1-{w}/hypot({w},{h}))", math.floor(d * (1 - w / math.hypot(w, h)) + .5))
    if m := re.fullmatch(rf"an? ({_N})-by-({_N})-inch piece of paper is folded in half repeatedly .+?shortening what was then the longer side\. .+?length of the longest side, in inches, immediately after the (\w+) fold\? .+?nearest tenth", q):
        n = "first second third fourth fifth sixth seventh eighth ninth tenth".split().index(m[3]) + 1
        sides = [F(m[1]), F(m[2])]
        for _ in range(n):
            a, b = sorted(sides)
            sides = [a, b / 2]
        return _match(c, "fold", f"halve current maximum {n} times, sides={sides}", F(math.floor(max(sides) * 10 + F(1, 2)), 10))


def _scaling(q, c):
    if m := re.search(rf"directly proportional to the surface area\..+?cube of side length ({_N}) (\w+) with exactly ({_N}) (\w+) of .+?edge length in \2.+?cover with ({_N}) \4 of", q):
        a, b, d = (F(m[i]) for i in (1, 3, 5))
        return _size(c, "surface_scale", f"{a}*sqrt({d}/{b})", a * math.sqrt(d / b))
    if m := re.fullmatch(rf"the positive square root of ({_N}) is what percent larger than the positive square root of ({_N})\? express your answer to the nearest whole number", q):
        a, b = map(float, m.groups())
        return _match(c, "root_ratio", f"round 100*(sqrt({a}/{b})-1)", math.floor(100 * (math.sqrt(a / b) - 1) + .5))
    if m := re.fullmatch(rf"the length and width of a rectangle are measured as ({_N}) (\w+) and ({_N}) \2, respectively, with an error .+?at most ({_N}) \2 in each\. use differentials .+?maximum error in .+?area of the rectangle", q):
        a, b, d = [F(m[i]) for i in (1, 3, 4)]
        return _size(c, "differential", f"maximum |dA|=({a}+{b})*{d}", (a + b) * d, m[2] + "^2")
    if m := re.fullmatch(rf"use differentials to estimate .+? in a closed .+?can with diameter ({_N}) (\w+) and height ({_N}) \2 if .+?is ({_N}) \2 thick", q):
        d, h, t = [F(m[i]) for i in (1, 3, 4)]
        return _size(c, "shell", f"pi*{d}*({h}+{d}/2)*{t}", math.pi * d * (h + d / 2) * t, m[2] + "^3", rounded=True)
    if m := re.fullmatch(rf"when the graph .+?f\(x\) is shifted ({_N}) units to the (right|left) and stretched vertically by a factor of ({_N}).+?identical to the original graph\. given that f\((-?{_N})\)=(-?{_N}), what is f\((-?{_N})\)", q):
        shift = F(m[1]) * (1 if m[2] == "right" else -1)
        n = (F(m[6]) - F(m[4])) / shift
        if n.denominator == 1 and abs(n) <= 100:
            return _match(c, "graph_shift", f"f(x+{shift})={m[3]}f(x), {n} steps from {m[4]}", F(m[5]) * F(m[3])**int(n))
    if m := re.search(r"shifted (\d+) units to the right, then .+?identical to the original graph of y=f\(x\)\. what is the smallest positive .+?y=f\\left\(\\frac x(\d+)\\right\) is shifted .+?to the right.+?identical to the original", q):
        if min(map(int, m.groups())) > 0:
            return _match(c, "period_scale", f"shift x/{m[2]} by one given period {m[1]}", int(m[1]) * int(m[2]))


def _proportions(q, c):
    if m := re.fullmatch(r"consider a segment of length (\d+)\. points (\w+) and (\w+) are chosen randomly such that \2 and \3 divide the segment into three smaller segments\. what is the probability that the three smaller segments could form the sides of a triangle", q):
        if int(m[1]) > 0 and m[2] != m[3]:
            # Uniform order statistics induce constant density on the triangle
            # of nonnegative spacings with fixed sum. Remove its three corners.
            total = F(m[1])
            probability = 1 - 3 * ((total / 2) / total)**2
            return _match(c, "spacings", f"uniform cuts on [0,{total}], remove three half-scale corner triangles", probability)
    if m := re.fullmatch(r"a point in space \(x,y,z\) is randomly selected so that (.+?)\. what is the probability that x\^2\+y\^2\+z\^2\\le (\d+)", q):
        radius = math.sqrt(int(m[2]))
        bounds = re.findall(r"(-?\d+)\\le ([xyz]) \\le (-?\d+)", m[1])
        if len(bounds) == 3 and {k for a, k, b in bounds} == set("xyz") and all(int(a) <= - radius < radius <= int(b) for a, k, b in bounds):
            volume = math.prod(int(b) - int(a) for a, k, b in bounds)
            return _size(c, "ball_ratio", f"uniform sample, ball volume 4*pi*{radius}^3/3 over box {volume}", 4 * math.pi * radius**3 / (3 * volume))
    if m := re.fullmatch(rf"a stack of (\d+) (\w+) has a height of ({_N}) (\w+)\. .+?stack of \2 with a height of ({_N}) (\w+)\. which equation .+?number of \2, ([a-z]), .+?stack of \2", q):
        if m[4].rstrip("s") == m[6].rstrip("s") and F(m[3]) > 0:
            count = F(m[1]) * F(m[5]) / F(m[3])
            return _match(c, "stack", f"{m[7]}={m[1]}*{m[5]}/{m[3]}", count,
                          lambda s:_scalar(_poly(s.split("=", 1)[1])) if s.startswith(m[7] + "=") else None)
    if m := re.fullmatch(r"(?:[^.]+?)walks (\w+) (\w+), .+?and returns .+?for each subsequent .+?walks (\w+) \2 farther each way\..+?first (\d+) .+?after returning .+?\4\^\\text\{th\}.+?what is the total distance .+?in \2", q):
        words = "zero one two three four five six seven eight nine ten".split()
        a, d, n = [int(s) if s.isdigit() else words.index(s) for s in (m[1], m[3], m[4])]
        if n > 0:
            return _match(c, "round_trips", f"twice arithmetic sum with a={a}, d={d}, n={n}", n * (2 * a + (n - 1) * d))


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not isinstance(choices, (tuple, list))
            or not 2 <= len(choices) <= 26 or not all(isinstance(x, str) and x.strip() for x in choices)):
        return None
    if (len(question) > 540 or any(len(s) > 180 for s in choices)
            or not re.search(r"\d|\bregular\b|\bfencing\b", question, re.I)):
        return None
    q = _clean(question)
    if re.search(r"\d{14}", q):
        return None
    c = tuple(map(_clean, choices))
    for solver in (_similar, _quadrilaterals, _triangles, _coordinates, _shapes, _solids, _curves, _distances, _scaling, _proportions):
        try:
            if result := solver(q, c):
                return result
        except _INVALID:
            continue
    return None
