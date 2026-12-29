# SPDX-License-Identifier: Apache-2.0
"""Independent exact dimensional systems and Buckingham scaling.

Every quantity, unknown, and equality is explicit.  Linear elimination is
over rational dimension exponents, not numerical fits or candidate values.
The number of dimensionless groups is the dimension of the kernel, not the
number of quantities minus the number of base units mentioned in the text.
"""
import ast
import re
from fractions import Fraction as F

from .dimensional_laws import _ZERO, _DECL, _dimensional_choice, _fmt, _number, _tree, _strip_math

ID = r"[A-Za-z_][A-Za-z0-9_]{0,15}"
_HEADER = re.compile(r"^(?:(?:dimensional (?:system|analysis|scaling)|buckingham (?:pi|π)(?: theorem| analysis)?)\s*:\s*)?", re.I)
_ASK = re.compile(r"\b(?:what\s+(?:is|are)|how many|find|determine|calculate|which)\s+", re.I)
_UNKNOWN = re.compile(rf"(?:(?:unknown dimensions?\s*:\s*)(?P<a>{ID}(?:\s*,\s*{ID})*)|(?P<b>{ID}(?:\s*(?:,|and)\s*{ID})*)\s+ha(?:s|ve)\s+unknown dimensions?)", re.I)
_EQ = re.compile(r"^(?:equation\s*:\s*|given\s+|using\s+|from\s+)?", re.I)
_DECL_SIMPLE = re.compile(rf"({ID})\s*:\s*(.+)")
_DIMS = len(_ZERO)

def _rref(rows, cols):
    """Reduced row echelon form for coefficients followed by any RHS columns."""
    a = [list(map(F, row)) for row in rows]
    if any(len(row) < cols or len(row) != len(a[0]) for row in a):
        raise ValueError("rectangular matrix")
    pivots = []
    for j in range(cols):
        i = next((i for i in range(len(pivots), len(a)) if a[i][j]), None)
        if i is None:
            continue
        r = len(pivots)
        a[r], a[i] = a[i], a[r]
        p = a[r][j]
        a[r] = [v/p for v in a[r]]
        for k, row in enumerate(a):
            if k != r and row[j]:
                f = row[j]
                a[k] = [x-f*y for x,y in zip(row,a[r])]
        if any(v.numerator.bit_length() > 256 or v.denominator.bit_length() > 256
               for row in a for v in row):
            raise ValueError("dimension elimination bound")
        pivots.append(j)
    return a, tuple(pivots)

def _unique_targets(rows, unknowns):
    a, pivots = _rref(rows, unknowns)
    free = set(range(unknowns)) - set(pivots)
    if any(not any(row[:unknowns]) and any(row[unknowns:]) for row in a):
        raise ValueError("inconsistent dimensional constraints")
    return {j: tuple(row[unknowns:]) for j,row in zip(pivots,a)
            if not any(row[k] for k in free)}

def _source(raw):
    raw = _HEADER.sub("", raw.strip(), count=1).strip(" ;.")
    known, unknown, eqs = {}, [], []
    for clause in re.split(r"\s*;\s*|(?<=\S)\.\s+", raw):
        s = clause.strip().rstrip(".")
        if not s:
            raise ValueError("empty declaration")
        if m := _UNKNOWN.fullmatch(s):
            names = re.split(r"\s*(?:,|\band\b)\s*", m["a"] or m["b"])
            if len(set(names)) != len(names) or any(n in known or n in unknown for n in names):
                raise ValueError("duplicate unknown")
            unknown.extend(names)
        elif (m := _DECL.fullmatch(s)) or (m := _DECL_SIMPLE.fullmatch(s)):
            n, d = m.groups()
            if n in known or n in unknown:
                raise ValueError("duplicate quantity")
            v = _dimensional_choice(d, bases=bool(re.search(r"\bdimensions?\s+of\s+", s, re.I)))
            if v is None or len(v) != _DIMS:
                raise ValueError("dimension declaration")
            known[n] = tuple(map(F,v))
        elif s.count("=") == 1:
            eqs.append(_EQ.sub("", s, count=1))
        else:
            raise ValueError("incomplete declaration")
    if not known or len(known)+len(unknown)>18 or len(eqs)>12:
        raise ValueError("dimension system size")
    return known, tuple(unknown), tuple(eqs)

def _scale(v,k):return tuple(x*k for x in v)
def _add(a,b):return tuple(x+y for x,y in zip(a,b))
def _minus(a,b):return _add(a,_scale(b,-1))

def _expr(node, known, unknown, constraints):
    n = len(unknown)
    zero = (F(0),)*(n+_DIMS)
    if isinstance(node, ast.Name):
        if node.id in known:
            return zero[:n]+known[node.id]
        if node.id in unknown:
            return tuple(F(i==unknown.index(node.id)) for i in range(n))+zero[n:]
        raise ValueError("undeclared variable")
    if isinstance(node, ast.Constant):
        if not _number(node):
            raise ValueError("zero has no intrinsic dimensional signature")
        return zero
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
        return _expr(node.operand,known,unknown,constraints)
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="sqrt" and len(node.args)==1 and not node.keywords:
        return _scale(_expr(node.args[0],known,unknown,constraints),F(1,2))
    if isinstance(node,ast.BinOp):
        a = _expr(node.left,known,unknown,constraints)
        if isinstance(node.op,ast.Pow):
            k = _number(node.right)
            if abs(k)>16 or k.denominator>16:
                raise ValueError("dimension exponent bound")
            return _scale(a,k)
        b = _expr(node.right,known,unknown,constraints)
        if isinstance(node.op,ast.Mult):return _add(a,b)
        if isinstance(node.op,ast.Div):return _minus(a,b)
        if isinstance(node.op,(ast.Add,ast.Sub)):
            constraints.append(_minus(a,b))
            return a
    raise ValueError("expression outside homogeneous dimension grammar")

def _equations(eqs,known,unknown):
    constraints=[]
    for eq in eqs:
        lhs,rhs=eq.split("=")
        a,b=(_expr(_tree(e),known,unknown,constraints) for e in (lhs,rhs))
        constraints.append(_minus(a,b))
    n=len(unknown)
    return tuple(row[:n]+_scale(row[n:],-1) for row in constraints)

def _dimension_rank(known):
    _, pivots = _rref(tuple(zip(*known.values())),len(known))
    return len(pivots)

def _monomial(node,known,powers):
    # Return a constant vector and columns for the unknown scalar exponents.
    n=len(powers); zero=(F(0),)*_DIMS
    if isinstance(node,ast.Name) and node.id in known:
        return (known[node.id],)+(zero,)*n
    if isinstance(node,ast.Constant) or isinstance(node,ast.UnaryOp):
        if not _number(node):raise ValueError("zero scaling coefficient")
        return (zero,)*(n+1)
    if not isinstance(node,ast.BinOp):
        raise ValueError("scaling requires a monomial")
    if isinstance(node.op,ast.Pow):
        a=_monomial(node.left,known,powers)
        if isinstance(node.right,ast.Name) and node.right.id in powers:
            if any(any(v) for v in a[1:]):raise ValueError("nonlinear exponent")
            return (zero,)+tuple(a[0] if k==node.right.id else zero for k in powers)
        p=_number(node.right)
        if abs(p)>16 or p.denominator>16:raise ValueError("exponent bound")
        return tuple(_scale(v,p) for v in a)
    a=_monomial(node.left,known,powers);b=_monomial(node.right,known,powers)
    if isinstance(node.op,ast.Mult):return tuple(_add(v,w) for v,w in zip(a,b))
    if isinstance(node.op,ast.Div):return tuple(_minus(v,w) for v,w in zip(a,b))
    raise ValueError("nonmonomial scaling")

def _scaling(equation, known, powers):
    if equation.count("=")!=1:raise ValueError("scaling equality")
    a,b=(_monomial(_tree(e),known,powers) for e in equation.split("="))
    d=tuple(_minus(v,w) for v,w in zip(a,b))
    rows=tuple(tuple(x)+(-d[0][i],) for i,x in enumerate(zip(*d[1:])))
    solutions=_unique_targets(rows,len(powers))
    if len(solutions)!=len(powers):raise ValueError("nonunique exponents")
    return tuple(solutions[i][0] for i in range(len(powers)))

def _choice_tuple(raw,count):
    m=re.fullmatch(r"\s*(?:\(([^\[\]()]+)\)|\[([^\[\]()]+)\])\s*",raw)
    if not m: return None
    parts=(m[1] or m[2]).split(",")
    if len(parts)!=count:return None
    return tuple(F(p.strip()) for p in parts)

def find_dimensional_system_r29(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=4096 or not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>256 for c in choices):return ()
    q=question.strip().rstrip(" .?!")
    ask=_ASK.search(q)
    if ask is None:return ()
    goal=q[ask.start():]
    try:
        known,unknown,eqs=_source(q[:ask.start()])
        trace=tuple(f"{k}={_fmt(d)}" for k,d in known.items())
        if re.fullmatch(r"(?:what is the (?:number|count) of|how many|(?:find|determine|calculate) the number of) independent dimensionless (?:groups|products|pi groups)(?: are there| can be formed)?",goal,re.I):
            if unknown or eqs:return ()
            rank=_dimension_rank(known);v=len(known)-rank
            expected=F(v);answers=tuple(F(c.strip()) for c in choices)
            law="r29_buckingham_nullity";display=str(v)
            trace+=(f"rank={rank}; quantities={len(known)}; nullity={v}",)
        elif m:=re.fullmatch(rf"(?:what (?:are|is) the|(?:find|determine|calculate) the) (?:dimensions?|units?) of ({ID})",goal,re.I):
            if len(unknown)<2 or m[1] not in unknown or not eqs:return ()
            rows=_equations(eqs,known,unknown);solved=_unique_targets(rows,len(unknown))
            expected=solved.get(unknown.index(m[1]))
            if expected is None:return ()
            answers=tuple(_dimensional_choice(c,bases="dimension" in goal.lower()) for c in choices)
            law="r29_joint_dimensional_elimination";display=_fmt(expected)
            trace+=tuple(f"equation={eq}" for eq in eqs)+(f"uniquely determined={m[1]}",f"dimension={display}")
        elif re.fullmatch(r"which (?:of the following )?(?:expression|product|combination) is dimensionless",goal,re.I):
            if unknown or eqs:return ()
            answers=[]
            for c in choices:
                conditions=[];v=_expr(_tree(c),known,(),conditions)
                if any(any(x) for x in conditions):
                    answers.append(None)
                else:answers.append(v)
            expected=_ZERO;law="r29_dimensionless_expression";display="dimensionless"
            trace+=("candidate expressions checked for dimensional homogeneity",)
        elif m:=re.fullmatch(rf"(?:find|determine|calculate|what are) (?:the )?exponents?\s*\(\s*({ID}(?:\s*,\s*{ID}){{1,7}})\s*\) in (.+)",goal,re.I):
            powers=tuple(p.strip() for p in m[1].split(","))
            if unknown or eqs or len(set(powers))!=len(powers) or set(powers)&set(known):return ()
            expected=_scaling(m[2],known,powers)
            answers=tuple(_choice_tuple(c,len(powers)) for c in choices)
            if None in answers:return ()
            law="r29_monomial_dimension_exponents";display="("+", ".join(map(str,expected))+")"
            trace+=(f"monomial={m[2]}",f"exponents={powers}; unique={display}")
        else:return ()
        if law=="r29_joint_dimensional_elimination" and None in answers:return ()
        hits=[i for i,a in enumerate(answers) if a==expected]
        if len(hits)==1:return ((hits[0],law,display,None,trace),)
    except (ValueError,TypeError,ArithmeticError,SyntaxError,RecursionError,IndexError):
        pass
    return ()
