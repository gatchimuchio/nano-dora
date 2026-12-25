# SPDX-License-Identifier: Apache-2.0
"""Candidate-independent numerical analysis with bounded exact rational models.

Each adapter requires complete operands, explicit iteration/mesh conventions,
and a single requested observable. Expressions are parsed, never evaluated
as Python. No problem identity, labels, target data, or nearest-answer guess.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import ast
import re

N = r"[+-]?(?:\d{1,12}(?:\.\d{1,12})?|\.\d{1,12})(?:/\d{1,12})?"
V = rf"\[\s*{N}(?:\s*,\s*{N}){{0,31}}\s*\]"
P = rf"\(\s*{N}\s*,\s*{N}\s*\)"
PAIRS = rf"{P}(?:\s*,\s*{P}){{1,15}}"
ASK = r"(?:calculate|compute|find|determine|what is|approximate) (?:the )?"
BAD = (ValueError, TypeError, AttributeError, ArithmeticError, RecursionError, IndexError, KeyError)


def bounded(x):
    v = F(x)
    if max(v.numerator.bit_length(), v.denominator.bit_length()) > 1024:
        raise ValueError("exact arithmetic budget")
    return v


def number(raw):
    s = raw.strip().replace("−", "-")
    s = re.sub(r"\\frac\s*\{([+-]?\d{1,12})\}\s*\{(\d{1,12})\}", r"\1/\2", s)
    if not re.fullmatch(N, s):
        raise ValueError("exact scalar syntax")
    return bounded(s)


def vector(raw):
    if not re.fullmatch(V, raw):
        raise ValueError("bounded list syntax")
    return tuple(number(s) for s in raw[1:-1].split(","))


def points(raw):
    if not re.fullmatch(PAIRS, raw):
        raise ValueError("bounded point syntax")
    rows = tuple(tuple(number(x) for x in m[0][1:-1].split(",")) for m in re.finditer(P,raw))
    if len({x for x,_ in rows}) != len(rows):
        raise ValueError("duplicate abscissa")
    return rows


@dataclass(frozen=True)
class Expression:
    source: str
    tree: object

    @staticmethod
    def parse(text):
        s = text.strip().replace("−","-").replace("^","**").replace("×","*")
        # Multiplication by a numeric coefficient in conventional notation.
        s = re.sub(r"(?<=\d)(?=[xy(])|(?<=\))(?=[xy(])|(?<=[xy])(?=\()", "*",s)
        if not s or len(s)>240 or not re.fullmatch(r"[0-9xy+\-*/().\s]+",s):
            raise ValueError("expression syntax")
        tree = ast.parse(s, mode="eval").body
        if sum(1 for _ in ast.walk(tree))>80:
            raise ValueError("expression budget")
        return Expression(s,tree)

    def dual(self,x,y=None):
        """Exact value and derivative in x. y is an independent parameter."""
        def calc(node):
            if isinstance(node,ast.Constant) and type(node.value) in (int,float):
                return number(ast.get_source_segment(self.source,node)),F(0)
            if isinstance(node,ast.Name):
                if node.id=="x": return bounded(x),F(1)
                if node.id=="y" and y is not None: return bounded(y),F(0)
                raise ValueError("unbound variable")
            if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
                a,b=calc(node.operand)
                return (a,b) if isinstance(node.op,ast.UAdd) else (-a,-b)
            if not isinstance(node,ast.BinOp):
                raise ValueError("unsupported operation")
            a,da=calc(node.left); b,db=calc(node.right)
            if isinstance(node.op,ast.Add): r=(a+b,da+db)
            elif isinstance(node.op,ast.Sub): r=(a-b,da-db)
            elif isinstance(node.op,ast.Mult): r=(a*b,da*b+a*db)
            elif isinstance(node.op,ast.Div): r=(a/b,(da*b-a*db)/(b*b))
            elif isinstance(node.op,ast.Pow):
                if b.denominator!=1 or abs(b)>12 or db or not isinstance(node.right,(ast.Constant,ast.UnaryOp)):
                    raise ValueError("nonconstant exponent")
                k=int(b)
                if not a and k<=0: raise ValueError("undefined power")
                r=(a**k,F(0) if k==0 else k*a**(k-1)*da)
            else: raise ValueError("unsupported operation")
            return tuple(bounded(v) for v in r)
        return calc(self.tree)

    def value(self,x,y=None): return self.dual(x,y)[0]


def newton(expr,x,steps):
    x=F(x)
    if type(steps) is not int or not 1<=steps<=12: raise ValueError("iteration count")
    for _ in range(steps):
        f,df=expr.dual(x)
        if not df:raise ValueError("zero derivative")
        x=bounded(x-f/df)
    return x


def bisection(expr,a,b,steps):
    a,b=F(a),F(b)
    if not a<b or type(steps) is not int or not 1<=steps<=64:raise ValueError("interval")
    fa,fb=expr.value(a),expr.value(b)
    if fa*fb>=0:raise ValueError("no strict sign bracket")
    for k in range(steps):
        mid=(a+b)/2
        fm=expr.value(mid)
        if not fm:
            if k!=steps-1:raise ValueError('root reached before requested midpoint')
            return mid
        if k==steps-1: return mid
        if fm*fa>0:a,fa=mid,fm
        else:b,fb=mid,fm
    raise ValueError("missing midpoint")


def ode_steps(expr,x,y,h,target,method):
    x,y,h,target=map(F,(x,y,h,target))
    count=(target-x)/h
    if count.denominator!=1 or not 1<=count<=64:raise ValueError("mesh does not reach target")
    for _ in range(int(count)):
        k1=expr.value(x,y)
        if method=="euler": y=bounded(y+h*k1)
        elif method=="rk4":
            k2=expr.value(x+h/2,y+h*k1/2)
            k3=expr.value(x+h/2,y+h*k2/2)
            k4=expr.value(x+h,y+h*k3)
            y=bounded(y+h*(k1+2*k2+2*k3+k4)/6)
        else: raise ValueError("unspecified method")
        x=bounded(x+h)
    return y


def difference(expr,x,h,kind):
    if not h>0:raise ValueError("step must be positive")
    if kind=="forward":return (expr.value(x+h)-expr.value(x))/h
    if kind=="backward":return (expr.value(x)-expr.value(x-h))/h
    if kind=="central":return (expr.value(x+h)-expr.value(x-h))/(2*h)
    if kind=="second derivative":return (expr.value(x+h)-2*expr.value(x)+expr.value(x-h))/(h*h)
    raise ValueError("difference convention")


def quadrature(values,h,method):
    if len(values)<2 or h<=0:raise ValueError("mesh")
    if method=="trapezoidal":return h*(values[0]+values[-1]+2*sum(values[1:-1]))/2
    if method=="simpson":
        if len(values)%2!=1:raise ValueError("Simpson 1/3 needs even number of panels")
        return h*(values[0]+values[-1]+4*sum(values[1:-1:2])+2*sum(values[2:-1:2]))/3
    raise ValueError("unknown quadrature convention")


def lagrange(rows,target):
    total=F(0)
    for xi,yi in rows:
        term=yi
        for xj,_ in rows:
            if xj!=xi:term=bounded(term*(target-xj)/(xi-xj))
        total=bounded(total+term)
    if target in {x for x,_ in rows} and total!=dict(rows)[target]:
        raise ValueError("interpolation invariant")
    return total


def regression(rows):
    n=len(rows); xbar=sum(x for x,_ in rows)/n; ybar=sum(y for _,y in rows)/n
    slope=sum((x-xbar)*(y-ybar) for x,y in rows)/sum((x-xbar)**2 for x,_ in rows)
    intercept=ybar-slope*xbar
    # Both normal equations are checked against the original observations.
    err=[(x,y-intercept-slope*x) for x,y in rows]
    if sum(e for _,e in err) or sum(x*e for x,e in err):raise ValueError("normal equation mismatch")
    return slope,intercept


def task(question):
    q=" ".join(question.lower().replace("−","-").replace("’","'").split()).rstrip("?. ")
    r=[]
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?newton(?:-raphson|[' ]s)?(?: method)? (?:to solve|for|on) (?:f\(x\)\s*=\s*)?(.+?)\s*=\s*0(?:,| with| starting (?:from|at))\s*(?:starting (?:value |from |at )?)?x_?0\s*=\s*({N})[.;,]\s*(?:{ASK}|give )x_?(\d{{1,2}})",q):
        expr=Expression.parse(m[1])
        r.append(("newton_step",f"x[k+1]=x[k]-f(x[k])/f'(x[k]); f={expr.source}; x0={m[2]}; k={m[3]}", newton(expr,number(m[2]),int(m[3]))))
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?newton(?:-raphson|[' ]s)?(?: method)? (?:for|on) f\(x\)\s*=\s*(.+?)[.;,]\s*(?:starting (?:value |from |at )?)?x_?0\s*=\s*({N})[.;,]\s*{ASK}(?:the )?(?:approximation|value)(?: of x)? after (\d{{1,2}}) iterations?",q):
        expr=Expression.parse(m[1])
        r.append(("newton_step",f"Newton recurrence; f={expr.source}; x0={m[2]}; k={m[3]}",newton(expr,number(m[2]),int(m[3]))))
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?bisection method (?:to solve|for) (?:f\(x\)\s*=\s*)?(.+?)\s*=\s*0 on (?:the )?interval \[\s*({N})\s*,\s*({N})\s*\][.;,]\s*{ASK}(?:midpoint after|midpoint at iteration|midpoint at step) (\d{{1,2}})(?: iterations?| steps?)?",q):
        expr=Expression.parse(m[1]); n=int(m[4])
        r.append(("bisection_midpoint",f"f={expr.source}; bracket [{m[2]},{m[3]}]; midpoint {n}",bisection(expr,number(m[2]),number(m[3]),n)))
    # Explicit forward Euler/RK4 with a stated step and endpoint.
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?(forward euler(?:'s)?(?: method)?|euler(?:'s)? method|(?:classical )?(?:fourth[- ]order runge[- ]kutta|runge[- ]kutta fourth[- ]order|rk4)(?: method)?) (?:to (?:approximate|solve)|for) (?:the )?(?:initial value problem )?(?:dy/dx|y')\s*=\s*(.+?),\s*y\(\s*({N})\s*\)\s*=\s*({N})(?:[,.;]|\s+with)\s*(?:with )?(?:(?:step size|step)(?:\s+h)?\s*=?|h\s*=)\s*({N})[.;,]\s*{ASK}y\(\s*({N})\s*\)",q):
        mode="euler" if "euler" in m[1] else "rk4"; expr=Expression.parse(m[2])
        r.append((mode,f"{mode}; f(x,y)={expr.source}; initial=({m[3]},{m[4]}); h={m[5]}; x={m[6]}",ode_steps(expr,*map(number,m.groups()[2:]),mode)))
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?(forward|backward|central|second derivative) (?:finite )?difference (?:formula|method) (?:for|to approximate) (?:f'(?:\(x\))?|f''(?:\(x\))?|(?:the )?derivative) (?:of )?f\(x\)\s*=\s*(.+?) at x\s*=\s*({N}) (?:with|using) (?:step size )?h\s*=\s*({N})",q):
        # Preserve requested derivative order.
        if (m[1]=="second derivative") != ("f''" in q):return None
        expr=Expression.parse(m[2]); h=number(m[4])
        r.append(("difference_"+m[1].replace(" ","_"),f"explicit {m[1]} finite difference; f={expr.source}; x={m[3]}; h={h}",difference(expr,number(m[3]),h,m[1])))
    # A complete tabulation at a uniform mesh. Simpson 1/3 is explicit.
    if m:=re.fullmatch(rf"(?:use|apply) (?:the )?(?:composite )?(trapezoidal|simpson(?:'s)? 1/3) rule (?:to integrate|for) (?:the )?(?:equally spaced )?(?:function values|ordinates|samples) (?:f\s*=\s*)?({V})(?:,| with) (?:spacing |step size )?h\s*=\s*({N})",q):
        mode="trapezoidal" if m[1]=="trapezoidal" else "simpson"
        r.append(("table_"+mode,f"uniform samples {m[2]}; panel width {m[3]}; standard {mode} weights",quadrature(vector(m[2]),number(m[3]),mode)))
    if m:=re.fullmatch(rf"(?:use|apply) (?:lagrange(?:'s)?|polynomial) interpolation (?:with|through|for) (?:the )?(?:points )?({PAIRS})[.;,]\s*{ASK}(?:the )?(?:interpolated )?value at x\s*=\s*({N})",q):
        rows=points(m[1]); x=number(m[2]); r.append(("polynomial_interpolation",f"Lagrange basis, points={rows}, target x={x}",lagrange(rows,x)))
    if m:=re.fullmatch(rf"(?:fit|find) (?:the )?(?:ordinary )?least[- ]squares line y\s*=\s*(?:a\s*\+\s*b\s*x|b\s*x\s*\+\s*a) (?:through|to|for) (?:the )?(?:points )?({PAIRS})[.;,]\s*{ASK}(slope(?: b)?|intercept(?: a)?)",q):
        rows=points(m[1]); a,b=regression(rows)
        r.append(("ols_"+m[2].split()[0],f"OLS normal equations with intercept; points={rows}; (slope,intercept)=({a},{b})",a if m[2].startswith("slope") else b))
    return r[0] if len(r)==1 else None


def infer(question,choices):
    if not isinstance(question,str) or len(question)>2000 or not 2<=len(choices)<=26:return None
    try:
        t=task(question)
        if t is None:return None
        rule,trace,value=t
        value=bounded(value)
        values=[number(c) for c in choices]
        hits=[i for i,c in enumerate(values) if c==value]
        if len(hits)==1:return hits[0],"numerical_"+rule,trace,str(value)
    except (*BAD,SyntaxError):return None
