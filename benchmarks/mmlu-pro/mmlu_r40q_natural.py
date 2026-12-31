# SPDX-License-Identifier: Apache-2.0
"""Candidate-blind natural observation compiler and finite algebraic closure.

The family scope, typed subject observations and requested role are uniquely
identified before numerical candidate matching. Independent polynomial laws
can infer missing variables in either direction; multiple permitted roots
and inconsistent observations cannot be resolved by candidate choices.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
import math
import re
from mmlu_r33n_dimensions import parse as dimension
from mmlu_r31n_units import observed
from mmlu_r37n_numeric_guard import safe_numeric_text as _safe_text

NUM=r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/[1-9]\d*)?|\.\d+)(?:[eE][+-]?\d{1,2})?"
_UNITWORDS={
    "meters":"m","metres":"m","meter":"m","metre":"m","kilometers":"km","kilometres":"km",
    "centimeters":"cm","centimetres":"cm","millimeters":"mm","millimetres":"mm",
    "kilograms":"kg","kilogram":"kg","grams":"g","gram":"g","milligrams":"mg",
    "seconds":"s","second":"s","minutes":"min","minute":"min","hours":"h","hour":"h",
    "newtons":"N","newton":"N","kilonewtons":"kN","pascals":"Pa","pascal":"Pa",
    "kilopascals":"kPa","megapascals":"MPa","atmospheres":"atm","atmosphere":"atm",
    "joules":"J","joule":"J","kilojoules":"kJ","watts":"W","watt":"W","kilowatts":"kW",
    "volts":"V","volt":"V","amperes":"A","ampere":"A","amps":"A","milliampere":"mA",
    "milliamps":"mA","ohms":"ohm","kilohms":"kohm","farads":"F","farad":"F",
    "microfarads":"µF","microfarad":"µF","henries":"H","henry":"H","hertz":"Hz",
    "moles":"mol","mole":"mol","liters":"L","litres":"L","liter":"L","litre":"L",
    "milliliters":"mL","millilitres":"mL","kelvin":"K",
    "meters per second":"m/s","metres per second":"m/s","kilometers per hour":"km/h",
    "meters per second squared":"m/s^2","metres per second squared":"m/s^2",
    "square meters":"m^2","square metres":"m^2","cubic meters":"m^3","cubic metres":"m^3",
    "grams per mole":"g/mol","kilograms per cubic meter":"kg/m^3","moles per liter":"mol/L",
}
_CUSTOM={
 "atm":("Pa",F(101325)),"kohm":("ohm",F(1000)),"uF":("F",F(1,10**6)),
 "uA":("A",F(1,10**6)),"uH":("H",F(1,10**6)),"M":("mol/L",F(1)),
 "mM":("mol/L",F(1,1000)),"L/mol":("m^3/mol",F(1,1000)),
 "degree Celsius difference":("K",F(1)),"°C difference":("K",F(1)),
 "Wh":("J",F(3600)),"kWh":("J",F(3600000)),"rpm":("Hz",F(1,60)),
 "rad/s":("1/s",F(1)),"eV":("J",F("1.602176634e-19")),"keV":("J",F("1.602176634e-16")),"day":("s",F(86400)),"days":("s",F(86400)),
}
_INFO={}
for symbol,scale in (("bit",1),("bits",1),("B",8),("byte",8),("bytes",8),
                     ("kbit",1000),("Mbit",10**6),("Gbit",10**9),("kB",8000),("MB",8*10**6),
                     ("GB",8*10**9),("KiB",8192),("MiB",8*2**20),("GiB",8*2**30)):
    _INFO[symbol]=((0,0,0,0,0,0,1),F(scale))
    _INFO[symbol+"/s"]=((0,0,-1,0,0,0,1),F(scale))
for symbol,scale in (("bps",1),("kbps",1000),("Mbps",10**6),("Gbps",10**9)):
    _INFO[symbol]=((0,0,-1,0,0,0,1),F(scale))
@lru_cache(maxsize=2048)
def unit(u):
    u=u.strip()
    if u in _INFO:return _INFO[u]
    u=_UNITWORDS.get(u.lower(),u)
    if u in _CUSTOM:
        b,k=_CUSTOM[u];d,s=dimension(b);return d,s*k
    return dimension(u)

def num(s):
    v=F(s.replace(",",""))
    if v.numerator.bit_length()>384 or v.denominator.bit_length()>384 or abs(v)>10**90:
        raise ValueError("quantity bound")
    return v

@dataclass(frozen=True)
class Role:
    names:str
    unit:str="1"
    domain:str="any"
    constants:tuple=()
    def allowed(self,x):
        if not math.isfinite(float(x)) or abs(x)>10**90:return False
        return (self.domain=="any" or self.domain=="positive" and x>0 or self.domain=="nonzero" and x!=0 or
                self.domain=="nonnegative" and x>=0 or self.domain=="prob" and 0<=x<=1 or
                self.domain=="count" and x>=0 and int(x)==x or
                self.domain=="positive_count" and x>0 and int(x)==x)

@dataclass(frozen=True)
class Law:
    name:str
    terms:tuple
    approximate:bool=False
    @property
    def variables(self):return frozenset(x for _,v in self.terms for x in v)
    def coefficients(self,vals,missing):
        out=[F(0)]*3
        for c,vs in self.terms:
            k=sum(x==missing for x in vs)
            if k>2:raise ValueError("degree bound")
            for x in vs:
                if x!=missing:c*=vals[x]
            out[k]+=c
        return out

def law(name,*terms,approximate=False):
    """Terms are (coefficient, space-separated variable symbols); sum equals zero."""
    return Law(name,tuple((F(c),tuple(v.split())) for c,v in terms),approximate)

def relation(name,lhs,rhs,coef=1):
    return law(name,(1,lhs),(-F(coef),rhs))

@dataclass(frozen=True)
class Family:
    name:str
    scope:str
    roles:dict
    laws:tuple
    # Scope captures one concrete noun phrase; no arbitrary facts are discarded.
    pronouns:str=""
    approx:bool=False
    validator:object=None

_LINK=r"(?:(?:is|are|was|were|equals?|equal to|of|at|to|by|:|=)\s*)?"
_LEADER=r"(?:(?:it|its|the|an?|this|with|has|have|having|is|was|and|then)\s+)*"
_BAD=re.compile(r"\b(?:except|unless|instead|rather than|incorrect|unknown|uncertain|not known|not given|at least|at most|more than|less than|approximately)\b",re.I)
_ASK=r"(?:what (?:is|are|was|were|would be|will be)|calculate|find|determine|compute|evaluate|how much|how many)\s+"
_BOUND=re.compile(r"(?<!\d),(?!\d)|,(?=\s)|;|\.(?=\s)|\s+(?:and|while|with|having|has|have|for)\s+",re.I)
_POST=r"(?:\s+(?:for it|of it|of the (?:object|system|circuit|firm|sample|process)|does it (?:have|draw|produce|dissipate|consume)|flows through it|is required))?"
def normalize(text):
    return " ".join(text.replace("−","-").replace("–","-").replace("×","*").replace("’","'").strip().rstrip("?.").split())

def typed_quantity(raw,role,*,bare=False):
    raw=raw.strip()
    m=re.fullmatch(rf"(?:\$\s*)?({NUM})(?:\s*(.*))?",raw)
    if not m:return None
    x=num(m[1]);u=(m[2] or "").strip()
    cash=raw.startswith("$") or u.lower() in ("dollar","dollars","usd")
    if role.unit=="cash":
        if u and u.lower() not in ("dollar","dollars","usd"):return None
        return x if not u or cash else None
    if cash:return None
    if role.unit=="rate":
        if u in ("%","percent","per cent"):return x/100
        return x if not u else None
    if role.unit=="1":return x if u in ("","1") else None
    if not u:return x if bare else None
    a,b=unit(u),unit(role.unit)
    if a is None or b is None or a[0]!=b[0]:return None
    return x*a[1]/b[1]

@lru_cache(maxsize=4096)
def role_patterns(names):
    return (re.compile(rf"^{_LEADER}(?:{names})\s*{_LINK}(?P<value>.+)$",re.I),
            re.compile(rf"^{_LEADER}(?P<value>.+?)\s+(?:(?:as|of|for|is|are)\s+(?:(?:the|its|a|an)\s+)?)?(?:{names})$",re.I))

def parse_fact(segment,roles,pronouns):
    # Only strip an expressly authorized reference to the one leading subject.
    variants=[segment]
    if pronouns:
        m=re.match(rf"^(?:the\s+)?(?:{pronouns})(?:'s\s+|\s+(?:has|have|is|was|contains|uses)\s+)",segment,re.I)
        if m:variants.append(segment[m.end():].strip())
    found=set()
    # A naked physical quantity identifies a role only when units uniquely
    # determine that role inside the already explicit single-subject scope.
    # Never infer a role for numbers/currency/rates or two equal dimensions.
    for variant in variants:
        v=re.sub(r"^(?:(?:with|of|at|for|is|has|having|an?|the)\s+)+","",variant,flags=re.I)
        hits=[]
        for key,role in roles.items():
            if role.unit in ("1","cash","rate"):continue
            x=typed_quantity(v,role)
            if x is not None and role.allowed(x):hits.append((key,x))
        if len(hits)==1:found.add(hits[0])
    for variant in variants:
        for key,role in roles.items():
            for pat in role_patterns(role.names):
                m=pat.fullmatch(variant)
                if m:
                    value=typed_quantity(m["value"],role)
                    if value is not None and role.allowed(value):found.add((key,value))
            for pattern,value in role.constants:
                if re.fullmatch(pattern,variant,re.I) and role.allowed(value):found.add((key,F(value)))
    return found

def observation_sets(text,family):
    # Full consumption via bounded clause segmentation, including field labels
    # that contain conjunctions. Vector/matrix facts live in separate schemas.
    text=text.strip(" .,:;")
    if len(text)>2200 or _BAD.search(text):return ()
    cuts=[(m.start(),m.end()) for m in _BOUND.finditer(text)]
    if len(cuts)>30:return ()
    cuts.append((len(text),len(text)))
    outputs=set();visits=0
    def walk(pos,vals):
        nonlocal visits
        visits+=1
        if visits>4000:raise ValueError("parse budget")
        if pos==len(text):
            if vals:outputs.add(tuple(sorted(vals.items())))
            return
        if len(vals)>=len(family.roles):return
        for stop,end in cuts:
            if stop<=pos:continue
            chunk=text[pos:stop].strip()
            if not chunk:continue
            for key,value in parse_fact(chunk,family.roles,family.pronouns):
                if key in vals:continue
                vals[key]=value;walk(end,vals);del vals[key]
    walk(0,{})
    return tuple(outputs)

def split_question(text):
    # Ask-last and goal-first constructions share the same scope and facts.
    q=normalize(text)
    last=re.fullmatch(rf"(.+?)(?:[.;]\s+|,\s+){_ASK}(.+)",q,re.I)
    if last:return ((last[1],last[2]),)
    first=re.fullmatch(rf"{_ASK}(.+?)\s+(?:for|of|in|through)\s+(.+)",q,re.I)
    if first:return ((first[2],first[1]),)
    return ()

def target_roles(target,family):
    found=[]
    t=re.sub(r"^(?:(?:the|its|a|an)\s+)+","",target.strip(),flags=re.I)
    possible=(t,)
    # Unit request is split only on a suffix and later dimension checked.
    if " in " in t:
        name,u=t.rsplit(" in ",1);possible+=(name,)
    else:name,u=t,None
    for key,role in family.roles.items():
        for s in possible:
            if not re.fullmatch(rf"(?:{role.names}){_POST}",s,re.I):continue
            target_unit=None if s==t else u
            if target_unit:
                if role.unit=="rate":
                    if target_unit not in ("%","percent"):continue
                elif role.unit=="cash":
                    if target_unit.lower() not in ("usd","dollar","dollars"):continue
                else:
                    a,b=unit(target_unit),unit(role.unit)
                    if a is None or b is None or a[0]!=b[0]:continue
            found.append((key,target_unit))
    return tuple(dict.fromkeys(found))

def _equal(a,b):
    return a==b if isinstance(a,F) and isinstance(b,F) else math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=0.)

def _sqrt(q):
    if isinstance(q,F):
        a,b=math.isqrt(q.numerator),math.isqrt(q.denominator)
        if a*a==q.numerator and b*b==q.denominator:return F(a,b)
    return math.sqrt(float(q))

def _bounded(v):
    if isinstance(v,F) and (v.numerator.bit_length()>2048 or v.denominator.bit_length()>2048):raise ValueError("algebra budget")
    if not math.isfinite(float(v)) or abs(v)>10**90:raise ValueError("result bound")
    return v

def roots(a,b,c):
    # Equation a+b*x+c*x*x=0. Preserve exact rational roots where possible.
    if c==0:
        return () if b==0 else (_bounded(-a/b),)
    disc=b*b-4*c*a
    if disc<0:return ()
    d=_sqrt(disc)
    if isinstance(d,F):
        return tuple(dict.fromkeys((_bounded((-b+d)/(2*c)),_bounded((-b-d)/(2*c)))))
    # Numerically stable quadratic evaluation. No candidate-guided branch.
    z=-.5*(float(b)+math.copysign(float(d),float(b)))
    if z==0:return (0.,)
    return tuple(dict.fromkeys((_bounded(z/float(c)),_bounded(float(a)/z))))

def linear_deductions(laws,vals,roles):
    # Eliminate jointly linear unknowns even when no individual equation
    # has only one missing role. Exact RREF: infer a pivot only when no
    # free variable remains in its row. No assumed zero/free assignment.
    keys=sorted(set(roles)-set(vals));col={k:i for i,k in enumerate(keys)}
    if not keys:return {}
    rows=[];names=[]
    for L in laws:
        row=[F(0)]*(len(keys)+1)
        linear=True
        for c,vs in L.terms:
            missing=[v for v in vs if v not in vals]
            if len(missing)>1:linear=False;break
            for v in vs:
                if v in vals:c*=vals[v]
            if not isinstance(c,F):linear=False;break
            if missing:row[col[missing[0]]]+=c
            else:row[-1]-=c
        if not linear:continue
        if any(row):rows.append(row);names.append(L.name)
    rank=0
    for j in range(len(keys)):
        p=next((i for i in range(rank,len(rows)) if rows[i][j]),None)
        if p is None:continue
        rows[p],rows[rank]=rows[rank],rows[p]
        pivot=rows[rank][j];rows[rank]=[_bounded(x/pivot) for x in rows[rank]]
        for i in range(len(rows)):
            if i==rank:continue
            factor=rows[i][j]
            if factor:rows[i]=[_bounded(a-factor*b) for a,b in zip(rows[i],rows[rank])]
        rank+=1
    result={}
    for row in rows:
        ids=[i for i,v in enumerate(row[:-1]) if v]
        if not ids:
            if row[-1]:raise ValueError("inconsistent linear relations")
        elif len(ids)==1:
            j=ids[0];x=row[-1]/row[j];k=keys[j]
            if not roles[k].allowed(x):raise ValueError("derived linear value outside domain")
            result[k]=(x,"joint linear elimination from "+", ".join(names),any(L.approximate for L in laws))
    return result

def closure(family,observations,target):
    vals=dict(observations);trace=[];unknown=set(family.roles)-set(vals)
    if family.validator and not family.validator(vals):return None
    if target in vals:return None  # requested unknown, not restatement
    approx=family.approx
    # Only unique roots from one law are introduced. Fully specified laws
    # must agree, independently of the request or answer-choice set.
    for _ in range(len(unknown)+1):
        proposals={}
        for L in family.laws:
            missing=L.variables-set(vals)
            if not missing:
                terms=[c*math.prod(vals[v] for v in vs) for c,vs in L.terms]
                total=sum(terms)
                if any(isinstance(x,float) for x in terms):
                    scale=sum(abs(x) for x in terms)
                    if not math.isclose(total,0,rel_tol=0,abs_tol=1e-10*max(1e-90,scale)):return None
                elif total:return None
            elif len(missing)==1:
                k=next(iter(missing))
                if any(vs.count(k)>2 for _,vs in L.terms):continue
                a,b,c=L.coefficients(vals,k)
                if a==b==c==0:continue
                rs=[x for x in roots(a,b,c) if family.roles[k].allowed(x)]
                if not rs:return None
                if len(rs)!=1:continue
                proposals.setdefault(k,[]).append((rs[0],L.name,L.approximate))
        for k,p in linear_deductions(family.laws,vals,family.roles).items():proposals.setdefault(k,[]).append(p)
        if not proposals:break
        for k,ps in proposals.items():
            if any(not _equal(ps[0][0],x) for x,_,_ in ps):return None
            vals[k]=ps[0][0];approx=approx or any(ap or isinstance(x,float) for x,_,ap in ps)
            trace.append((k,vals[k],tuple(law for _,law,_ in ps)))
        if family.validator and not family.validator(vals):return None
    if target not in vals:return None
    return vals[target],tuple(trace),approx

def bind(value,role,requested,choices,approx=False):
    hits=[]
    # All physical unitless alternatives require an explicit output unit.
    for i,c in enumerate(choices):
        c=c.strip()
        if role.unit not in ("1","rate","cash") and requested and re.fullmatch(NUM,c):
            a,b=unit(requested),unit(role.unit)
            x=num(c)*a[1]/b[1]
        elif role.unit=="rate" and requested in ("%","percent") and re.fullmatch(NUM,c):
            x=num(c)/100
        else:x=typed_quantity(c,role)
        if x is None:continue
        if _equal(x,value):hits.append(i);continue
        m=re.match(NUM,c)
        # A nonterminating exact ratio may have a conventional displayed
        # decimal; use its own rounding precision, bounded relative error.
        decimal_form=bool(m and "." in m[0] and "/" not in m[0])
        if approx or decimal_form:
            if not m or "/" in m[0]:continue
            mantissa=m[0].lower().split("e",1)[0]
            exponent=int(m[0].lower().split("e",1)[1]) if "e" in m[0].lower() else 0
            places=len(mantissa.split(".",1)[1]) if "." in mantissa else 0
            precision=F(10)**(exponent-places)/2
            # Convert displayed precision in the same requested/explicit unit.
            suff=c[m.end():].strip()
            if role.unit=="rate" and (suff in ("%","percent") or requested in ("%","percent") and not suff):precision/=100
            elif role.unit not in ("rate","cash","1"):
                a,b=unit(suff or requested or role.unit),unit(role.unit)
                if a is None or b is None or a[0]!=b[0]:continue
                precision*=a[1]/b[1]
            if abs(float(x-value))<=min(float(precision),max(1e-90,abs(float(value)))*(.02 if approx else .005)):hits.append(i)
    return hits[0] if len(hits)==1 else None

@lru_cache(maxsize=2048)
def _scope(scope):
    return re.compile(rf"^(?:(?:consider|suppose|given|assume)\s+)?(?:an?|the|this)?\s*(?:{scope})(?=\s|[:,.;]|$)",re.I)

def scoped_states(state,family):
    m=_scope(family.scope).match(state)
    if m:yield state[m.end():].strip()
    # Natural attributive subject (e.g. a 5 kg block). Preserve the
    # adjective quantity as its own fully checked observation.
    m=re.match(rf"^(?:a|an|the)\s+({NUM})\s+",state,re.I)
    if m:
        remaining=state[m.end():]
        for split in re.finditer(r"\s+",remaining):
            quantity=m[1]+" "+remaining[:split.start()]
            evidence=parse_fact(quantity,family.roles,"")
            if len(evidence)!=1:continue
            rest=remaining[split.end():]
            scope=_scope(family.scope).match(rest)
            if scope:yield quantity+"; "+rest[scope.end():].strip()

def infer(question,choices,families):
    if not _safe_text(question,choices) or len(choices)<2 or len(choices)>26 or len(question)>4000:return None
    records=[]
    try:
        for state,target in split_question(question):
            for family in families:
                targets=target_roles(target,family)
                if len(targets)!=1:continue
                for body in scoped_states(state,family):
                    for vals in observation_sets(body,family):
                        row=(family,targets[0],vals)
                        if row not in records:records.append(row)
        if len(records)!=1:return None
        family,(key,u),obs=records[0]
        answer=closure(family,obs,key)
        if answer is None:return None
        value,trace,approx=answer
        j=bind(value,family.roles[key],u,choices,approx)
        if j is not None:
            return j,"r40_closure_"+family.name,f"scope={family.name}; typed observations={obs}; independently derived {trace}; target={key}",str(value)
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError,re.error):return None
    return None
