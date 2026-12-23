# SPDX-License-Identifier: Apache-2.0
"""Exact bounded symbolic arithmetic and calculus.

Expressions are rational functions of algebraic and elementary-function
atoms. Polynomial cross multiplication verifies identities; differentiation
uses the ordinary chain and quotient rules. No eval, sampled agreement,
candidate-derived premises, stored questions, or trained model is used.
All equalities are on the common domain of the original expressions.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
import math
import re

_MAX_TERMS=96
_MAX_FACTOR=24
_MAX_BITS=2048
_BAD=(ValueError,ArithmeticError,RecursionError,IndexError,TypeError)


def _check(poly):
    out={k:F(v) for k,v in poly.items() if v}
    if len(out)>_MAX_TERMS or any(len(k)>_MAX_FACTOR or
        max(v.numerator.bit_length(),v.denominator.bit_length())>_MAX_BITS for k,v in out.items()):
        raise ValueError("symbolic budget")
    return out


def _sort(seq):
    return tuple(sorted(seq,key=repr))


def _padd(a,b,scale=1):
    return _check({k:a.get(k,0)+scale*b.get(k,0) for k in a.keys()|b.keys()})


def _pmul(a,b):
    if len(a)*len(b)>4096: raise ValueError("product budget")
    out={}
    for ma,va in a.items():
        for mb,vb in b.items():
            key=_sort((*ma,*mb))
            out[key]=out.get(key,0)+va*vb
    return _check(out)


def _constant(p):
    if any(k for k in p): return None
    return p.get((),F(0))


def _terms(p):
    return tuple(sorted(_check(p).items(),key=lambda item:repr(item[0])))


def _atom_poly(a):
    return {(a,):F(1)}


def _reduce_trig(poly):
    """Canonical sin(u)^2+cos(u)^2 relation for identical argument trees."""
    pending=list(poly.items()); out={};steps=0
    while pending:
        key,value=pending.pop()
        if not value: continue
        root=next((a for a in key if a[0]=="power" and a[2]==F(1,2) and
                   key.count(a)>=2 and _constant(a[1].d) is not None),None)
        if root is not None:
            steps+=1
            if steps>192: raise ValueError("radical expansion budget")
            rem=list(key);rem.remove(root);rem.remove(root)
            den=_constant(root[1].d)
            for k,c in root[1].n.items():
                pending.append((_sort((*rem,*k)),value*c/den))
            if len(pending)>192: raise ValueError("radical expansion budget")
            continue
        sine=next((a for a in key if a[0]=="sin" and key.count(a)>=2),None)
        if sine is None:
            out[key]=out.get(key,0)+value
            continue
        steps+=1
        if steps>192: raise ValueError("trigonometric expansion budget")
        rem=list(key);rem.remove(sine);rem.remove(sine)
        pending.append((_sort(rem),value))
        cosine=("cos",sine[1])
        pending.append((_sort((*rem,cosine,cosine)),-value))
        if len(pending)>192: raise ValueError("trigonometric expansion budget")
    return _check(out)


@dataclass(frozen=True)
class Rational:
    numerator:tuple
    denominator:tuple

    @property
    def n(self): return dict(self.numerator)
    @property
    def d(self): return dict(self.denominator)

    def scalar(self):
        a,b=_constant(self.n),_constant(self.d)
        return a/b if a is not None and b is not None and b else None

    def __add__(self,b):
        return _make(_padd(_pmul(self.n,b.d),_pmul(b.n,self.d)),_pmul(self.d,b.d))
    def __neg__(self):
        return _make({m:-v for m,v in self.n.items()},self.d)
    def __sub__(self,b): return self+-b
    def __mul__(self,b): return _make(_pmul(self.n,b.n),_pmul(self.d,b.d))
    def __truediv__(self,b): return _make(_pmul(self.n,b.d),_pmul(self.d,b.n))

    def equal(self,b):
        return not _reduce_trig(_padd(_pmul(self.n,b.d),_pmul(b.n,self.d),-1))


def _make(n,d):
    n,d=_reduce_trig(n),_reduce_trig(d)
    if not d: raise ZeroDivisionError
    if not n: return Rational((),(((),F(1)),))
    # Canonicalize common monomial factors and scalar coefficients.
    keys=tuple(n)+tuple(d)
    common=list(keys[0])
    for key in keys[1:]:
        rest=list(key)
        retained=[]
        for el in common:
            if el in rest:
                rest.remove(el);retained.append(el)
        common=retained
    if common:
        def divide(p):
            out={}
            for k,v in p.items():
                rem=list(k)
                for a in common: rem.remove(a)
                out[tuple(rem)]=v
            return out
        n,d=divide(n),divide(d)
    lead=d[min(d,key=repr)]
    n={k:v/lead for k,v in n.items()}
    d={k:v/lead for k,v in d.items()}
    if n==d: return Rational((((),F(1)),),(((),F(1)),))
    return Rational(_terms(n),_terms(d))


def const(v):
    v=F(v)
    return _make({():v} if v else {},{():F(1)})


def atom(name,*args):
    return _make(_atom_poly((name,*args)),{():F(1)})


def variable(name): return atom("var",name)


def _power(a,b):
    exponent=b.scalar()
    if exponent is not None and exponent.denominator==1:
        n=int(exponent)
        if abs(n)>100: raise ValueError("power budget")
        if n==0:
            if not a.n: raise ValueError("0^0")
            return const(1)
        if n<0: return const(1)/_power(a,const(-n))
        result=const(1)
        while n:
            if n&1: result=result*a
            n//=2
            if n: a=a*a
        return result
    if exponent is not None and abs(exponent)>100: raise ValueError("power budget")
    if a.equal(atom("e")):
        return function("exp",b)
    if exponent is not None and exponent.denominator==2:
        s=a.scalar()
        if s is not None:
            if s<0: raise ValueError("nonreal")
            x,y=math.isqrt(s.numerator),math.isqrt(s.denominator)
            if x*x==s.numerator and y*y==s.denominator:
                return _power(const(F(x,y)),const(exponent.numerator))
    if exponent is not None:
        if exponent<0: return const(1)/_power(a,const(-exponent))
        if exponent>1:
            n=int(exponent)
            return _power(a,const(n))*_power(a,const(exponent-n))
        return atom("power",a,exponent)
    # General a^b is outside the real-domain proof contract except exp.
    raise ValueError("variable exponent")


def function(name,a):
    s=a.scalar()
    if name=="sqrt": return _power(a,const(F(1,2)))
    if name=="tan": return function("sin",a)/function("cos",a)
    if name=="cot": return function("cos",a)/function("sin",a)
    if name=="sec": return const(1)/function("cos",a)
    if name=="csc": return const(1)/function("sin",a)
    if name in {"sin","cos"}:
        if s==0: return const(0 if name=="sin" else 1)
        # Exact integer/half-integer multiples of pi. No floating
        # approximation is admitted as an identity.
        try:
            r=(a/atom("pi")).scalar()
            if r is not None and (2*r).denominator==1:
                k=int(2*r)%4
                return const((0,1,0,-1)[k] if name=="sin" else (1,0,-1,0)[k])
        except _BAD: pass
    if name=="exp":
        if s==0: return const(1)
        if s==1: return atom("e")
    if name in {"ln","lnabs"}:
        if s is not None:
            if s==0 or (name=="ln" and s<0): raise ValueError("log domain")
            if abs(s)==1: return const(0)
        if a.equal(atom("e")): return const(1)
    if name=="abs":
        if s is not None: return const(abs(s))
        return atom("abs",a)
    if name not in {"sin","cos","exp","ln","lnabs","asin","acos","atan","sinh","cosh"}:
        raise ValueError("function")
    return atom(name,a)


def _d_atom(a,var):
    name=a[0]
    if name=="var": return const(int(a[1]==var))
    if name in {"pi","e"}: return const(0)
    u=a[1];du=derivative(u,var)
    if not du.n: return const(0)
    if name=="power":
        exponent=a[2]
        return const(exponent)*_power(u,const(exponent-1))*du
    if name=="sin": return function("cos",u)*du
    if name=="cos": return -function("sin",u)*du
    if name=="exp": return function("exp",u)*du
    if name in {"ln","lnabs"}: return du/u
    if name=="sinh": return function("cosh",u)*du
    if name=="cosh": return function("sinh",u)*du
    if name=="atan": return du/(const(1)+u*u)
    if name in {"asin","acos"}:
        value=du/function("sqrt",const(1)-u*u)
        return value if name=="asin" else -value
    raise ValueError("non-differentiable atom")


def _d_poly(p,var):
    out=const(0)
    for monomial,c in p.items():
        for a in set(monomial):
            d=_d_atom(a,var)
            if d.n:
                terms=list(monomial);terms.remove(a)
                out=out+const(c*monomial.count(a))*_make({tuple(terms):F(1)},{():F(1)})*d
    return out


def derivative(a,var):
    n=_make(a.n,{():F(1)});d=_make(a.d,{():F(1)})
    return (_d_poly(a.n,var)*d-n*_d_poly(a.d,var))/(d*d)


def _sub_atom(a,var,value):
    if a[0]=="var": return value if a[1]==var else atom(*a)
    if a[0] in {"pi","e"}: return atom(*a)
    u=substitute(a[1],var,value)
    return _power(u,const(a[2])) if a[0]=="power" else function(a[0],u)


def substitute(a,var,value):
    def poly(p):
        result=const(0)
        for m,c in p.items():
            term=const(c)
            for x in m: term=term*_sub_atom(x,var,value)
            result=result+term
        return result
    return poly(a.n)/poly(a.d)


_TOKEN=re.compile(r"\d{1,16}(?:\.\d{1,16})?|\.\d{1,16}|[A-Za-z]+|[-+*/^()]")
_FUNCS={"sqrt","sin","cos","tan","cot","sec","csc","exp","ln","lnabs","asin","acos","atan","sinh","cosh","abs"}
_SUPER=str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻","0123456789-")

def _notation(raw):
    s=raw.strip().replace("−","-").replace("×","*").replace("÷","/").replace("π","pi").replace("√","sqrt")
    s=re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)",lambda m:"^("+m[1].translate(_SUPER)+")",s)
    s=s.replace(r"\(","").replace(r"\)","").replace(r"\[","").replace(r"\]","").replace("$","")
    s=s.replace(r"\left","").replace(r"\right","").replace(r"\,"," ").replace(r"\!","")
    s=re.sub(r"\\(?:cdot|times)\b","*",s)
    s=s.replace(r"\div","/")
    for _ in range(8):
        prior=s
        s=re.sub(r"\\[dt]?frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}",r"((\1)/(\2))",s)
        s=re.sub(r"\\sqrt\s*\{([^{}]+)\}",r"sqrt(\1)",s)
        s=re.sub(r"\^\{([^{}]+)\}",r"^(\1)",s)
        if prior==s: break
    s=re.sub(r"\\(sin|cos|tan|cot|sec|csc|exp|ln|sinh|cosh|pi)\b",r"\1",s)
    s=re.sub(r"\bln\s*\|([^|]+)\|",r"lnabs(\1)",s)
    # Conventional function notation without brackets is accepted only
    # with a single symbol, never a free-form product or scoped exponent.
    s=re.sub(r"\b(sin|cos|tan|cot|sec|csc|exp|ln|sinh|cosh|sqrt)\s+([a-z])\b(?!\s*\^)",r"\1(\2)",s)
    s=s.replace("**","^")
    if re.search(r"[_{}\\|=,\[\]]|\d\s+\d",s): raise ValueError("notation")
    return s


def parse(raw):
    s=_notation(raw)
    tokens=_TOKEN.findall(s)
    if "".join(tokens)!=re.sub(r"\s+","",s) or not 1<=len(tokens)<=120:
        raise ValueError("expression")
    # Adjacent independent single-letter symbols are standard multiplication,
    # but unknown identifiers and free prose are not expressions.
    pos=0
    def expr(minimum=0):
        nonlocal pos
        t=tokens[pos];pos+=1
        if t=="(":
            a=expr()
            if tokens[pos]!=")": raise ValueError("parenthesis")
            pos+=1
        elif t in {"+","-"}:
            a=expr(3)
            if t=="-": a=-a
        elif t in _FUNCS:
            if tokens[pos]!="(": raise ValueError("function argument")
            pos+=1
            a=expr()
            if tokens[pos]!=")": raise ValueError("function parenthesis")
            pos+=1
            a=function(t,a)
        elif t=="pi": a=atom("pi")
        elif t=="e": a=atom("e")
        elif re.fullmatch(r"[a-zA-Z]",t): a=variable(t)
        elif re.fullmatch(r"[0-9.]+",t): a=const(F(t))
        else: raise ValueError("unknown token")
        while pos<len(tokens) and tokens[pos]!=")":
            t=tokens[pos]
            implicit=t=="(" or t in _FUNCS or t=="pi" or bool(re.fullmatch(r"[A-Za-z]",t))
            op="*" if implicit else t
            prec={"+":1,"-":1,"*":2,"/":2,"^":4}.get(op)
            if prec is None: raise ValueError("operator")
            if prec<minimum:break
            # Do not guess the grouping of 1/2x.
            if implicit and pos>=2 and tokens[pos-2]=="/": raise ValueError("ambiguous product")
            pos+=not implicit
            b=expr(prec+(op!="^"))
            a={"+":lambda:a+b,"-":lambda:a-b,"*":lambda:a*b,
               "/":lambda:a/b,"^":lambda:_power(a,b)}[op]()
        return a
    result=expr()
    if pos!=len(tokens): raise ValueError("trailing tokens")
    return result


def _choice(raw,integral=False):
    s=raw.strip().strip("$")
    s=re.sub(r"^(?:[A-Z][.)]\s+|(?:dy/dx|f'\([a-z]\))\s*=\s*)","",s)
    if integral:
        s=re.sub(r"\s*[+-]\s*(?:C|constant)\s*$","",s,flags=re.I)
    return parse(s)


def _primitive(a,var):
    """Generate exact primitives of term sums over an independent variable."""
    if _constant(a.d) is None:
        # Logarithmic derivative. No general partial-fraction assumptions.
        den=_make(a.d,{():F(1)})
        num=_make(a.n,{():F(1)})
        dp=derivative(den,var)
        if dp.n:
            k=(num/dp).scalar()
            if k is not None: return const(k)*function("lnabs",den)
        raise ValueError("rational integral")
    out=const(0)
    for m,c in a.n.items():
        v=("var",var)
        if all(x==v for x in m):
            n=len(m)+1
            out=out+const(c/F(n))*_power(variable(var),const(n))
            continue
        # One elementary function of an affine argument; exact constant
        # derivative is independently checked.
        if len(m)!=1 or m[0][0] not in {"sin","cos","exp","power","sinh","cosh"}:
            raise ValueError("primitive")
        x=m[0];u=x[1];slope=derivative(u,var).scalar()
        if slope is None or slope==0: raise ValueError("non-affine")
        name=x[0]
        if name=="sin": f=-function("cos",u)
        elif name=="cos": f=function("sin",u)
        elif name=="sinh": f=function("cosh",u)
        elif name=="cosh": f=function("sinh",u)
        elif name=="exp": f=function("exp",u)
        elif x[2]==-1: f=function("lnabs",u)
        else: f=_power(u,const(x[2]+1))/const(x[2]+1)
        out=out+const(c/slope)*f
    return out


def _request(question):
    q=question.strip().rstrip("?.").strip()
    if not 1<=len(q)<=1300 or re.search(r"\b(?:not|except|incorrect|false|unless|approximate|round|domain|graph|most|least)\b",q,re.I):
        return None
    # A whole conventional mathematical request is required. No arbitrary
    # subexpression is isolated from a larger problem.
    q=re.sub(r"^(?:please\s+|(?:using|by) (?:the )?(?:chain rule|product rule|quotient rule|differentiation),?\s+)","",q,flags=re.I)
    var=None
    if m:=re.search(r"\s+with respect to\s+\$?([a-z])\$?\s*$",q,re.I):
        var=m[1];q=q[:m.start()]
    deriv=r"(?:differentiate|(?:find|compute|calculate|determine|what is)\s+(?:the\s+)?(?:first\s+)?derivative of)"
    if m:=re.fullmatch(deriv+r"\s*[: ]+(.+)",q,re.I):
        body=m[1]
        if p:=re.fullmatch(r"(?:[a-z]\(([a-z])\)|y)\s*=\s*(.+)",body):
            if var and p[1] and var!=p[1]: return None
            var=var or p[1];body=p[2]
        return ("derivative",body,var,None)
    if m:=re.fullmatch(r"(?:given|if|let)\s+([a-z])\(([a-z])\)\s*=\s*(.+?)[,.;]\s*(?:then\s+)?(?:find|compute|calculate|determine|what is)\s+\1['′]\(\2\)",q,re.I):
        return ("derivative",m[3],m[2],None)
    if m:=re.fullmatch(r"(?:find|compute|calculate|evaluate|determine|what is)\s+(?:the\s+)?(?:value of\s+)?(?:d\s*/\s*d([a-z])|\\frac\{d\}\{d([a-z])\})\s*(.+)",q,re.I):
        return ("derivative",m[3],m[1] or m[2],None)
    if m:=re.fullmatch(r"(?:integrate|(?:find|compute|calculate|determine|what is)\s+(?:the\s+)?(?:indefinite\s+)?(?:integral|antiderivative) of)\s*[: ]+(.+)",q,re.I):
        body=m[1]
        if p:=re.fullmatch(r"(.+?)\s*(?:\\,)?d([a-z])",body):
            var=var or p[2];body=p[1]
        return ("integral",body,var,None)
    # Formula-delimited integral with explicit differential and optional
    # finite numeric bounds. Bound expressions are parsed independently.
    if m:=re.fullmatch(r"(?:(?:find|compute|calculate|evaluate|determine|what is)\s+(?:the\s+)?(?:value of\s+)?)?\s*\$?(?:\\int|∫)\s*(?:_\{([^{}]+)\}\s*\^\{([^{}]+)\}\s*)?(.+?)\s*(?:\\,)?d([a-z])\s*\$?",q,re.I):
        return ("definite" if m[1] else "integral",m[3],m[4],(m[1],m[2]) if m[1] else None)
    if m:=re.fullmatch(r"(?:find|compute|calculate|evaluate|determine|what is)\s+(?:the\s+)?limit of\s+(.+?)\s+as\s+\$?([a-z])\s+(?:approaches|tends to)\s+(.+)",q,re.I):
        return ("limit",m[1],m[2],m[3])
    if m:=re.fullmatch(r"(?:(?:find|compute|calculate|evaluate|determine|what is)\s+(?:the\s+)?(?:limit\s+)?(?:of\s+)?)?\s*\$?\\lim_\{\s*([a-z])\s*\\to\s*([^{}]+)\}\s*(.+?)\$?",q,re.I):
        return ("limit",m[3],m[1],m[2])
    if m:=re.fullmatch(r"(?:simplify|(?:which\s+expression\s+is\s+equivalent to))\s*[: ]+(.+)",q,re.I):
        return ("identity",m[1],None,None)
    if m:=re.fullmatch(r"(?:evaluate|compute|calculate|find the value of|what is the value of)\s*[: ]+(.+?)\s+(?:at|when|for)\s+\$?([a-z])\s*=\s*(.+)",q,re.I):
        return ("evaluate",m[1],m[2],m[3])
    return None


def _variables(x):
    out=set()
    for m in (*x.n,*x.d):
        for a in m:
            if a[0]=="var": out.add(a[1])
            elif a[0] not in {"e","pi"}:out.update(_variables(a[1]))
    return out


def _entire(a,var):
    # Sufficient real-domain certificate for a finite definite integral:
    # only polynomials and entire sin/cos/sinh/cosh/exp atoms. No discarded
    # denominator/power singularities are licensed by simplification.
    if _constant(a.d) is None: return False
    for m in a.n:
        for x in m:
            if x[0] in {"var","e","pi"}: continue
            if x[0] not in {"sin","cos","sinh","cosh","exp"} or not _entire(x[1],var):
                return False
    return True


def _rational_limit(a,var,point):
    # Finite rational-function limits only; repeated polynomial derivative
    # removes a finite-order zero without relying on samples or infinity.
    if any(x[0]!="var" or x[1]!=var for p in (a.n,a.d) for m in p for x in m):
        raise ValueError("non-polynomial limit")
    if point.scalar() is None: raise ValueError("nonnumeric limit")
    n=_make(a.n,{():F(1)});d=_make(a.d,{():F(1)})
    for _ in range(_MAX_FACTOR+1):
        u,v=substitute(n,var,point),substitute(d,var,point)
        if v.n: return u/v
        if u.n or not d.n: raise ValueError("nonfinite limit")
        n,d=derivative(n,var),derivative(d,var)
    raise ValueError("limit budget")


def _domain_safe(body,x,var):
    # In point evaluation or finite integration, refusing a canceled
    # denominator is necessary: common-domain identities are insufficient.
    return (_entire(x,var) and not re.search(r"/|÷|\\(?:[dt]?frac|div)|\^\s*[\({]?\s*-|⁻|\b(?:ln|lnabs|sqrt|tan|sec|cot|csc)\b",body))
 

def infer(question,choices):
    """Return exactly one mathematically verified result or unknown."""
    try:
        req=_request(question)
        if req is None:return None
        op,body,var,extra=req
        x=parse(body)
        vs=_variables(x)
        if op in {"derivative","integral","definite"}:
            if var is None:
                if len(vs)!=1:return None
                var=next(iter(vs))
        if var=="e": return None
        if op=="derivative": expected=derivative(x,var)
        elif op=="limit":
            expected=_rational_limit(x,var,parse(extra))
        elif op=="evaluate":
            if not _domain_safe(body,x,var):return None
            at=parse(extra)
            if _variables(at):return None
            expected=substitute(x,var,at)
        elif op=="definite":
            # Lexical division and negative powers could cancel while still
            # leaving a hole in the original interval. Do not ignore them.
            if not _domain_safe(body,x,var):return None
            low,high=map(parse,extra)
            if _variables(low)|_variables(high):return None
            primitive=_primitive(x,var)
            if not derivative(primitive,var).equal(x):return None
            expected=substitute(primitive,var,high)-substitute(primitive,var,low)
        else:
            expected=x
        parsed=tuple(None if re.fullmatch(r"none of (?:the above|these)",c.strip(),re.I) else _choice(c,op=="integral") for c in choices)
        if op=="integral":
            # A verified antiderivative is a computational proof, not a
            # guess from the expected answer. Duplicate equivalent options
            # (including different constants) force abstention.
            hits=[i for i,c in enumerate(parsed) if c is not None and derivative(c,var).equal(x)]
        else:
            hits=[i for i,c in enumerate(parsed) if c is not None and c.equal(expected)]
        if len(hits)!=1:return None
        target=parsed[hits[0]]
        if len(repr(target))>8192: return None
        return hits[0],"symbolic_general_"+op,repr(req),repr(target)
    except _BAD:
        return None
