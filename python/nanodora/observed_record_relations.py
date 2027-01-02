# SPDX-License-Identifier: Apache-2.0
"""明示された記録の属性・比較・数量関係を導出する。
Only exact source subjects and complete typed observations; no fuzzy label
similarity, guessed context, negative inference from silence or external actions.
"""
from datetime import date
from fractions import Fraction
import json
import re

_NUM=r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d{1,15})(?:\.\d{1,12})?"
_FIELD=r"[A-Za-z][A-Za-z0-9 _/()'-]{0,95}"
_UNKNOWN={"","unknown","not known","n/a","na","none","null","missing","not specified","pending","tbd","-","?"}
_UNITS={}
for dim, pairs in (
    ("length", (("m",1),("meter",1),("metre",1),("km",1000),("kilometer",1000),("cm",Fraction(1,100)),("mm",Fraction(1,1000)))),
    ("time", (("s",1),("second",1),("sec",1),("minute",60),("min",60),("hour",3600),("hr",3600),("h",3600),("day",86400))),
    ("mass", (("kg",1000),("kilogram",1000),("g",1),("gram",1),("mg",Fraction(1,1000)))),
    ("volume", (("l",1),("liter",1),("litre",1),("ml",Fraction(1,1000)))),
    ("usd", (("$",1),("usd",1),("dollar",1))),
    ("percent", (("%",1),("percent",1),("percentage point",1))),
):
    for word,scale in pairs:
        _UNITS[word]=(dim,Fraction(scale))
        if len(word)>2 and word.isalpha():
            _UNITS[word+"s"]=(dim,Fraction(scale))
_UNITS[""]=("scalar",Fraction(1))
_UNITS["percentage points"]=("percentage-point",Fraction(1))
_UNITS["percentage point"]=("percentage-point",Fraction(1))
_BLOCK=re.compile(r"\b(?:hypothetical|sample data|example data|illustrative|proposed|estimated|forecast|draft|assume|assuming|unless|possibly|approximately|about|roughly|either|or)\b",re.I)
_QUESTION_BLOCK=re.compile(r"\b(?:hypothetically|assuming|suppose|unless|if|approximately|about|roughly|might|could|should|recommend|prefer)\b",re.I)

def norm(text):
    return " ".join(text.casefold().strip().split())

def key(text):
    return norm(text).removeprefix("the ")

def _value(raw):
    raw=raw.strip()
    k=norm(raw)
    if k in _UNKNOWN or len(raw)>256 or _BLOCK.search(raw):
        raise ValueError("missing or non-actual observation")
    if k in ("true","false","yes","no"):
        return ("bool","",k in ("true","yes"))
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}",raw):
        return ("date","",date.fromisoformat(raw))
    m=re.fullmatch(r"(\$)?\s*("+_NUM+r")\s*([A-Za-z%][A-Za-z% /-]{0,30})?",raw)
    if m:
        unit=norm(m[3] or "")
        if m[1]:
            if unit not in ("","usd","dollar","dollars"):
                raise ValueError("conflicting currency")
            unit="$"
        dim,scale=_UNITS.get(unit,("unit:"+unit,Fraction(1)))
        return ("num",dim,Fraction(m[2].replace(",",""))*scale)
    if raw.startswith("["):
        a=json.loads(raw)
        if type(a) is not list or not 1<=len(a)<=64 or not all(type(x) is str and 0<len(x)<=120 for x in a):
            raise ValueError("not a closed text list")
        members=tuple(norm(x) for x in a)
        if len(set(members))!=len(members) or any(x in _UNKNOWN for x in members):
            raise ValueError("ambiguous list")
        return ("list","",members)
    # No scalar identity from a clause, conditional, qualification or list.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _/()'&-]{0,119}",raw):
        raise ValueError("untyped text")
    if re.search(r"\b(?:and|not|but|except|will|may|can|must|if|was|were|is|are)\b",raw,re.I):
        raise ValueError("not a scalar")
    return ("text","",k)

def _strip(line):
    line=re.sub(r"^\s*(?:[-*•]\s+|\d+\.\s+)?","",line).strip()
    return line.replace("**","").strip()

def observations(body):
    """Each attribute keeps every explicit value and its source line.
    Repeated/conflicting or unavailable observations cannot be silently replaced.
    """
    if not isinstance(body,str) or not 1<=len(body)<=150000:
        return {}
    lines=body.splitlines()
    if len(lines)>2500:
        return {}
    result={}
    for no,line in enumerate(lines,1):
        line=_strip(line)
        if not line or len(line)>800:
            continue
        # Accept explicit field assignments and complete declarative clauses.
        m=re.fullmatch(r"("+_FIELD+r")\s*[:=]\s*(.+)",line)
        if m is None:
            m=re.fullmatch(r"("+_FIELD+r"?)\s+(?:is|was|equals)\s+(.+?)[.]?",line,re.I)
        if m is None:
            continue
        name=key(m[1])
        if _BLOCK.search(name):
            continue
        try:
            v=_value(m[2].strip())
        except (ValueError,TypeError,ArithmeticError):
            v=None
        result.setdefault(name,[]).append((no,v))
    return result

class Ledger:
    def __init__(self,body):
        self.data=observations(body)
        self.trace=[]
    def get(self,name):
        n=key(name)
        rows=self.data.get(n,())
        if not rows or any(v is None for _,v in rows) or len({v for _,v in rows})!=1:
            raise ValueError("unresolved field "+n)
        v=rows[0][1]
        self.trace.append((n,tuple(i for i,_ in rows),v))
        return v
    def rhs(self,raw):
        if key(raw) in self.data:
            return self.get(raw)
        return _value(raw)

def _same(a,b,types):
    if a[:2]!=b[:2] or a[0] not in types:
        raise ValueError("incompatible observed types")

def _compare(a,b,op):
    if op in ("before","after","on or before","on or after"):
        _same(a,b,{"date"})
    elif op in ("exactly","equals","equal to","not equal to"):
        _same(a,b,{"num","date","text","bool"})
    else:
        _same(a,b,{"num","date"})
    x,y=a[2],b[2]
    if op in ("greater than","more than","above","higher than","after"):
        return x>y
    if op in ("less than","below","lower than","before","fewer than"):
        return x<y
    if op in ("at least","no less than","on or after"):
        return x>=y
    if op in ("at most","no more than","on or before"):
        return x<=y
    if op=="not equal to":
        return x!=y
    return x==y

_OPS=r"greater than|more than|above|higher than|less than|below|lower than|fewer than|at least|at most|no less than|no more than|on or before|on or after|before|after|not equal to|equal to|exactly|equals"

def _quantity(op,a,b):
    if op in ("elapsed days","days between"):
        _same(a,b,{"date"})
        return ("num","time",Fraction(abs((a[2]-b[2]).days)*86400))
    _same(a,b,{"num"})
    x,y=a[2],b[2]
    if op in ("sum","total","combined total"):
        return ("num",a[1],x+y)
    if op in ("average","mean"):
        return ("num",a[1],(x+y)/2)
    if op in ("difference","absolute difference"):
        return ("num",a[1],abs(x-y))
    if op=="signed difference":
        return ("num",a[1],x-y)
    if op=="ratio":
        return ("num","scalar",x/y)
    if op in ("minimum","lower value"):
        return ("num",a[1],min(x,y))
    if op in ("maximum","higher value"):
        return ("num",a[1],max(x,y))
    if op=="percentage change":
        if x<=0:
            raise ValueError("undefined reference percentage")
        return ("num","percent",100*(y-x)/x)
    raise ValueError("unknown quantity relation")

def derive(question,ledger,kind):
    if not isinstance(question,str) or not 2<=len(question)<=800 or _QUESTION_BLOCK.search(question):
        return None
    q=question.strip().rstrip("?.").strip()
    q=re.sub(r"^(?:according to (?:the )?(?:document|record|information|report|provided data),?\s+)","",q,flags=re.I)
    q=re.sub(r"\s+(?:according to (?:the )?(?:document|record|report)|in the (?:document|record|report))$","",q,flags=re.I)
    # Values of an explicitly named attribute.
    m=re.fullmatch(r"(?:what (?:is|was|are|were)|what value (?:is|was) recorded for|which value (?:is|was) recorded for)\s+(.+)",q,re.I)
    if m and key(m[1]) in ledger.data:
        return ledger.get(m[1]),"attribute"
    # Relational calculations from independently observed values.
    m=re.fullmatch(r"(?:what is the |calculate the |find the )?(sum|total|combined total|average|mean|difference|absolute difference|signed difference|ratio|minimum|maximum|lower value|higher value|elapsed days|days between)\s+(?:of |between )?(.+?)\s+(?:and|to)\s+(.+)",q,re.I)
    if m:
        return _quantity(norm(m[1]),ledger.get(m[2]),ledger.get(m[3])),norm(m[1])
    m=re.fullmatch(r"(?:what is the |calculate the )?percentage change from (.+?) to (.+)",q,re.I)
    if m:
        return _quantity("percentage change",ledger.get(m[1]),ledger.get(m[2])),"percentage-change"
    m=re.fullmatch(r"what percentage of (.+?) is (.+)",q,re.I)
    if m:
        a,b=ledger.get(m[1]),ledger.get(m[2])
        _same(a,b,{"num"})
        if a[2]<=0:
            return None
        return ("num","percent",100*b[2]/a[2]),"percentage-of"
    m=re.fullmatch(r"(?:which (?:is|was) (?:greater|higher|larger|lower|smaller)|which (?:has|had) the (?:greater|higher|lower|smaller) value)[:,]?\s+(.+?)\s+or\s+(.+)",q,re.I)
    if m:
        # The question lists the two subjects; it does not supply facts.
        a,b=ledger.get(m[1]),ledger.get(m[2])
        _same(a,b,{"num","date"})
        if a[2]==b[2]:
            return None
        low=bool(re.search(r"\b(?:lower|smaller)\b",q.split(m[1],1)[0],re.I))
        selected=m[1] if (a[2]<b[2])==low else m[2]
        return ("text","",key(selected)),"arg-comparison"
    # Boolean queries and assertions; nonliteral mismatch is not negation.
    q=re.sub(r"^(?:is it true that|is the statement true that)\s+","",q,flags=re.I)
    m=re.fullmatch(r"(?:is|was|are|were)\s+(.+?)\s+("+_OPS+r")\s+(.+)",q,re.I)
    if m is None and kind in ("noul","yes_no"):
        m=re.fullmatch(r"(.+?)\s+(?:is|was|are|were)\s+("+_OPS+r")\s+(.+)",q,re.I)
    if m:
        a,b=ledger.get(m[1]),ledger.rhs(m[3])
        op=norm(m[2])
        return ("bool","",_compare(a,b,op)),"comparison-"+op
    m=re.fullmatch(r"(?:does|did)\s+(.+?)\s+(?:equal|match)\s+(.+)",q,re.I)
    if m:
        a,b=ledger.get(m[1]),ledger.rhs(m[2])
        return ("bool","",_compare(a,b,"exactly")),"explicit-equality"
    m=re.fullmatch(r"(?:is|was)\s+(.+?)\s+between\s+(.+?)\s+and\s+(.+?)(?:\s+inclusive)?",q,re.I)
    if m and q.casefold().endswith(" inclusive"):
        a,l,h=ledger.get(m[1]),ledger.rhs(m[2]),ledger.rhs(m[3])
        _same(a,l,{"num","date"});_same(a,h,{"num","date"})
        if l[2]>h[2]:
            return None
        return ("bool","",l[2]<=a[2]<=h[2]),"closed-interval"
    m=re.fullmatch(r"(?:does|did)\s+(.+?)\s+(?:contain|include)\s+(.+)",q,re.I)
    if m:
        a=ledger.get(m[1])
        if a[0]!="list":
            return None
        return ("bool","",norm(m[2]) in a[2]),"closed-list-membership"
    m=re.fullmatch(r"how many (?:items|entries|members|elements) (?:are|were) in (.+)",q,re.I)
    if m:
        a=ledger.get(m[1])
        if a[0]=="list":
            return ("num","scalar",Fraction(len(a[2]))),"closed-list-count"
    # Numeric or boolean direct copular check. Text mismatch is unresolved
    # unless the question explicitly requested exact literal equality.
    m=re.fullmatch(r"(?:is|was)\s+(.+?)\s+(.+)",q,re.I)
    if m:
        splits=[]
        for p in range(1,len(q)):
            if q[p:p+1]!=" ":
                continue
            left=re.sub(r"^(?:is|was)\s+","",q[:p],flags=re.I)
            if key(left) not in ledger.data:
                continue
            try:
                a,b=ledger.get(left),ledger.rhs(q[p+1:])
                _same(a,b,{"num","date","bool"})
                splits.append(a[2]==b[2])
            except (ValueError,ArithmeticError,TypeError):
                continue
        if len(splits)==1:
            return ("bool","",splits[0]),"typed-copula"
    return None

def prove(question,choices,materials,kind="choice"):
    if kind not in ("choice","score","noul","yes_no") or not 2<=len(choices)<=256 or len(set(choices))!=len(choices):
        return None
    if len(materials)!=1:
        return None
    identifier,body=materials[0]
    if not isinstance(identifier,str) or not isinstance(body,str):
        return None
    ledger=Ledger(body)
    if not ledger.data:
        return None
    try:
        derived=derive(question,ledger,kind)
        if derived is None:
            return None
        value,operation=derived
        if value[0]=="list":
            return None
        raw=list(choices)
        labels=[c.partition(":")[0].strip() for c in raw]
        if all(":" in c and c.partition(":")[2].strip() for c in raw) and len(set(map(norm,labels)))==len(labels):
            raw=labels
        values=[_value(c) for c in raw]
        # A supplied unitless number may stand for days only if question
        # explicitly requests days; no other implicit unit assignment.
        if operation in ("elapsed days","days between"):
            values=[("num","time",v[2]*86400) if v[:2]==("num","scalar") else v for v in values]
        hits=[i for i,v in enumerate(values) if v==value]
    except (ValueError,ArithmeticError,TypeError,AttributeError,RecursionError):
        return None
    if len(hits)!=1:
        return None
    trace=(identifier,"observed-record-relation="+operation,
           *(f"field={k};lines={','.join(map(str,lines))};value={v!r}" for k,lines,v in sorted(set(ledger.trace),key=repr)),
           "derived="+repr(value))
    return hits[0],trace

def inline_proof(question,choices):
    # Complete supplied state before the actual request; no choice words
    # are used to extract or reinterpret observations.
    if not isinstance(question,str):
        return None
    lines=question.strip().splitlines()
    if len(lines)<2:
        return None
    return prove(lines[-1],choices,(("inline-observations","\n".join(lines[:-1])),))
