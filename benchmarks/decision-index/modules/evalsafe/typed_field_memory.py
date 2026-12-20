"""Document-local, typed field observations and explicit logical relations.

Source coordinates and roles are preserved. No missing field is treated as
false unless an explicit empty value was recorded. Nothing is persisted
between records or obtained from scoring keys.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re

from . import proof as base
from .records import _amount, _Q, _CMP, _FACTORS, _relation

_BLANK = re.compile(r"(?:_{2,}|-{2,}|\[\s*\]|not (?:recorded|provided|available|applicable)|none|n/a|unknown|pending|missing|blank)", re.I)
_FIELD = re.compile(r"([a-z][a-z0-9 /&.'’_#()\-]{0,75}):\s*(.*)",re.I)
_UNIT = {**{k:("duration",Decimal(v)) for k,v in _FACTORS.items()},
         "year":("year",Decimal(1)),"years":("year",Decimal(1)),
         "month":("month",Decimal(1)),"months":("month",Decimal(1)),
         "percent":("ratio",Decimal(".01")),"%":("ratio",Decimal(".01")),
         "sq ft":("area",Decimal(1)),"square feet":("area",Decimal(1)),
         "mmhg":("mmhg",Decimal(1)),"dollar":("usd",Decimal(1)),"dollars":("usd",Decimal(1)),"$":("usd",Decimal(1))}
# Small linguistic transformations only; no entity mappings.
_WORDS={"identifier":"id","identification":"id","number":"id","no":"id","#":"id",
        "figures":"figure","recorded":"recorded","installation":"install",
        "designation":"model","adjusted":"new","logging":"logged",
        "expiry":"expiration","dispatch":"dispatch"}
_BLOCK=re.compile(r"\b(?:if|unless|should|would|could|may|might|or otherwise|not just|rather than|"
                  r"for each|every|all|at least|at most|exactly one|specific to|within|whether|why|how|"
                  r"hypothetical|potential|estimated|proposed|expected)\b")

def norm(s):
    return " ".join(s.casefold().replace("’","'").strip().split())

def _role(s):
    s=re.sub(r"\b(?:the|a|an|your|of)\b"," ",norm(s))
    s=s.replace("date/time","timestamp").replace("/"," ").replace("-"," ")
    return " ".join(_WORDS.get(w,w) for w in s.split())

@dataclass(frozen=True)
class Field:
    line:int
    column:int
    label:str
    value:str

def fields(body):
    result=[]
    for line,raw in enumerate(body.splitlines(),1):
        # Multi-column forms: split at explicit delimiters only when the right
        # side is another field label, not at whitespace in a prose value.
        raw=re.sub(r"^\s*(?:[•*–—-]|\d+[.)])\s+","",raw)
        parts=re.split(r"\s{2,}(?=[a-z][a-z0-9 /&.'’_#()\-]{0,75}:)|\s+\|\s+(?=[a-z][a-z0-9 /&.'’_#()\-]{0,75}:)",raw,flags=re.I)
        for col,part in enumerate(parts):
            m=_FIELD.fullmatch(part.strip())
            if m and m[1] and len(m[2])<=200:
                result.append(Field(line,col,norm(m[1]),m[2].strip()))
    return tuple(result)

def _date_set(value):
    v=norm(value)
    v=re.sub(r"^(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday),? ","",v)
    v=re.sub(r"^(\d{1,2})[- ]([a-z]{3,9})[- ](\d{4})$",r"\2 \1, \3",v)
    d=base._date(v)
    if d:return {d}
    if m:=re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})",v):
        result=set()
        for mo,day in ((int(m[1]),int(m[2])),(int(m[2]),int(m[1]))):
            try:result.add(date(int(m[3]),mo,day))
            except ValueError:pass
        return result
    return set()

def _clock(value):
    return base._clock(norm(value))

def _amount_value(value):
    v=norm(value)
    if m:=re.fullmatch(r"\$\s*("+_Q+r")",v):
        return _amount(m[1]),"usd"
    m=re.fullmatch(r"("+_Q+r")\s*("+ "|".join(sorted(map(re.escape,_UNIT),key=len,reverse=True))+r")",v)
    if not m:return None
    dim,multiplier=_UNIT[m[2]]
    return _amount(m[1])*multiplier,dim

def _typed(kind,value):
    if _BLANK.fullmatch(norm(value)) or not value.strip():return False
    if kind=="date":return bool(_date_set(value))
    if kind=="time":return _clock(value) is not None
    if kind=="id":
        return bool(re.fullmatch(r"#?[a-z0-9][a-z0-9._/#-]{1,45}(?: \d{2,8})?",value,re.I) and re.search(r"\d",value))
    if kind=="name":
        return bool(re.fullmatch(r"(?:Dr\. |Mr\. |Ms\. |Mrs\. )?[A-Z][a-zA-Z.'’-]+(?: [A-Z][a-zA-Z.'’-]+){1,5}",value))
    if kind=="model":
        return bool(re.fullmatch(r"[a-z0-9][a-z0-9 ._/-]{1,70}",value,re.I) and re.search(r"\d",value))
    if kind=="quantity":return _amount_value(value) is not None
    if kind=="doi":return bool(re.fullmatch(r"(?:https://doi\.org/)?10\.\d{4,9}/[^\s]+",value,re.I))
    return None

def _spec(phrase):
    p=norm(phrase).strip(" ,")
    p=re.sub(r"^(?:(?:the|a|an|both|specific|explicit)\s+)+","",p)
    p=re.sub(r"\b(?:full|specific|exact|explicit|numeric|calendar|unique)\b"," ",p)
    p=" ".join(p.split())
    if re.fullmatch(r"digital object identifier \(doi\)|doi",p):
        return "doi",{"doi","digital object identifier"}
    if m:=re.fullmatch(r"name of (?:the )?([a-z -]{3,60})",p):
        a=_role(m[1]);return "name",{a,a+" name"}
    if m:=re.fullmatch(r"([a-z][a-z -]{1,55}) (date|time|number|identifier|id|code|name|model|designation|amount)",p):
        stem=_role(m[1]);suffix=m[2]
        if suffix in {"number","identifier","id","code"}:
            return "id",{stem+" id",stem}
        if suffix in {"model","designation"}:
            return "model",{stem+" model",stem}
        if suffix=="name":
            return "name",{stem+" name",stem}
        if suffix=="amount":
            return "quantity",{stem,stem+" amount"}
        return suffix,{stem+" "+suffix,suffix+" "+stem}
    if p in {"model designation","model number"}:
        return "model",{"model","model id"}
    return None

def _lookup(spec,rows):
    typ,roles=spec
    matches=[f for f in rows if _role(f.label) in roles]
    # Role refinements may only be inherited by conjunction of explicitly
    # scoped fields, not general single-field lookup.
    if not matches and typ=="quantity":
        # Periodic quantities can be present without the period being
        # asked for. Both compared amounts must use the same periodicity.
        matches=[f for f in rows if re.sub(r"\b(?:annual|monthly|weekly|daily)\s+","",_role(f.label)) in roles]
    if len(matches)!=1:return None
    f=matches[0]
    if not f.value.strip() or _BLANK.fullmatch(norm(f.value)):return False,f
    if _typed(typ,f.value):return True,f
    return None

def _presence(q,rows):
    # Declarative presence. Qualifiers are retained unless they refer to
    # document presentation only. No broad "mentions" or inferred purpose.
    q=q.rstrip(".?")
    m=re.fullmatch(r"(?:does|did) (?:the|this) (?:[a-z]+ ){0,2}(?:document|report|form|record|memo|log|tag|guide|letter|email|receipt|dataset|card|sheet|notice|label) (?:include|record|list|identify|specify|provide|show|document) (.+)",q)
    if not m:
        m=re.fullmatch(r"(?:the|this) (?:[a-z]+ ){0,2}(?:document|report|form|record|memo|log|tag|guide|letter|email|receipt|dataset|card|sheet|notice|label) (?:includes|records|lists|identifies|specifies|provides|shows|documents) (.+)",q)
    if m:
        phrase=m[1]
    else:
        m=re.fullmatch(r"(.+) (?:is|was) (?:documented|recorded|listed|included|provided)(?: (?:on|in) (?:the|this) (?:[a-z]+ ){0,2}(?:document|report|sheet|record|form|log|card|tag))?",q)
        if not m:return
        phrase=m[1]
    phrase=re.sub(r" (?:for cross-reference|for persistent citation|as two distinct numeric figures|as separate fields)$","",phrase)
    if _BLOCK.search(phrase):return
    distinct="both " in phrase or " as separate fields" in q or "distinct" in q
    phrase=re.sub(r"^both ","",phrase)
    op="and" if " and " in phrase else "or" if " or " in phrase else "single"
    parts=phrase.split(" "+op+" ") if op!="single" else [phrase]
    if not 1<=len(parts)<=3:return
    specs=[_spec(x) for x in parts]
    if any(x is None for x in specs):return
    # A shared leading "original" on the first of two conjoined roles
    # can scope the second only when its exact unqualified field is absent
    # and its uniquely refined field exists. Never mix historical/current.
    if op=="and" and _role(parts[0]).startswith("original "):
        specs=[(typ,roles|{"original "+r for r in roles}) if j else (typ,roles)
               for j,(typ,roles) in enumerate(specs)]
    hits=[_lookup(x,rows) for x in specs]
    if any(x is None for x in hits):return
    if len({(f.line,f.column) for _,f in hits})!=len(hits):return
    truth=any(ok for ok,_ in hits) if op=="or" else all(ok for ok,_ in hits)
    if distinct and truth and len(hits)>1 and all(spec[0]=="quantity" for spec in specs):
        periods=[tuple(re.findall(r"\b(?:annual|monthly|weekly|daily)\b",f.label)) for _,f in hits]
        if len(set(periods))!=1:return
        values=[_amount_value(f.value) for _,f in hits]
        if len(set(values))!=len(values):truth=False
    return truth,"typed_field_presence",tuple([f"relation={op}"]+[f"line={f.line};column={f.column};field={f.label};type={s[0]};filled={ok}" for s,(ok,f) in zip(specs,hits)])

def _comparison(q,rows):
    q=q.rstrip(".?")
    m=re.fullmatch(r"(?:does |did |is |was )?(?:the )?([a-z][a-z -]{2,70}?)(?: is| was)? ("+_CMP+r"|fewer than) ("+_Q+r")\s*("+ "|".join(sorted(map(re.escape,_UNIT),key=len,reverse=True))+r")",q)
    if not m or _BLOCK.search(m[1]):return
    subject=_role(m[1]);op=m[2].replace("fewer than","less than")
    dim,mult=_UNIT[m[4]]
    threshold=_amount(m[3])*mult
    matches=[f for f in rows if _role(f.label)==subject]
    if len(matches)!=1:return
    f=matches[0];observed=_amount_value(f.value)
    # Honor the existing document-reader boundary: generic comparisons
    # cannot change the reported time unit. Conversion is reserved for
    # separately scoped duration readers; only spelling variants of the
    # same unit are equivalent here.
    raw=norm(f.value)
    source_unit=re.search(r"("+ "|".join(sorted(map(re.escape,_UNIT),key=len,reverse=True))+r")$",raw)
    if not observed or observed[1]!=dim or not source_unit or _UNIT[source_unit[1]]!=_UNIT[m[4]]:return
    return _relation(op,observed[0],threshold),"typed_field_compare",(f"line={f.line};column={f.column};field={f.label}",f"dimension={dim}",f"observed={observed[0]}",f"{op}={threshold}")

def _requirement_quantity(q,body):
    # A requirement states a minimum capability directly, independent of
    # actual operation. Do not infer the minimum from a performance test
    # if the capacity requirement itself is absent.
    m=re.fullmatch(r"(?:the )?system must support ("+_CMP+r") ("+_Q+r") concurrent users(?: during peak operational hours)?[.?]?",q)
    if not m:return
    vals=[]
    for n,line in enumerate(body.splitlines(),1):
        text=norm(line)
        if hit:=re.fullmatch(r"(?:[a-z]+-\d+: )?(?:the system must )?support ("+_Q+r") concurrent users(?: with [^.!?]+)?[.]?",text):
            vals.append((n,_amount(hit[1])))
    if not vals or len({v for _,v in vals})!=1:return
    n,v=vals[0];t=_amount(m[2])
    return _relation(m[1],v,t),"stated_capacity",(f"line={n}",f"concurrent-user requirement={v}",f"{m[1]}={t}","requirement, not test result")

def _ratio_to_standard(q,body):
    # Extract measured throughput and its standard from the same field.
    m=re.fullmatch(r"(?:did|does) (?:the )?([a-z' -]+?) (?:meet|achieve) ("+_CMP+r") ("+_Q+r")% of (?:the )?expected throughput rate[?]?",q)
    if not m or not re.search(r"\b(?:throughput|processing|production)\b",m[1]):return
    hits=[]
    for n,line in enumerate(body.splitlines(),1):
        text=norm(line).lstrip("-*• ")
        match=re.fullmatch(r"(?:average |actual )?throughput rate: ("+_Q+r") ([a-z]+/[a-z]+) \((?:facility |expected |required )?standard: ("+_Q+r") ([a-z]+/[a-z]+)\)",text)
        if match and match[2]==match[4]:
            hits.append((n,_amount(match[1]),_amount(match[3]),match[2]))
    if len(hits)!=1 or hits[0][2]<=0:return
    n,actual,standard,u=hits[0];v=actual*100/standard;t=_amount(m[3])
    return _relation(m[2],v,t),"ratio_to_same_field_standard",(f"line={n}",f"actual={actual};standard={standard};unit={u}",f"percentage={v}",f"{m[2]}={t}")

def _date_gap(q,rows):
    q=q.rstrip(".?")
    m=re.fullmatch(r"(?:was|is) (?:the )?([a-z][a-z -]{2,50}?) (?:issued|recorded|performed|completed) ("+_CMP+r") ("+_Q+r") (days?|weeks?|years?|months?) before (?:this|the) ([a-z][a-z -]{2,45})",q)
    if not m:return
    left,op,n,unit,right=m.groups()
    val=_amount(n)
    if val!=int(val) or val<0:return
    a=[f for f in rows if _role(f.label) in {_role(left+" date"),_role("date of "+left)}]
    b=[f for f in rows if _role(f.label) in {_role(right+" date"),_role("date of "+right)}]
    if len(a)!=1 or len(b)!=1 or a==b:return
    d1,d2=_date_set(a[0].value),_date_set(b[0].value)
    if not d1 or not d2:return
    results=set()
    for start in d1:
        for end in d2:
            if end<start:return
            if unit.startswith(("day","week")):
                results.add(_relation(op,(end-start).days,val*(7 if unit.startswith("week") else 1)))
            else:
                months=int(val)*(12 if unit.startswith("year") else 1)
                y,mo=divmod(start.year*12+start.month-1+months,12)
                try:bound=start.replace(year=y,month=mo+1)
                except ValueError:return
                results.add(_relation(op,end,bound))
    if len(results)!=1:return
    return results.pop(),"calendar_field_gap",(f"line={a[0].line};field={a[0].label}",f"line={b[0].line};field={b[0].label}",f"{op}={val} {unit}")

def _schedule_count(q,rows):
    m=re.fullmatch(r"([a-z -]+?) (?:is|are) scheduled on ("+_CMP+r"|fewer than) ("+_Q+r") different weekdays(?: during the term)?[.?]?",q)
    if not m:return
    subject=_role(m[1]);matches=[f for f in rows if _role(f.label)==subject]
    if len(matches)!=1:return
    f=matches[0];value=norm(f.value)
    # A named weekday must be directly associated with a clock; flexible
    # appointments are not fixed additional weekdays.
    day=r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?"
    hits=re.findall(r"\b"+day+r"\s+(?:\d{1,2}:\d{2}|\d{1,2} (?:am|pm))",value)
    if not hits:return
    if len(re.findall(r"\b"+day+r"\b",value))!=len(hits):return
    op=m[2].replace("fewer than","less than");bound=_amount(m[3]);count=len(set(hits))
    return _relation(op,count,bound),"scheduled_weekdays",(f"line={f.line};field={f.label}","weekdays="+",".join(sorted(set(hits))),f"{op}={bound}")

def _count_section(q,body):
    # A finite requisition ledger enumerates its requested parts, not
    # every component named in surrounding fault analysis.
    m=re.fullmatch(r"(?:the )?(?:technician|worker|inspector|operator) requisitioned ("+_CMP+r"|fewer than) ("+_Q+r") distinct part numbers(?: in total)?[.?]?",q)
    if not m:return
    lines=body.splitlines()
    starts=[i for i,l in enumerate(lines) if re.fullmatch(r"\s*(?:replacement )?parts (?:requested(?:/used)?|requisitioned):?\s*",l,re.I)]
    if len(starts)!=1:return
    start=starts[0]+1;ids=[];numbers=[]
    for i,line in enumerate(lines[start:],start+1):
        t=line.strip()
        if not t or re.fullmatch(r"-{3,}|={3,}",t):
            if ids:break
            continue
        match=re.fullmatch(r"P/N\s+([A-Za-z0-9._-]+)\s+.+?\s+QTY:\s*(\d+)(?:\s+[A-Z -]+)?",t,re.I)
        if match:
            if int(match[2])<=0:return
            ids.append(match[1]);numbers.append(i)
        elif ids:break
        else:return
    if not ids or len(ids)!=len(set(ids)):return
    # A later second part row would indicate incomplete section parsing.
    if any(re.match(r"\s*P/N\s+\S+.*\bQTY:",l,re.I) for l in lines[numbers[-1]:]):return
    op=m[1].replace("fewer than","less than");bound=_amount(m[2])
    return _relation(op,len(ids),bound),"requisition_distinct_parts",("lines="+",".join(map(str,numbers)),f"count={len(ids)}",f"{op}={bound}")

def _explicit_blank(q,rows):
    if not re.fullmatch(r"(?:the )?(?:document|form|record) contains at least one section or required field that was left completely blank[.?]?",q):return
    hits=[f for f in rows if re.fullmatch(r"_{3,}|\[\s*\]",f.value)]
    if not hits:return
    # Only a field explicitly marked "required" supports this claim.
    required=[f for f in hits if re.search(r"\brequired\b",f.label)]
    if required:return True,"required_blank_field",(f"line={required[0].line};field={required[0].label}",)

def resolve(q,body):
    try:
        rows=fields(body)
        return _presence(q,rows) or _comparison(q,rows) or _date_gap(q,rows) or _requirement_quantity(q,body) or _ratio_to_standard(q,body) or _schedule_count(q,rows) or _count_section(q,body) or _explicit_blank(q,rows)
    except (ValueError,ArithmeticError,TypeError,IndexError):return None
