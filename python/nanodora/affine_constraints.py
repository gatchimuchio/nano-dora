# SPDX-License-Identifier: Apache-2.0
"""Exact finite affine relation solving, independent of answer alternatives.

Parse only explicit equations or complete, directed verbal relationships.
Every premise is consumed or the request is unsupported. Solve a target
linear functional by rational elimination and independently verify its
certificate against the original equations. No external facts, guessed
values, candidate labels, or evaluation-specific inputs are used.
"""
from dataclasses import dataclass
from fractions import Fraction
import ast
import re
import unicodedata

_MAX_BITS=768
_MAX_VARIABLES=16
_MAX_EQUATIONS=24


class _Unsupported(ValueError):
    pass


def _bound(value):
    v=Fraction(value)
    if max(v.numerator.bit_length(),v.denominator.bit_length())>_MAX_BITS:
        raise _Unsupported("coefficient bound")
    return v


@dataclass(frozen=True)
class Affine:
    terms: tuple[tuple[str,Fraction],...]
    constant: Fraction=Fraction(0)

    @staticmethod
    def make(terms=(),constant=0):
        combined={}
        for key,v in terms:
            combined[key]=_bound(combined.get(key,0)+v)
        combined={k:v for k,v in combined.items() if v}
        if len(combined)>_MAX_VARIABLES:
            raise _Unsupported("variable bound")
        return Affine(tuple(sorted(combined.items())),_bound(constant))

    def add(self,other):
        return Affine.make((*self.terms,*other.terms),self.constant+other.constant)

    def scale(self,value):
        v=_bound(value)
        return Affine.make(((k,x*v) for k,x in self.terms),self.constant*v)


def _constant(value):
    return Affine.make(constant=value)


def _variable(name):
    return Affine.make(((name,Fraction(1)),))


_TOKEN=re.compile(r"\s*(?:(?P<number>(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,3})?)|"
                  r"(?P<name>[A-Za-z][A-Za-z0-9_]{0,24})|(?P<operator>\*\*|[+\-*/^()]))")


def _math_text(text):
    supers=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
    text=re.sub(r"[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+",lambda m:"^"+m[0].translate(supers),text)
    raw=unicodedata.normalize("NFKC",text).strip().replace("−","-").replace("×","*").replace("÷","/")
    for l,r in (("$","$"),("\\(","\\)")):
        if raw.startswith(l) and raw.endswith(r):
            raw=raw[len(l):-len(r)].strip()
            break
    # Only a literal bounded TeX fraction, not arbitrary macro expansion.
    for _ in range(4):
        updated=re.sub(r"\\frac\{([^{}]{1,100})\}\{([^{}]{1,100})\}",r"((\1)/(\2))",raw)
        if updated==raw:
            break
        raw=updated
    if not 1<=len(raw)<=512:
        raise _Unsupported("expression length")
    tokens=[]
    pos=0
    while pos<len(raw):
        m=_TOKEN.match(raw,pos)
        if not m:
            raise _Unsupported("unconsumed expression")
        kind=m.lastgroup
        token=m[kind]
        if kind=="number":
            if len(token)>64 or re.search(r"[eE][+-]?\d{3}$",token):
                raise _Unsupported("numeric bound")
        elif kind=="name":
            # A multi-letter sequence is not silently split into a product.
            # Explicit variables are single letters or an indexed identifier.
            if not re.fullmatch(r"[A-Za-z](?:[0-9]+|_[A-Za-z0-9_]+)?",token):
                raise _Unsupported("ambiguous symbolic identifier")
        prev_kind,prev=tokens[-1] if tokens else (None,None)
        if (prev_kind=="number" and (kind=="name" or token=="(")
                or prev==")" and (kind in {"number","name"} or token=="(")):
            tokens.append(("operator","*"))
        elif prev_kind=="name" and token=="(":
            raise _Unsupported("unknown function or implicit product")
        elif prev_kind in {"number","name"} and kind in {"number","name"}:
            raise _Unsupported("adjacent unbound tokens")
        tokens.append((kind,"**" if token=="^" else token))
        if len(tokens)>128:
            raise _Unsupported("token bound")
        pos=m.end()
    return "".join(token for _,token in tokens)


def parse_affine(expression):
    """Parse an affine expression; nonlinear products are not approximated."""
    raw=_math_text(expression)
    tree=ast.parse(raw,mode="eval")
    if sum(1 for _ in ast.walk(tree))>128:
        raise _Unsupported("expression tree bound")
    def visit(node,depth=0):
        if depth>24:
            raise _Unsupported("expression depth")
        if isinstance(node,ast.Name):
            if not re.fullmatch(r"[A-Za-z](?:[0-9]+|_[A-Za-z0-9_]+)?",node.id):
                raise _Unsupported("invalid symbol")
            return _variable("symbol:"+node.id)
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            # Use the literal spelling, not the interpreter float.
            return _constant(Fraction(ast.get_source_segment(raw,node)))
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            return visit(node.operand,depth+1).scale(-1 if isinstance(node.op,ast.USub) else 1)
        if isinstance(node,ast.BinOp):
            a,b=visit(node.left,depth+1),visit(node.right,depth+1)
            if isinstance(node.op,ast.Add):
                return a.add(b)
            if isinstance(node.op,ast.Sub):
                return a.add(b.scale(-1))
            if isinstance(node.op,ast.Mult):
                if a.terms and b.terms:
                    raise _Unsupported("nonlinear product")
                return a.scale(b.constant) if not b.terms else b.scale(a.constant)
            if isinstance(node.op,ast.Div):
                if b.terms or not b.constant:
                    raise _Unsupported("variable or zero denominator")
                return a.scale(1/b.constant)
            if isinstance(node.op,ast.Pow):
                if b.terms or b.constant.denominator!=1 or abs(b.constant)>8:
                    raise _Unsupported("power outside affine domain")
                power=int(b.constant)
                if a.terms and power not in (0,1):
                    raise _Unsupported("nonlinear power")
                if power==0:
                    # 0^0 has no specified convention in this grammar.
                    if a.terms or not a.constant:
                        raise _Unsupported("unresolved zero power")
                    return _constant(1)
                if power==1:
                    return a
                return _constant(a.constant**power)
        raise _Unsupported("unsupported expression")
    return visit(tree.body)


_ASK=re.compile(r"\b(?:what is(?: the value of)?|find|determine|calculate|compute|solve for)\s+",re.I)
_INTRO=re.compile(r"^(?:(?:given|assuming|suppose|if|let)(?:\s+that)?\s+|"
                  r"(?:solve|consider|given)\s+(?:the\s+)?(?:following\s+)?(?:system of equations|equations|system)\s*[:;]?\s*|"
                  r"(?:the\s+)?(?:following\s+)?(?:system of equations|equations|system)\s*(?:are|is)?\s*:\s*)",re.I)
_TARGET_FIRST=re.compile(r"^\s*(?:find|determine|calculate|compute|solve for|what is(?: the value of)?)\s+(.+?)\s+(?:given(?: that)?|if|subject to|satisfying)\s+(.+)$",re.I)
_TARGET_COLON=re.compile(r"^\s*(?:find|determine|calculate|compute|solve for)\s+([^:;?]{1,160})\s*:\s*(.+)$",re.I)
_SENTENCE=re.compile(r"\s*(?:;|,|\n+|\.(?=\s|$))\s*")
_SYMBOLIC_SEPARATOR=re.compile(r"\s*(?:;|,|\n+|\.(?=\s|$)|\band\b)\s*",re.I)


def _request(question):
    q=question.strip()
    if not 1<=len(q)<=4096 or '"' in q or "“" in q or "”" in q:
        raise _Unsupported("request boundary")
    if m:=_TARGET_FIRST.fullmatch(q):
        target,premises=m[1].strip(),m[2].strip()
    elif m:=_TARGET_COLON.fullmatch(q):
        target,premises=m[1].strip(),m[2].strip()
    else:
        asks=list(_ASK.finditer(q))
        if len(asks)!=1:
            raise _Unsupported("one target required")
        ask=asks[0]
        premises=q[:ask.start()].strip().rstrip(".,;:")
        target=q[ask.end():].strip()
    target=target.strip().rstrip(".?!")
    premises=premises.strip().rstrip(".?!,;")
    previous=None
    for _ in range(3):
        if previous==premises:
            break
        previous=premises
        premises=_INTRO.sub("",premises,count=1).strip()
    if not premises or not target or re.search(r"[?!]",premises+target):
        raise _Unsupported("incomplete relation request")
    return premises,target


def _symbolic(premises,target):
    equations=[]
    texts=[]
    for clause in _SYMBOLIC_SEPARATOR.split(premises):
        clause=clause.strip()
        if not clause or clause.count("=")!=1:
            raise _Unsupported("expected full equation")
        a,b=clause.split("=")
        equations.append(parse_affine(a).add(parse_affine(b).scale(-1)))
        texts.append(clause)
    return tuple(equations),parse_affine(target),tuple(texts),(),None


# Named verbal quantities retain their dimension family and exact entity.
# Only explicit arithmetic relationships are recognized; no domain equation
# or unmentioned initial condition is assumed.
_HEADS={
    "count":"count","number":"count","value":"scalar","quantity":"scalar",
    "amount":"scalar","price":"money","cost":"money","revenue":"money",
    "balance":"money","salary":"money","length":"length","width":"length",
    "height":"length","distance":"length","duration":"time","age":"time",
    "mass":"mass","weight":"force","speed":"speed","volume":"volume",
}
_HEAD="|".join(sorted(_HEADS,key=len,reverse=True))
_ENTITY=re.compile(r"[\w][\w'’-]*(?: [\w'’-]+){0,6}",re.UNICODE)
_BLOCK_LABEL=re.compile(r"\b(?:and|or|not|if|unless|which|that|who|from|to|by|for|"
                        r"this|these|those|their|its|it|he|she|they|some|approximately)\b",re.I)
_DECIMAL=r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d{1,2}|\s*/\s*\d+)?"
_SMALL={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,
        "seven":7,"eight":8,"nine":9,"ten":10,"half":Fraction(1,2),
        "twice":2,"thrice":3}
_NUM=rf"(?:{_DECIMAL}|{'|'.join(_SMALL)})"


def _label(raw,types):
    name=" ".join(unicodedata.normalize("NFKC",raw).strip().split())
    name=re.sub(r"^(?:the|a|an)\s+","",name,flags=re.I)
    if re.fullmatch(r"[A-Za-z](?:[0-9]+|_[A-Za-z0-9_]+)?",name):
        key="symbol:"+name
        types[key]="symbol"
        return _variable(key)
    name=name.casefold()
    if m:=re.fullmatch(rf"({_HEAD}) of (.+)",name):
        head,entity=m[1],m[2]
    elif m:=re.fullmatch(rf"(.+?) ({_HEAD})",name):
        entity,head=m[1],m[2]
    elif m:=re.fullmatch(rf"({_HEAD}) ([A-Za-z0-9_-]+)",name):
        head,entity=m[1],m[2]
        # "number X" is a labeled mathematical value, not a count of X.
        if head=="number":
            head="value"
    else:
        raise _Unsupported("unbound named quantity")
    if not _ENTITY.fullmatch(entity) or _BLOCK_LABEL.search(entity):
        raise _Unsupported("ambiguous quantity entity")
    kind=_HEADS[head]
    # Width, length, and height of the same object are not interchangeable.
    # Normalize count/number only when they describe a count of an entity.
    role="count" if kind=="count" else head
    key=f"{role}:{entity}"
    types[key]=kind
    return _variable(key)


def _number(raw):
    value=raw.strip().casefold()
    if value in _SMALL:
        return Fraction(_SMALL[value])
    if len(value)>64 or not re.fullmatch(_DECIMAL,value):
        raise _Unsupported("numeric premise")
    return _bound(Fraction(value.replace(" ","")))


def _verbal(premises,target):
    types={}
    equations=[]
    texts=[]
    nonzero=[]
    def label(raw):
        return _label(raw,types)
    def add(a,b,span):
        equations.append(a.add(b.scale(-1)))
        texts.append(span)
    for part in _SENTENCE.split(premises):
        clause=part.strip()
        if not clause:
            raise _Unsupported("empty verbal clause")
        if m:=re.fullmatch(rf"(?:the\s+)?(?:sum|total) of (.+?) and (.+?) (?:is|equals) ({_NUM})",clause,re.I):
            add(label(m[1]).add(label(m[2])),_constant(_number(m[3])),clause)
        elif m:=re.fullmatch(rf"(.+?) (plus|minus) (.+?) (?:is|equals) ({_NUM})",clause,re.I):
            add(label(m[1]).add(label(m[3]).scale(1 if m[2].casefold()=="plus" else -1)),_constant(_number(m[4])),clause)
        elif m:=re.fullmatch(rf"(.+?) is ({_NUM})\s*(?:%|percent) (more|less) than (.+)",clause,re.I):
            amount=_number(m[2])
            if amount<0:
                raise _Unsupported("negative comparative magnitude")
            factor=1+amount/100*(1 if m[3].casefold()=="more" else -1)
            add(label(m[1]),label(m[4]).scale(factor),clause)
        elif m:=re.fullmatch(rf"(.+?) is ({_NUM})\s*(?:%|percent) of (.+)",clause,re.I):
            add(label(m[1]),label(m[3]).scale(_number(m[2])/100),clause)
        elif m:=re.fullmatch(rf"(.+?) is ({_NUM}) (more|less) than (.+)",clause,re.I):
            amount=_number(m[2])
            if amount<0:
                raise _Unsupported("negative comparative magnitude")
            add(label(m[1]),label(m[4]).add(_constant(amount*(1 if m[3].casefold()=="more" else -1))),clause)
        elif m:=re.fullmatch(rf"(.+?) exceeds (.+?) by ({_NUM})",clause,re.I):
            amount=_number(m[3])
            if amount<=0:
                raise _Unsupported("nonpositive excess")
            add(label(m[1]),label(m[2]).add(_constant(amount)),clause)
        elif m:=re.fullmatch(rf"(.+?) is ({_NUM}) times (.+)",clause,re.I):
            add(label(m[1]),label(m[3]).scale(_number(m[2])),clause)
        elif m:=re.fullmatch(r"(.+?) is (twice|thrice|half of|half) (.+)",clause,re.I):
            add(label(m[1]),label(m[3]).scale(_number(m[2].casefold().removesuffix(" of"))),clause)
        elif m:=re.fullmatch(rf"(?:the\s+)?ratio of (.+?) to (.+?) (?:is|equals) ({_NUM})\s*:\s*({_NUM})",clause,re.I):
            a,b=label(m[1]),label(m[2])
            p,q=_number(m[3]),_number(m[4])
            if p<=0 or q<=0:
                raise _Unsupported("invalid ratio")
            add(a.scale(q),b.scale(p),clause)
            nonzero.append(b)
        elif m:=re.fullmatch(rf"(.+?) (?:is|equals|is equal to|=) ({_NUM})",clause,re.I):
            add(label(m[1]),_constant(_number(m[2])),clause)
        elif m:=re.fullmatch(r"(.+?) (?:equals|is equal to|=) (.+)",clause,re.I):
            add(label(m[1]),label(m[2]),clause)
        else:
            raise _Unsupported("unconsumed verbal premise")
    if m:=re.fullmatch(r"(?:the\s+)?(?:sum|total) of (.+?) and (.+)",target,re.I):
        desired=label(m[1]).add(label(m[2]))
    elif m:=re.fullmatch(r"(.+?) (plus|minus) (.+)",target,re.I):
        desired=label(m[1]).add(label(m[3]).scale(1 if m[2].casefold()=="plus" else -1))
    else:
        desired=label(target)
    if len(set(types.values()))!=1:
        raise _Unsupported("mixed or unbound dimensions")
    return tuple(equations),desired,tuple(texts),tuple(nonzero),types


@dataclass(frozen=True)
class AffineProof:
    value: Fraction
    trace: tuple[str,...]


def _closure(equations,desired):
    n=len(equations)
    names=tuple(sorted({k for e in (*equations,desired) for k,_ in e.terms}))
    if not 1<=n<=_MAX_EQUATIONS or not 1<=len(names)<=_MAX_VARIABLES or not desired.terms:
        raise _Unsupported("empty or excessive system")
    original=[]
    for e in equations:
        terms=dict(e.terms)
        original.append([terms.get(k,Fraction(0)) for k in names]+[-e.constant])
    rows=[r.copy() for r in original]
    weights=[[Fraction(i==j) for j in range(n)] for i in range(n)]
    pivots=[]
    rank=0
    def scale(row,value):
        return [_bound(v*value) for v in row]
    def eliminate(row,other,coefficient):
        return [_bound(a-coefficient*b) for a,b in zip(row,other)]
    for col in range(len(names)):
        found=next((i for i in range(rank,n) if rows[i][col]),None)
        if found is None:
            continue
        rows[rank],rows[found]=rows[found],rows[rank]
        weights[rank],weights[found]=weights[found],weights[rank]
        inv=1/rows[rank][col]
        rows[rank],weights[rank]=scale(rows[rank],inv),scale(weights[rank],inv)
        for i in range(n):
            if i!=rank and rows[i][col]:
                coeff=rows[i][col]
                rows[i]=eliminate(rows[i],rows[rank],coeff)
                weights[i]=eliminate(weights[i],weights[rank],coeff)
        pivots.append(col)
        rank+=1
        if rank==n:
            break
    if any(not any(r[:-1]) and r[-1] for r in rows):
        raise _Unsupported("inconsistent premises")

    def target(expr):
        coefs=dict(expr.terms)
        if not set(coefs)<=set(names):
            raise _Unsupported("unobserved target")
        wanted=[coefs.get(k,Fraction(0)) for k in names]
        rem=wanted.copy()
        cert=[Fraction(0)]*n
        answer=expr.constant
        for i,col in enumerate(pivots):
            c=rem[col]
            if c:
                answer=_bound(answer+c*rows[i][-1])
                rem=eliminate(rem,rows[i][:-1],c)
                cert=[_bound(a+c*b) for a,b in zip(cert,weights[i])]
        if any(rem):
            return None
        # Reconstruct the requested linear functional directly from original
        # premises, independently of the eliminated rows.
        checked=[_bound(sum((cert[i]*original[i][j] for i in range(n)),Fraction(0))) for j in range(len(names))]
        verified=_bound(expr.constant+sum((cert[i]*original[i][-1] for i in range(n)),Fraction(0)))
        if checked!=wanted or verified!=answer:
            raise _Unsupported("certificate failure")
        return answer,tuple(cert)

    return target,names,rank


def solve_affine(question):
    """Return a source-span and exact rational certificate, or no proof."""
    try:
        premises,request=_request(question)
        try:
            equations,desired,texts,nonzero,types=_symbolic(premises,request)
        except (_Unsupported,ValueError,SyntaxError,ArithmeticError):
            equations,desired,texts,nonzero,types=_verbal(premises,request)
        solve,names,rank=_closure(equations,desired)
        for expression in nonzero:
            checked=solve(expression)
            if checked is None or not checked[0]:
                return None
        if types is not None and set(types.values())=={"count"}:
            # An integer count must be established for every count variable,
            # not merely a real-valued projection of an impossible system.
            for name in names:
                item=solve(_variable(name))
                if item is None or item[0]<0 or item[0].denominator!=1:
                    return None
        answer=solve(desired)
        if answer is None:
            return None
        value,coeffs=answer
        trace=tuple(f"premise[{i}]={s}" for i,s in enumerate(texts))+(
            f"requested={request}",f"rank={rank}/{len(names)}",
            "certificate="+",".join(f"{i}:{v}" for i,v in enumerate(coeffs) if v),
            f"exact={value}","verified=original-equation-linear-combination",
        )
        return AffineProof(value,trace)
    except (_Unsupported,ValueError,SyntaxError,ArithmeticError,RecursionError,TypeError):
        return None
