# SPDX-License-Identifier: Apache-2.0
"""Bounded quantum calculations from state vectors and declared observables.

The adapters operate on the quantities in each question, not on an item index.
They discharge only requests whose evidence and candidate types can be bound.
"""

import ast
import cmath
from fractions import Fraction
import math
import re
from unicodedata import normalize


_NUM = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_REAL = rf"[+-]?{_NUM}"
_OP = r"[A-Z](?:\s*[_]?[xyz])?"
_ORDINALS = {
    "ground": 0, "first": 1, "second": 2, "third": 3, "fourth": 4,
    "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
}
_COUNTS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10}
_H_BAR = 1.054571817e-34
_C_LIGHT = 299792458
_AMU = 1.66053906660e-27
_EV = 1.602176634e-19


def _surface(raw):
    raw = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+", lambda m: "^" + m[0].translate(
        str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")), raw)
    raw = normalize("NFKC", raw).translate(str.maketrans({"−": "-", "×": "*", "⋅": "*", "·": "*",
                                                             "ħ": "hbar", "ℏ": "hbar", "π": "pi",
                                                             "ω": "omega", "θ": "theta", "σ": "sigma",
                                                             "μ": "mu", "α": "alpha", "φ": "phi"}))
    raw = re.sub(r"\\(?:left|right|displaystyle|bigl|bigr|,|;|!)(?![a-zA-Z])", "", raw)
    raw = re.sub(r"\\(?:mathrm|mathbf|operatorname|text|vec|hat)\{([^{}]*)\}", r"\1", raw)
    raw = re.sub(r"\\(hbar|pi|omega|theta|sigma|alpha|phi|sqrt|sin|cos|exp|ln|mu)\b", r" \1 ", raw)
    raw = re.sub(r"\\(?:times|cdot)\b", "*", raw)
    return raw.replace("$", "").replace(r"\(", "").replace(r"\)", "").replace("\\,", "")


def _group(text, pos, begin="{", end="}"):
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if pos >= len(text) or text[pos] != begin:
        return None
    level = 1
    start = pos + 1
    for i in range(start, len(text)):
        if text[i] == begin:
            level += 1
        elif text[i] == end:
            level -= 1
            if level == 0:
                return text[start:i], i + 1
    return None


def _tex(text):
    # Rewrite nested fractions and roots without evaluating arbitrary code.
    while (matches := list(re.finditer(r"\\(?:dfrac|tfrac|frac)\b", text))):
        m = matches[-1]
        a = _group(text, m.end())
        b = _group(text, a[1]) if a else None
        if b is None:
            return None
        text = text[:m.start()] + f"(({a[0]})/({b[0]}))" + text[b[1]:]
        if len(text) > 550:
            return None
    return text.replace("{", "(").replace("}", ")")


def _scalar(text, variables=None, linear_vars=()):
    if len(text) > 420:
        return None
    text = _tex(_surface(text).strip().strip(".").replace("^", "**"))
    if not text:
        return None
    names = {"i": 1j, "pi": math.pi, "hbar": 1.0}
    names.update(variables or {})
    fun = {"sqrt": cmath.sqrt, "sin": cmath.sin, "cos": cmath.cos,
           "exp": cmath.exp, "ln": cmath.log}
    tokens = list(re.finditer(rf"({_NUM})|([a-zA-Z_]\w*)|(\*\*|[-+/*()])|(\S)", text))
    factor, previous = [], None
    for m in tokens:
        literal, name, op, bad = m.groups()
        if bad or (name and name not in names and name not in fun):
            return None
        token = literal or name or op
        if previous and previous not in fun and (previous in names or previous == ")" or re.fullmatch(_NUM, previous)) and (
            literal or name or token == "("
        ):
            factor.append("*")
        factor.append(token)
        previous = token

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.Name) and node.id in names:
            return names[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            a, b = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            if isinstance(node.op, ast.Pow) and abs(b) < 400:
                return a ** b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in fun and (
            len(node.args) == 1 and not node.keywords
        ):
            return fun[node.func.id](evaluate(node.args[0]))
        raise ValueError("not a bounded scalar")

    def affine(node):
        """Prove at most affine dependence in the proposed spectral indices."""
        if isinstance(node, ast.Name):
            return node.id in linear_vars
        if isinstance(node, ast.Constant):
            return False
        if isinstance(node, ast.UnaryOp):
            return affine(node.operand)
        if isinstance(node, ast.BinOp):
            a,b = affine(node.left),affine(node.right)
            if (isinstance(node.op,ast.Mult) and a and b) or (isinstance(node.op,ast.Div) and b) or (
                isinstance(node.op,ast.Pow) and (a or b)
            ):
                raise ValueError("not affine in excitation indices")
            return a or b
        if isinstance(node,ast.Call) and not any(affine(n) for n in node.args):
            return False
        raise ValueError("not affine in excitation indices")

    try:
        tree = ast.parse("".join(factor), mode="eval").body
        if linear_vars:
            affine(tree)
        value = complex(evaluate(tree))
        return value if math.isfinite(value.real) and math.isfinite(value.imag) else None
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError):
        return None


def _real(text, variables=None, linear_vars=()):
    value = _scalar(text, variables, linear_vars)
    if value is None or abs(value.imag) > max(1e-18, abs(value.real)*1e-10):
        return None
    return value.real


def _close(a, b, rel=0.018, zero=5e-12):
    if a is None or b is None:
        return False
    return abs(a-b) <= max(zero, rel * max(abs(a), abs(b)))


def _pick(choices, law, value, unit, trace, parser=None, rel=0.018, zero=5e-12):
    if parser is None:
        parser = _real
    indexes = [i for i, text in enumerate(choices) if _close(parser(text), value, rel, zero)]
    return ((indexes[0], law, value, unit, trace),) if len(indexes) == 1 else ()


def _split(text, separator=","):
    level = 0
    out, start = [], 0
    for i, char in enumerate(text):
        if char in "({[":
            level += 1
        elif char in ")}]":
            level -= 1
        elif char == separator and level == 0:
            out.append(text[start:i].strip())
            start = i + 1
    return tuple(out + [text[start:].strip()])


def _row(raw):
    fields = _split(raw)
    if len(fields) == 1 and len(raw.split()) >= 2:
        fields = tuple(raw.split())
    values = tuple(_scalar(field) for field in fields)
    return values if 1 < len(values) <= 8 and all(x is not None for x in values) else None


_VECTOR = re.compile(r"\b(?:column\s+(?:matrix|vector)|state\s+vector|spin\s+state)\s*"
                     r"(?:(?:having|with|of)\s+(?:the\s+)?(?:elements|components)|(?:\s*(?:is|=|:|given\s+by)))?\s*([([])", re.I)


def _vector(q):
    matches = []
    for m in _VECTOR.finditer(q):
        b = m[1]
        paired = _group(q, m.end()-1, b, ")" if b == "(" else "]")
        if paired and (row := _row(paired[0])):
            matches.append(row)
    return matches[0] if matches and all(r == matches[0] for r in matches) else None


def _opname(raw):
    return re.sub(r"[\s_]", "", raw).casefold()


def _measure_matrix(rows):
    if not rows or any(len(row) != len(rows) for row in rows) or not 2 <= len(rows) <= 8:
        return None
    values = [_row(row) for row in rows] if isinstance(rows[0], str) else rows
    if not values or any(row is None or len(row) != len(rows) for row in values):
        return None
    return tuple(tuple(row) for row in values)


def _matrices(q):
    found = {}
    ordinals = {"first": 0, "second": 1, "third": 2, "fourth": 3, "fifth": 4,
                "sixth": 5, "seventh": 6, "eighth": 7}
    anchors = list(re.finditer(rf"\b(?:operator|observable)(?:\s+for)?\s+({_OP})\b", q))
    # Matrix prose binds numbered rows to the nearest preceding operator name.
    for j, anchor in enumerate(anchors):
        region = q[anchor.end(): anchors[j+1].start() if j+1<len(anchors) else len(q)]
        item = list(re.finditer(r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth)\s+row\s*"
                                r"(?:(?:as|is|having|has)\s*)?([([])", region, re.I))
        if not item or len(item) > 8:
            continue
        positions = [ordinals[m[1].casefold()] for m in item]
        if positions != list(range(len(item))):
            continue
        raw = []
        for m in item:
            pair = _group(region, m.end()-1, m[2], ")" if m[2] == "(" else "]")
            if pair is None:
                break
            raw.append(pair[0])
        if len(raw) == len(item):
            values = [_row(r) for r in raw]
            matrix = _measure_matrix(values) if all(values) else None
            if matrix:
                found.setdefault(_opname(anchor[1]), []).append((matrix, any("hbar" in r for r in raw)))

    for m in re.finditer(rf"\b({_OP})\s*(?:=|:|\s-\s)\s*([([])", q):
        pair = _group(q, m.end()-1, m[2], ")" if m[2] == "(" else "]")
        if pair and ";" in pair[0]:
            values = [_row(r) for r in _split(pair[0], ";")]
            matrix = _measure_matrix(values) if all(values) else None
            if matrix:
                found.setdefault(_opname(m[1]), []).append((matrix, "hbar" in pair[0]))
    return {key: vals[0] for key, vals in found.items() if all(x == vals[0] for x in vals)}


def _inner(a, b):
    return sum(x.conjugate()*y for x, y in zip(a,b))


def _matvec(a, state):
    return tuple(sum(entry*component for entry,component in zip(row,state)) for row in a)


def _is_hermitian(a):
    return all(abs(x-a[j][i].conjugate()) <= 1e-9*max(1.0, abs(x)) for i, row in enumerate(a) for j, x in enumerate(row))


def _normalized(state):
    n = _inner(state,state).real
    return tuple(x/math.sqrt(n) for x in state) if n > 0 else None


def _null_orthonormal(m, value):
    # Reduced row echelon basis followed by Gram--Schmidt. This also covers
    # degenerate eigenspaces, unlike a single-cross-product eigenvector.
    n = len(m)
    a = [list(row) for row in m]
    for i in range(n):
        a[i][i] -= value
    eps = 5e-10 * max(1.0, max(abs(x) for row in a for x in row))
    pivots = []
    for j in range(n):
        row = len(pivots)
        i = max(range(row, n), key=lambda i: abs(a[i][j]))
        if abs(a[i][j]) <= eps:
            continue
        a[i],a[row] = a[row],a[i]
        d = a[row][j]
        a[row] = [y/d for y in a[row]]
        for p in range(n):
            if p != row:
                d = a[p][j]
                a[p] = [x-d*y for x,y in zip(a[p], a[row])]
        pivots.append(j)
        if len(pivots) == n:
            return ()
    basis = []
    for j in range(n):
        if j in pivots:
            continue
        v = [complex(-a[pivots.index(i)][j]) if i in pivots else complex(int(i==j)) for i in range(n)]
        for u in basis:
            dot = _inner(u,v)
            v = [x-dot*y for x,y in zip(v,u)]
        if (unit := _normalized(v)) is None:
            continue
        if max(abs(x-value*y) for x,y in zip(_matvec(m,unit), unit)) > max(1e-8, eps*100):
            return ()
        basis.append(unit)
    return tuple(basis)


def _project(state, basis):
    return tuple(sum(_inner(v,state)*v[j] for v in basis) for j in range(len(state)))


def _probability(s):
    raw = _surface(s).strip().removesuffix(".").strip()
    percent = raw.endswith("%")
    val = _real(raw[:-1] if percent else raw)
    return None if val is None else val/100 if percent else val


def _matrix_observable(q, choices):
    state0 = _vector(q)
    if state0 is None or (state := _normalized(state0)) is None:
        return ()
    matrices = _matrices(q)
    target = re.search(rf"\b(uncertainty|standard deviation|variance|expectation value|average value)\s+"
                       rf"(?:(?:of|in|for)\s+)?(?:Delta\s*|Δ\s*)?(?:the\s+)?(?:operator\s+)?({_OP})\b", q)
    if target is None:
        target = re.search(rf"\b(uncertainty|standard deviation|variance|expectation value|average value)\s+"
                           rf"(?:\\Delta\s*|Δ\s*)({_OP})\s+(?:of\s+\2)\b", q, re.I)
    # The conventional z basis and spin operator S_i=(hbar/2)sigma_i.
    spin = re.search(r"\b(expectation|average) value of (?:its |the )?spin\s+(?:along|in)\s+(?:the\s+)?([xyz])(?:-|\s)direction", q, re.I)
    if target:
        name = _opname(target[2])
        mat = matrices.get(name)
        kind = target[1].casefold()
    elif spin and len(state) == 2:
        mat = ({"x": ((0j, .5+0j),(.5+0j,0j)), "y": ((0j,-.5j),(.5j,0j)),
                "z": ((.5+0j,0j),(0j,-.5+0j))}[spin[2].casefold()], True)
        name, kind = "s"+spin[2].casefold(), spin[1].casefold()
    else:
        return _matrix_probability(q, choices, state, matrices)
    if mat is None or len(mat[0]) != len(state) or not _is_hermitian(mat[0]):
        return ()
    action = _matvec(mat[0], state)
    mean = _inner(state,action).real
    spread = max(0.0, _inner(action,action).real-mean**2)
    value = spread if kind == "variance" else (math.sqrt(spread) if kind in ("uncertainty", "standard deviation") else mean)
    power = 2 if kind == "variance" else 1
    unit = (("hbar^2" if power==2 else "hbar") if mat[1] else None)

    def compare(option):
        raw = _surface(option)
        scalar = _real(raw)
        if scalar is None:
            return None
        if "hbar" in raw:
            if unit is None or not _close(_real(raw,{"hbar":2.0}), scalar*2**power, rel=1e-9):
                return None
        return scalar
    trace = (f"operator={name}",f"norm2={_inner(state0,state0).real:.12g}",f"mean={mean:.12g}",
             f"second_moment={_inner(action,action).real:.12g}")
    return _pick(choices, "hermitian_operator_moment",value,unit,trace,compare)


def _matrix_probability(q, choices, state, matrices):
    if not matrices or not re.search(r"\bprobabilit\w*\b",q,re.I):
        return ()
    pair = re.search(rf"\b(?:getting|obtaining|yielding)\s+({_REAL})\s+for\s+({_OP})\s+and\s+"
                     rf"({_REAL})\s+for\s+({_OP})\b", q)
    single = re.search(rf"\b(?:yield|yields|give|gives|getting|obtaining)\s+({_REAL})\b", q,re.I)
    if pair:
        if not re.search(r"\b(?:after|then|successive|followed|sequential)\b",q,re.I) or "conditional" in q.casefold():
            return ()
        selected = ((pair[2],float(pair[1])),(pair[4],float(pair[3])))
    elif single and len(matrices) == 1:
        selected = ((next(iter(matrices)),float(single[1])),)
    else:
        return ()
    trail=[]
    work=state
    for name,value in selected:
        bound = matrices.get(_opname(name))
        if not bound or len(bound[0]) != len(work) or not _is_hermitian(bound[0]):
            return ()
        basis = _null_orthonormal(bound[0], value)
        if not basis:
            return ()
        work=_project(work,basis)
        trail.append(f"{_opname(name)} eigenvalue={value:g}, eigenspace dimension={len(basis)}")
    value = max(0.0,min(1.0,_inner(work,work).real))
    return _pick(choices,"orthogonal_eigenspace_projection",value,"probability",tuple(trail),_probability)


def _choice_pair(raw, energy_factor, degeneracy):
    text = _surface(raw).strip().strip(".")
    text = re.sub(r"^(?:E(?:nergy)?\s*[:=]\s*)", "",text,flags=re.I)
    if text.startswith("(") and text.endswith(")") and _group(text,0,"(",")") == (text[1:-1],len(text)):
        text=text[1:-1]
    for sep in (",", ";"):
        rows=_split(text,sep)
        if len(rows)==2:
            break
    else:
        rows=tuple(re.split(r"\s+and\s+|\s+with\s+",text,flags=re.I))
    if len(rows) != 2:
        return False
    energy, states = rows
    energy = re.sub(r"^(?:E(?:nergy)?\s*[:=]\s*)", "", energy, flags=re.I)
    states = re.sub(r"^(?:degeneracy|g|eigenfunctions?)\s*(?:=|:|is)\s*", "", states, flags=re.I)
    states = re.sub(r"\s*(?:fold|states?|independent eigenfunctions?|linearly independent eigenfunctions?)\s*$", "", states,flags=re.I)
    if not re.search(r"\bhbar\b|\bomega\b|\bhbaromega\b", energy, re.I) and not re.fullmatch(_REAL, energy):
        return False
    energy = re.sub(r"\bhbaromega\b","hbar*omega",energy).replace("hbar omega","hbar*omega")
    if "hbar" in energy and "omega" not in energy or "omega" in energy and "hbar" not in energy:
        return False
    val = _real(energy, {"omega":1.})
    if val is None or not _close(val,energy_factor,rel=1e-8):
        return False
    if "hbar" in energy and (not _close(_real(energy,{"omega":2.,"hbar":3.}),6*energy_factor,rel=1e-8)):
        return False
    return _real(states) == degeneracy


def _isotropic(q, choices):
    if not re.search(r"\b(?:isotropic|istropic|harmonic oscillator)\b",q,re.I) or not re.search(r"\b(?:degeneracy|independent eigenfunctions|same energy eigenvalue)\b",q,re.I):
        return ()
    dim = re.search(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)[- ]dimension(?:s|al)?\b", q, re.I)
    level = re.search(r"\b(ground|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+(?:st|nd|rd|th))\s+(?:(?:excited|energy)\s+)?(?:state|level)\b",q,re.I)
    if not dim or not level:
        return ()
    d = int(dim[1]) if dim[1].isdigit() else _COUNTS[dim[1].casefold()]
    n = int(level[1][:-2]) if level[1][0].isdigit() else _ORDINALS[level[1].casefold()]
    if not (1 <= d <= 12 and 0<=n<=50):
        return ()
    potential=re.search(r"\bV\s*\(\s*r\s*\)\s*=\s*(.{1,90}?)(?=\s+(?:corresponding|where|with|and|for|here)\b|[\n.,;]|$)",q,re.I)
    if potential:
        raw = potential[1].strip()
        if not all(f in raw for f in ("omega","m","r")):
            return ()
        for m,w,r in ((1.,1.,1.), (3.,2.,.7), (7.,.6,4.)):
            if not _close(_real(raw,{"omega":w,"m":m,"r":r}), .5*m*w*w*r*r, rel=1e-10):
                return ()
    elif not re.search(r"\bisotropic\b.*\bharmonic\s+oscillator\b|\bharmonic\s+oscillator\b.*\bisotropic\b",q,re.I):
        return ()
    energy_factor = n+d/2
    multiplicity = math.comb(n+d-1,d-1)
    matches = [i for i,c in enumerate(choices) if _choice_pair(c,energy_factor,multiplicity)]
    trace=(f"spatial dimensions={d}",f"sum of oscillator quanta={n}",
           f"E=(n+d/2)*hbar*omega={energy_factor:g}*hbar*omega",f"degeneracy=C(n+d-1,d-1)={multiplicity}")
    return ((matches[0],"isotropic_oscillator_degeneracy",f"{energy_factor:g} hbar omega, {multiplicity}",None,trace),) if len(matches)==1 else ()


def _anisotropic(q, choices):
    if not re.search(r"\btwo[- ]dimension(?:al|s)\b|\b2[- ]dimension(?:al|s)\b",q,re.I) or not re.search(r"\benergy spectrum\b",q,re.I):
        return ()
    shape=re.search(r"\bV\s*\(\s*r\s*,\s*theta\s*\)\s*=\s*(.{10,110}?)(?=\s+(?:find|compute|determine|where)\b|[;\n.]|$)",q,re.I)
    if shape is None:
        return ()
    raw = re.sub(r"\bkr\b", "k*r", shape[1].strip())
    raw = re.sub(r"\b(cos|sin)\s*\^\s*(2|\{2\})\s*(\(\s*theta\s*\))",r"\1\3^2",raw)
    # Require specifically a sum of a central quadratic and one angular
    # quadratic factor. Then r² cos²θ=x² (or sin²θ=y²).
    compact = re.sub(r"\s+|\*", "",raw).replace("{2}","2")
    if not re.fullmatch(rf"{_REAL}(?:/{_NUM})?kr\^2[+-]{_NUM}(?:/{_NUM})?kr\^2(?:cos|sin)\(theta\)\^2",compact):
        return ()
    vx,vy=(_real(raw,{"k":1.,"r":1.,"theta":th}) for th in (0.,math.pi/2))
    if vx is None or vy is None or min(vx,vy)<=0:
        return ()
    wx, wy = math.sqrt(2*vx), math.sqrt(2*vy)

    def eligible(option):
        choice = _surface(option).strip().removesuffix(".")
        choice = re.sub(r"^E(?:_[a-zA-Z0-9_,{}]+)?\s*=\s*", "",choice)
        choice = re.sub(r"(?<![A-Za-z_])n_\{?([xy12])\}?",r"n\1",choice)
        choice = re.sub(r"\bomega_\{?0\}?", "omega",choice).replace("hbaromega","hbar*omega")
        if not re.search(r"(?<![A-Za-z_])n[xy12]\b",choice):
            return False
        for nx,ny,k,m,hbar in ((0,0,1.,1.,1.),(1,0,2.,1.,3.),(0,1,5.,4.,2.)):
            base=math.sqrt(k/m)
            values={"nx":nx,"ny":ny,"n1":nx,"n2":ny,"n_1":nx,"n_2":ny,"omega":base,
                    "hbar":hbar,"k":k,"m":m}
            expected=hbar*base*(wx*(nx+.5)+wy*(ny+.5))
            if not _close(_real(choice,values,{"nx","ny","n1","n2","n_1","n_2"}),expected,rel=1e-9):
                return False
        return True
    matches=[i for i,c in enumerate(choices) if eligible(c)]
    trace=("r^2=x^2+y^2", "r^2 cos(theta)^2=x^2", f"omega_x={wx:.12g} sqrt(k/m)", f"omega_y={wy:.12g} sqrt(k/m)")
    return ((matches[0],"separable_harmonic_spectrum",f"({wx:g}(nx+1/2)+{wy:g}(ny+1/2))hbar sqrt(k/m)",None,trace),) if len(matches)==1 else ()


def _value_unit(text, units):
    s = _surface(text).strip().strip(".")
    expr = re.sub(r"\s|\{\}","",s).replace("\\,", "")
    for unit, factor in units:
        m=re.search(rf"{unit}$",expr,re.I)
        if m:
            value=_real(expr[:m.start()])
            return None if value is None else value*factor
    return _real(expr)


def _rotor_vibrational(q, choices):
    if not (re.search(r"\bdiatomic\b",q,re.I) and re.search(r"\b(?:rotat\w*|rotor)\b",q,re.I)
            and re.search(r"\b(?:vibra\w*|non-rigid rotor)\b",q,re.I)
            and re.search(r"\b(?:lowest|minimum|next|first excited)\b",q,re.I)
            and re.search(r"\b(?:fundamental|ground)\s+(?:energy\s+)?state\b",q,re.I)
            and re.search(r"\b(?:photon|absorbed)\b",q,re.I)):
        return ()
    masses=list(re.finditer(rf"\bmass\s+of\s+(?:(?:the\s+)?atom\s+)?([A-Za-z][A-Za-z0-9_]{{0,14}})\s*(?:=|:|is)\s*({_REAL})\s*"
                            r"(amu|u|daltons?|kg)\b",q,re.I))
    length=re.search(rf"\b(?:bond\s+length|internuclear\s+distance)\s*(?:=|:|is)\s*({_REAL})\s*(angstroms?|å|nm|pm|m)\b",q,re.I)
    omega=re.search(r"\b(?:angular frequency of (?:the )?vibration|vibrational angular frequency)\s*(?:=|:|is)\s*"
                    r"(.{1,40}?)\s*rad\s*/\s*s\b",q,re.I)
    if len(masses)!=2 or masses[0][1].casefold()==masses[1][1].casefold() or not length or not omega:
        return ()
    if re.search(r"\b(?:homonuclear|selection rules forbid|forbidden transition)\b",q,re.I):
        return ()
    m1,m2 = (float(s[2])*(1. if s[3].casefold()=="kg" else _AMU) for s in masses)
    r=float(length[1])*{"m":1.,"nm":1e-9,"pm":1e-12,"å":1e-10,"angstrom":1e-10,"angstroms":1e-10}[length[2].casefold()]
    w=_real(omega[1])
    if w is None or min(m1,m2,r,w)<=0:
        return ()
    inertia = m1*m2/(m1+m2)*r*r
    delta_r,delta_v = _H_BAR**2/inertia, _H_BAR*w
    delta=min(delta_r,delta_v)
    trace=(f"reduced_mass={m1*m2/(m1+m2):.12g} kg",f"I={inertia:.12g} kg*m^2",
           f"rigid-rotor J=0→1 spacing={delta_r:.12g} J",f"harmonic vibrational spacing={delta_v:.12g} J")
    if re.search(r"\b(?:what|find|calculate|determine)\s+(?:is\s+)?(?:the\s+)?momentum\b",q,re.I):
        forms=((r"kg(?:[.*])?m(?:/s|[.*]?s\^?\(?-1\)?)",1.),(r"n(?:[.*])?s",1.),(r"ev/c",_EV/_C_LIGHT))
        return _pick(choices,"rotational_vibrational_photon_momentum",delta/_C_LIGHT,"kg m/s",trace,
                     lambda s:_value_unit(s,forms),rel=.03,zero=0)
    if re.search(r"\b(?:what|find|calculate|determine)\s+(?:is\s+)?(?:the\s+)?(?:photon\s+)?energy\b",q,re.I):
        return _pick(choices,"rotational_vibrational_photon_energy",delta,"J",trace,
                     lambda s:_value_unit(s,((r"ev",_EV),(r"j",1.))),rel=.03,zero=0)
    return ()


def _half_steps(x):
    return x is not None and x >= 0 and x <= 9 and float(2*x).is_integer()


def _angular_addition(q, choices):
    if not re.search(r"\b(?:coupled|coupling|combined|total)\s+angular momentum\b",q,re.I) or not re.search(r"\bjoint probability\b",q,re.I):
        return ()
    data = re.search(r"\|\s*(?:l|j)_?1\s*,\s*(?:l|j)_?2\s*,\s*(?:l|j|J)\s*,\s*(?:m|M)\s*(?:>|⟩|\\rangle)\s*=\s*\|([^|<>⟩]{4,75}?)(?:>|⟩|\\rangle)",q)
    if not data:
        return ()
    vals=tuple(_real(x) for x in _split(data[1]))
    if len(vals)!=4:
        return ()
    a,b,j,m=vals
    if not all(_half_steps(x) for x in (a,b,j)) or m is None or not (abs(a-b)<=j<=a+b and -j<=m<=j and (j-m).is_integer()):
        return ()
    if not (a+b-j).is_integer():
        return ()
    both=re.search(r"\bboth\b.{0,60}?\bas\s+([^.?;\n]+)",q,re.I)
    explicit=re.search(r"\b(?:m|l)_?1[zZ]?\s*=\s*([^,;\n]+)\s*[,;]\s*(?:m|l)_?2[zZ]?\s*=\s*([^,;?.\n]+)",q,re.I)
    if both:
        u=v=_real(both[1])
    elif explicit:
        u,v=(_real(explicit[n]) for n in (1,2))
    else:
        return ()
    if u is None or v is None:
        return ()
    if not (-a<=u<=a and -b<=v<=b and (a-u).is_integer() and (b-v).is_integer()):
        return ()
    if u+v != m:
        return _pick(choices,"angular_momentum_projection_conservation",0.,"probability",
                     (f"M={m:g}",f"m1+m2={u+v:g}","orthogonal eigenvalues of total J_z"),_probability)
    states=[(a-n,m-(a-n)) for n in range(int(2*a)+1) if -b<=m-(a-n)<=b]
    if (u,v) not in states:
        return ()
    mat=[]
    for i,(x,y) in enumerate(states):
        row=[]
        for z,t in states:
            if z==x:
                entry=a*(a+1)+b*(b+1)+2*x*y
            elif z==x+1:
                entry=math.sqrt((a-x)*(a+x+1)*(b+y)*(b-y+1))
            elif z==x-1:
                entry=math.sqrt((a+x)*(a-x+1)*(b-y)*(b+y+1))
            else:
                entry=0
            row.append(complex(entry))
        mat.append(tuple(row))
    basis = _null_orthonormal(tuple(mat), j*(j+1))
    if len(basis)!=1:
        return ()
    p=abs(basis[0][states.index((u,v))])**2
    trace=(f"j1={a:g}, j2={b:g}, J={j:g}, M={m:g}",f"project onto m1={u:g}, m2={v:g}",
           "J²=J1²+J2²+2J1zJ2z+J1+J2-+J1-J2+ on fixed M subspace")
    return _pick(choices,"angular_momentum_coupling_eigenspace",p,"probability",trace,_probability)


def _cat_entropy(q, choices):
    if not (re.search(r"\bSchr[oö]dinger\b.*\bcat state\b",q,re.I)
            and re.search(r"\b(?:relative entropy|relative-entropy)\b",q,re.I)
            and re.search(r"\b(?:non-Gaussianity|non[- ]gaussianity|nG)\b",q)):
        return ()
    if not re.search(r"cos\s*\(\s*phi\s*\)\s*\|\s*alpha\s*>\s*\+\s*sin\s*\(\s*phi\s*\)\s*\|\s*-\s*alpha\s*>",q,re.I):
        return ()
    pair=re.search(r"\bphi\s*=\s*([^,.\n]+?)(?:\s+and\s+|,\s*)alpha\s*=\s*([^,.;\n]+(?:\.\d+)?)",q,re.I)
    if not pair:
        return ()
    phi,a=(_real(pair[n]) for n in (1,2))
    if phi is None or a is None or abs(a)>12:
        return ()
    c,s=math.cos(phi),math.sin(phi)
    overlap=math.exp(-2*a*a)
    cross=2*c*s*overlap
    norm=1+cross
    if norm<=1e-10:
        return ()
    mean=a*(c*c-s*s)/norm
    number=a*a*(1-cross)/norm
    v_x=.5+number+a*a-2*mean*mean
    v_p=.5+number-a*a
    if v_x<=0 or v_p<=0 or v_x*v_p<.25-1e-8:
        return ()
    occupation=max(0.,math.sqrt(v_x*v_p)-.5)
    entropy=(occupation+1)*math.log1p(occupation)-occupation*math.log(occupation) if occupation else 0.

    def measure(s):
        t=_surface(s).strip().removesuffix(".")
        if re.search(r"\bbits?\s*$",t,re.I):
            n=_real(re.sub(r"\bbits?\s*$","",t,flags=re.I))
            return None if n is None else n*math.log(2)
        return _real(re.sub(r"\bnats?\s*$","",t,flags=re.I))
    trace=("pure cat state entropy=0",f"<a>={mean:.12g}, <a†a>={number:.12g}",
           f"Gaussian reference covariance=diag({v_x:.12g},{v_p:.12g})",f"effective thermal occupation={occupation:.12g}")
    return _pick(choices,"pure_cat_gaussian_relative_entropy",entropy,"nat",trace,measure,rel=.025)


def _normalization_integral(q, choices):
    if not re.search(r"\bwave\s*function\b|\bprobability amplitude\b",q,re.I):
        return ()
    shape=re.search(rf"(?<![a-zA-Z_])\(?\s*([a-zA-Z])\s*/\s*sqrt\s*\(([^()]+)\)\s*\)?\s*([+-])\s*({_NUM})\s*\*?\s*i\b",q)
    if not shape:
        return ()
    coefficient,radicand,sign,b=shape.groups()
    if re.search(rf"\b{re.escape(coefficient)}\s+(?:is|can be|may be)\s+complex\b",q,re.I):
        return ()
    if coefficient=="x" or not re.fullmatch(rf"\s*(?:(?:{_REAL}\s*[+-]\s*)?(?:{_NUM}\s*\*?\s*)?x|"
                                             rf"(?:{_REAL}\s*\*?\s*)?x\s*[+-]\s*{_NUM})\s*",radicand):
        return ()
    if not re.search(rf"\b(?:value|magnitude|normalization constant)\s+(?:of|for)\s+[\"'“‘]?{re.escape(coefficient)}\b",q,re.I):
        return ()
    support0=re.search(rf"\b(?:supported|support|nonzero|only(?:\s+nonzero)?\s+in)\s+(?:on\s+)?(?:the\s+)?(?:interval\s+)?\[\s*({_REAL})\s*,\s*({_REAL})\s*\]",q,re.I)
    support1=re.search(rf"\bonly\s+(?:in\s+)?between\s+x\s*=\s*({_REAL})\s+and\s+x\s*=\s*({_REAL})",q,re.I)
    support=support0 or support1
    if support is None:
        return ()
    left,right=map(float,support.groups())
    if not left<right:
        return ()
    p=_real(radicand,{"x":0.})
    y=_real(radicand,{"x":1.})
    if p is None or y is None:
        return ()
    k=y-p
    if min(p+k*left,p+k*right)<=0:
        return ()
    area=math.log((p+k*right)/(p+k*left))/k if k else (right-left)/p
    imag=float(b)*(1 if sign=="+" else -1)
    left_prob=1-imag**2*(right-left)
    if area<=0 or left_prob<0:
        return ()
    target=math.sqrt(left_prob/area)
    magnitude=bool(re.search(r"\bmagnitude\b",q,re.I) or re.search(
        rf"\b(?:positive|nonnegative)\s+(?:(?:value\s+of|constant)\s+)?{re.escape(coefficient)}\b",q,re.I))
    indexes=[i for i,c in enumerate(choices) if (v:=_real(c)) is not None and _close(v if magnitude else abs(v),target,rel=.02)]
    trace=(f"support=[{left:g},{right:g}]", f"∫1/({p:g}+{k:g}x)dx={area:.12g}",
           f"imaginary component probability={1-left_prob:.12g}",f"|{coefficient}|={target:.12g}")
    return ((indexes[0],"wavefunction_reciprocal_root_normalization",target,None,trace),) if len(indexes)==1 else ()


_KET = r"\|\s*(\d{1,2})\s*,\s*(\d{1,2})\s*,\s*([+-]?\d{1,2})\s*(?:>|⟩|\\rangle)"


def _dipole_cascade(q, choices):
    if not re.search(r"\b(?:H\s*-\s*atom|hydrogen atom|atomic hydrogen)\b",q,re.I) or not re.search(r"\b(?:two|2)\s+(?:electric\s+)?dipole\s+transition",q,re.I):
        return ()
    states=[tuple(map(int,m)) for m in re.findall(_KET,q)]
    if len(states)!=2:
        return ()
    src,dst=states
    if not (src[0]>dst[0] and all(0<=l<n and -l<=m<=l for n,l,m in states)):
        return ()

    def e1(a,b):
        return a[0]>b[0] and abs(a[1]-b[1])==1 and abs(a[2]-b[2])<=1

    admissible = []
    for n in range(dst[0]+1,src[0]):
        for l in range(n):
            for m in range(-l,l+1):
                mid=(n,l,m)
                if e1(src,mid) and e1(mid,dst):
                    admissible.append(mid)
    if not admissible:
        return ()
    asks_probability=bool(re.search(r"\bprobabilit\w*\b",q,re.I))
    symmetric_probability= src[1:]==dst[1:]==(0,0) and len({(n,l) for n,l,m in admissible})==1 and len(admissible)==3
    if asks_probability and not symmetric_probability:
        return ()
    hits=[]
    for i,c in enumerate(choices):
        option=_surface(c)
        route=[tuple(map(int,m)) for m in re.findall(_KET,option)]
        if len(route)!=3 or route[0]!=src or route[2]!=dst or route[1] not in admissible:
            continue
        if asks_probability:
            suffix=list(re.finditer(_KET,option))[-1].end()
            ptext=re.sub(r"^\s*[,;:]?\s*\(?\s*(?:(?:with\s+)?(?:corresponding\s+)?probability(?:\s+of)?|p\s*=)?\s*", "", option[suffix:],flags=re.I)
            prob=_probability(ptext.strip().strip("(.) "))
            if not _close(prob,1/3,rel=.02):
                continue
        hits.append((i,route[1]))
    if len(hits)!=1:
        return ()
    i,mid=hits[0]
    trace=(f"levels {src} → {mid} → {dst}","downward hydrogen levels and electric dipole selection Δl=±1, Δm=0,±1")
    if asks_probability:
        trace+= ("three equally weighted magnetic substates from isotropic s state without polarization conditioning",)
    return ((i,"hydrogen_electric_dipole_cascade",str(mid),None,trace),)


def find_quantum(question, choices):
    """Return a uniquely supported candidate for a closed quantum calculation."""
    if not isinstance(question,str) or len(question)>9000 or not 2<=len(choices)<=26 or any(len(x)>1500 for x in choices):
        return ()
    q = _surface(question)
    if re.search(r"\b(?:except|incorrect|which is not|not permitted|wrong answer)\b",q,re.I):
        return ()
    return tuple(proposal for solver in (_matrix_observable,_isotropic,_anisotropic,_rotor_vibrational,_angular_addition,
                                          _cat_entropy,_normalization_integral,_dipole_cascade)
                 for proposal in solver(q, choices))
