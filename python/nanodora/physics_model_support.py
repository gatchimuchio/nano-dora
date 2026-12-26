# SPDX-License-Identifier: Apache-2.0
"""Bounded typed scalar observations for independent physical forward models.

Every argument is a named field from the question, every request names a
single output, and all required arguments must be present exactly once.
Unknown fields, unsupported model scopes, contradictory witnesses, units
and singular computations do not produce a proposal.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import math
import re

from .finite_science_units import unit as ordinary_unit
from .quantity_laws import Unit, _QTY, _ASK, _number, _DIMLESS

ANGLE = (0,0,0,0,0,0,1)
FIELD_B = (1,0,-2,0,0,-1)
FLUX = (1,2,-2,0,0,-1)
ANGULAR_RATE = (0,0,-1,0,0,0,1)
POWER = (1,2,-3,0,0,0)
SPEC_ENERGY = (0,2,-2,0,0,0)
SPEC_MOMENTUM = (0,2,-1,0,0,0)
INV_LENGTH = (0,-1,0,0,0,0)
LENGTH = (0,1,0,0,0,0)
MASS = (1,0,0,0,0,0)
TIME = (0,0,1,0,0,0)
ANGSTROM = Unit(LENGTH,F("1e-10"))
_CUSTOM = {
    "rad": Unit(ANGLE,F(1)), "radian": Unit(ANGLE,F(1)), "radians": Unit(ANGLE,F(1)),
    "°": Unit(ANGLE,F("0.017453292519943295769")), "deg": Unit(ANGLE,F("0.017453292519943295769")),
    "degree": Unit(ANGLE,F("0.017453292519943295769")), "degrees": Unit(ANGLE,F("0.017453292519943295769")),
    "arcsec": Unit(ANGLE,F("4.84813681109536e-6")), "mas": Unit(ANGLE,F("4.84813681109536e-9")),
    "T": Unit(FIELD_B,F(1)), "mT": Unit(FIELD_B,F("1e-3")), "μT": Unit(FIELD_B,F("1e-6")),
    "µT": Unit(FIELD_B,F("1e-6")), "uT": Unit(FIELD_B,F("1e-6")), "G": Unit(FIELD_B,F("1e-4")),
    "Wb": Unit(FLUX,F(1)), "mWb": Unit(FLUX,F("1e-3")), "µWb": Unit(FLUX,F("1e-6")),
    "rad/s": Unit(ANGULAR_RATE,F(1)), "krad/s": Unit(ANGULAR_RATE,F(1000)),
    "yr": Unit(TIME,F(31557600)), "year": Unit(TIME,F(31557600)), "years": Unit(TIME,F(31557600)),
    "au": Unit(LENGTH,F(149597870700)), "AU": Unit(LENGTH,F(149597870700)),
    "pc": Unit(LENGTH,F("3.0856775814913673e16")), "kpc": Unit(LENGTH,F("3.0856775814913673e19")),
    "Mpc": Unit(LENGTH,F("3.0856775814913673e22")), "ly": Unit(LENGTH,F("9.4607304725808e15")),
    "M_sun": Unit(MASS,F("1.988409870698051e30")), "solar masses": Unit(MASS,F("1.988409870698051e30")),
    "solar mass": Unit(MASS,F("1.988409870698051e30")),
    "L_sun": Unit(POWER,F("3.828e26")), "solar luminosities": Unit(POWER,F("3.828e26")),
    "diopter": Unit(INV_LENGTH,F(1)), "diopters": Unit(INV_LENGTH,F(1)), "D": Unit(INV_LENGTH,F(1)),
    "angstrom": ANGSTROM,
}

def physical_unit(s):
    s=s.strip()
    return _CUSTOM.get(s) or ordinary_unit(s)

def physical_quantity(text,dims,default=None):
    m=_QTY.fullmatch(text.strip())
    if not m:
        return None
    u=physical_unit(m["unit"]) if m["unit"] else default
    if u is None and not m["unit"] and dims==_DIMLESS:
        u=Unit(_DIMLESS,F(1))
    if u is None or u.dimensions!=dims or u.offset:
        return None
    number,rounding=_number(m["number"])
    value=float(number*u.scale)
    error=float(rounding*u.scale)
    return (value,error) if math.isfinite(value) and math.isfinite(error) and abs(value)<1e90 else None


@dataclass(frozen=True)
class Role:
    dimensions:tuple
    si:str
    names:tuple[str,...]
    domain:str="any"

def R(dims,si,*names,domain="any"):
    return Role(dims,si,names,domain)

def admissible(value,domain):
    return (domain=="any" or domain=="positive" and value>0 or
            domain=="nonnegative" and value>=0 or domain=="probability" and 0<=value<=1 or
            domain=="eccentricity" and 0<=value<1 or
            domain=="count" and value>0 and value.is_integer())


@dataclass(frozen=True)
class Model:
    name:str
    headers:tuple[str,...]
    inputs:dict
    outputs:dict


def _lookup(name,roles):
    name=name.strip()
    hits=[key for key,role in roles.items() if any(
        name==spelling if len(spelling)==1 else name.casefold()==spelling.casefold()
        for spelling in role.names)]
    return hits[0] if len(hits)==1 else None


def header_body(question,headers):
    if not isinstance(question,str) or not 8<=len(question)<=12000:
        return None
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:
        return None
    ask=asks[0]
    given=question[:ask.start()].strip().rstrip(" .?!;,:")
    request=question[ask.end():].strip().rstrip(" .?!")
    request=re.sub(r"^(?:the|its)\s+","",request,flags=re.I)
    hs="|".join(re.escape(h) for h in sorted(headers,key=len,reverse=True))
    mat=re.match(rf"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?(?:{hs})(?:\s+(?:has|with|having|whose|where|of)\s+|\s*[:,]\s*)",given,re.I)
    if not mat:
        return None
    return given[mat.end():],request


def parse_arguments(body,roles):
    names="|".join(re.escape(n) for n in sorted({n for r in roles.values() for n in r.names},key=len,reverse=True))
    if not names:
        return None
    # Only recognized fields count as complete physical observations. Separate
    # on clause delimiters, not decimal points or any character within units.
    clauses=re.split(r"\s*(?:[,;]\s*(?:and\s+)?|(?<=\S)\.\s+|\s+and\s+)\s*",body,flags=re.I)
    out={}; trace=[]
    for p in clauses:
        m=re.fullmatch(rf"(?:(?:a|an|the|its)\s+)?({names})(?:\s*(?:=|:)\s*|\s+(?:(?:is|are|of)\s+)?)(.+)",p,re.I)
        if not m:
            return None
        k=_lookup(m[1],roles)
        if k is None or k in out:
            return None
        reading=physical_quantity(m[2],roles[k].dimensions)
        if reading is None or not admissible(reading[0],roles[k].domain):
            return None
        out[k]=reading[0]
        trace.append(f"observed {m[1]}={m[2]} -> {reading[0]:.17g} {roles[k].si}")
    if set(out)!=set(roles):
        return None
    return out,tuple(trace)


def target_request(request,roles):
    text,sep,rawunit=request.partition(" in ")
    k=_lookup(text,roles)
    if k is None:
        return None
    r=roles[k]
    display=physical_unit(rawunit) if sep else None
    if sep and (display is None or display.dimensions!=r.dimensions or display.offset):
        return None
    return k,r,display


def exact_choice(choices,value,role,display=None):
    if not math.isfinite(value) or not 2<=len(choices)<=26:
        return None
    hits=[]
    for i,text in enumerate(choices):
        if not isinstance(text,str) or len(text)>256:
            return None
        m=_QTY.fullmatch(text.strip())
        if not m:
            return None
        if m["unit"]:
            u=physical_unit(m["unit"])
            if u is None:
                return None
            if u.dimensions!=role.dimensions:
                continue
        parsed=physical_quantity(text,role.dimensions,display)
        if parsed is None:
            return None
        candidate,precision=parsed
        tol=max(min(precision,abs(value)*.015),abs(value)*1e-9,1e-14 if value==0 else 0)
        if abs(candidate-value)<=tol:
            hits.append(i)
    return hits[0] if len(hits)==1 else None


def solve_models(models,question,choices):
    results=[]
    for model in models:
        parsed=header_body(question,model.headers)
        if parsed is None:
            continue
        values=parse_arguments(parsed[0],model.inputs)
        targets={k:v[0] for k,v in model.outputs.items()}
        wanted=target_request(parsed[1],targets)
        if values is None or wanted is None:
            continue
        k,role,display=wanted
        facts,source=values
        _,formula,operation=model.outputs[k]
        try:
            value=float(operation(facts))
        except (ArithmeticError,ValueError,TypeError):
            continue
        idx=exact_choice(choices,value,role,display)
        if idx is not None:
            results.append((idx,f"{model.name}:{k}",value,role.si,(*source,"model="+model.name,formula,f"derived {k}={value:.17g} {role.si}")))
    return tuple(results)
