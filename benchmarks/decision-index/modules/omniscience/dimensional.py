"""Exact dimensional scale for explicit unit products, powers and quotients."""
from fractions import Fraction
import re

# dimensions length, mass, time; definitions exact
_U={
    "m":((1,0,0),Fraction(1)),"cm":((1,0,0),Fraction(1,100)),"mm":((1,0,0),Fraction(1,1000)),
    "km":((1,0,0),Fraction(1000)),"in":((1,0,0),Fraction(127,5000)),"ft":((1,0,0),Fraction(381,1250)),
    "kg":((0,1,0),Fraction(1)),"g":((0,1,0),Fraction(1,1000)),"mg":((0,1,0),Fraction(1,1000000)),
    "s":((0,0,1),Fraction(1)),"min":((0,0,1),Fraction(60)),"h":((0,0,1),Fraction(3600)),
    "L":((3,0,0),Fraction(1,1000)),"mL":((3,0,0),Fraction(1,1000000)),
    "N":((1,1,-2),Fraction(1)),"Pa":((-1,1,-2),Fraction(1)),
    "J":((2,1,-2),Fraction(1)),"Wh":((2,1,-2),Fraction(3600)),"kWh":((2,1,-2),Fraction(3600000)),
    "W":((2,1,-3),Fraction(1)),
}
_NUMBER=r"[+-]?[0-9]{1,15}(?:\.[0-9]{1,12}|/[1-9][0-9]{0,11})?"
_UNIT=r"[A-Za-z]+(?:\^[+-]?[1-6])?(?:[*/·][A-Za-z]+(?:\^[+-]?[1-6])?){0,5}"

def _factor(text):
    text=text.replace("²","^2").replace("³","^3").replace("·","*")
    if text.count("/")>1:return None
    dim=[0,0,0]; value=Fraction(1); denominator=False
    for i,part in enumerate(re.split(r"([*/])",text)):
        if i%2:
            if part=="/":denominator=True
            elif denominator:return None # avoid ambiguous a/b*c grammar
            continue
        m=re.fullmatch(r"([A-Za-z]+)(?:\^([+-]?[1-6]))?",part)
        if not m or m[1] not in _U:return None
        d,f=_U[m[1]]; power=int(m[2] or "1")*(-1 if denominator else 1)
        for j in range(3):dim[j]+=d[j]*power
        value*=f**power
    return tuple(dim),value

def derive(q):
    q=q.replace("²","^2").replace("³","^3")
    m=re.fullmatch(rf"(?:Convert|convert) ({_NUMBER}) ({_UNIT}) (?:to|into) ({_UNIT})[?.]?",q)
    if not m:
        m=re.fullmatch(rf"(?:What|what) is ({_NUMBER}) ({_UNIT}) in ({_UNIT})\?",q)
    if not m:return None
    x,u,v=m.groups();a,b=_factor(u),_factor(v)
    if not a or not b or a[0]!=b[0] or u==v:return None
    # Existing simple SI route owns available scalar prefixes. This covers
    # compound geometry and explicit coherent-unit products.
    if not any(c in u+v for c in "^*/·") and not any(t in (u,v) for t in ("L","mL","in","ft","Wh","kWh")):return None
    result=Fraction(x)*a[1]/b[1]
    return (x,u,v,f"dimensions={a[0]}",f"source_scale={a[1]}",f"target_scale={b[1]}"),str(result)

def supports(rel,candidate,*,audit=False):
    c=candidate.replace("²","^2").replace("³","^3")
    m=re.fullmatch(rf"({_NUMBER})(?: ({_UNIT}))?",c)
    if not m:return False
    x,u,v=rel[:3];a,b=_factor(u),_factor(v)
    unit=_factor(m[2]) if m[2] else b
    if unit!=b:return False
    if audit:return Fraction(m[1])*b[1]==Fraction(x)*a[1]
    return Fraction(m[1])==Fraction(x)*a[1]/b[1]
