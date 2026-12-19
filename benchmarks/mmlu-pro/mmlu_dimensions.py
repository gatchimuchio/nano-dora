# SPDX-License-Identifier: Apache-2.0
"""Dimension algebra over the SI base dimensions, with strict task binding."""
from __future__ import annotations

import re

# Order: mass, length, time, current, temperature, amount, luminous intensity.
_ZERO=(0,)*7
_BASE={k:tuple(int(i==j) for i in range(7)) for j,k in enumerate(("kg","m","s","A","K","mol","cd"))}
_DIM={k:_BASE[u] for k,u in zip(("M","L","T","I","Theta","N","J"),_BASE)}

def _add(a,b,n=1):
    return tuple(x+n*y for x,y in zip(a,b))

def _product(*terms):
    v=_ZERO
    for a,n in terms:v=_add(v,a,n)
    return v

M,L,T,I,K,N,J=_BASE.values()
V={
    "velocity":_product((L,1),(T,-1)),
    "speed":_product((L,1),(T,-1)),
    "acceleration":_product((L,1),(T,-2)),
    "momentum":_product((M,1),(L,1),(T,-1)),
    "force":_product((M,1),(L,1),(T,-2)),
    "frequency":_product((T,-1),),
    "density":_product((M,1),(L,-3)),
    "area":_product((L,2),),
    "volume":_product((L,3),),
    "electric charge":_product((I,1),(T,1)),
}
V["impulse"]=V["momentum"]
V["work"]=V["energy"]=V["kinetic energy"]=V["torque"]=_add(V["force"],L)
V["pressure"]=V["stress"]=_add(V["force"],L,-2)
V["power"]=_add(V["energy"],T,-1)
V["dynamic viscosity"]=_add(V["pressure"],T)
V["kinematic viscosity"]=_product((L,2),(T,-1))
V["angular momentum"]=_add(V["momentum"],L)
V["electric potential"]=V["potential difference"]=V["voltage"]=_add(V["energy"],V["electric charge"],-1)
V["electrical resistance"]=V["electric resistance"]=_add(V["voltage"],I,-1)
V["capacitance"]=_add(V["electric charge"],V["voltage"],-1)
V["electric field"]=_add(V["force"],V["electric charge"],-1)
V["magnetic flux density"]=_add(V["force"],_add(I,L),-1)
V["magnetic flux"]=_add(V["magnetic flux density"],L,2)
V["inductance"]=_add(V["magnetic flux"],I,-1)
V["specific heat capacity"]=_add(_add(V["energy"],M,-1),K,-1)
V["thermal conductivity"]=_add(_add(V["power"],L,-1),K,-1)
V["surface tension"]=_add(V["force"],L,-1)
V["gravitational constant"]=_product((M,-1),(L,3),(T,-2))
V["planck's constant"]=_add(V["energy"],T)
V["spring constant"]=_add(V["force"],L,-1)
V["moment of inertia"]=_add(M,L,2)
V["wavelength"]=L
V["diffusion coefficient"]=V["kinematic viscosity"]

def _parse(text,table):
    s=text.strip().strip("$").replace("−","-").replace("·","*").replace(r"\cdot","*").replace(r"\times","*")
    s=re.sub(r"\\(?:mathrm|text)\{([^{}]+)\}",r"\1",s)
    s=re.sub(r"\^\{([+-]?\d+)\}",r"^\1",s)
    if s.startswith("[") and s.endswith("]"):s=s[1:-1]
    s=re.sub(r"\s*\*\s*","*",s)
    s=re.sub(r"\s*/\s*","/",s)
    s=re.sub(r"\s+","*",s)
    # A single slash divides the whole remaining multiplicative expression.
    if s.count("/")>1:return None
    sides=s.split("/")
    if not all(sides):return None
    if len(sides)==2 and '*' in sides[1]:return None
    keys="|".join(sorted(map(re.escape,table),key=len,reverse=True))
    token=re.compile(rf"({keys})(?:\^([+-]?\d{{1,2}}))?")
    v=_ZERO
    for side,part in enumerate(sides):
        if part=="1":continue
        for factor in part.split("*"):
            if not factor:return None
            # No implicit adjacency for SI unit symbols; MLT typography is
            # unambiguous because the accepted dimension tokens are distinct.
            p=0
            while p<len(factor):
                m=token.match(factor,p)
                if not m:return None
                p=m.end()
                if table is _BASE and p!=len(factor):return None
                n=int(m[2] or "1")
                if abs(n)>12:return None
                v=_add(v,table[m[1]],n*(-1 if side else 1))
    return v

def infer(question,choices):
    if not isinstance(question,str) or len(question)>1000 or not 2<=len(choices)<=26:return None
    q=" ".join(question.lower().replace("’","'").split()).rstrip("?.:")
    # The prompt must request dimensions, not units of a particular magnitude
    # or a choice between physically distinct quantities sharing dimensions.
    m=re.fullmatch(r"(?:what (?:are|is)|find|determine|give|which of the following (?:is|are)) (?:the )?(dimensional formula|dimensions|si base units|si base unit expression) (?:of|for) (?:the )?(.+)",q)
    if not m or m[2] not in V:return None
    table=_BASE if m[1].startswith("si ") else _DIM
    expected=V[m[2]]
    got=[_parse(c,table) for c in choices]
    if any(v is None for v in got):return None
    hits=[i for i,v in enumerate(got) if v==expected]
    if len(hits)==1:
        return hits[0],"dimensions_vector",f"{m[2]}: SI exponent vector mass,length,time,current,temperature,amount,luminous-intensity={expected}",str(expected)
