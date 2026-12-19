# SPDX-License-Identifier: Apache-2.0
"""Elementary SI dimensional relations, checked by exponent algebra.

No item-specific answer text or identifiers. This module does not infer a
physical quantity merely from a matching dimension (e.g. energy vs torque).
"""
from __future__ import annotations
import re

# Coordinates: mass, length, time, electric current, temperature, amount.
_ZERO=(0,0,0,0,0,0)
def _add(a,b): return tuple(x+y for x,y in zip(a,b,strict=True))
def _mul(a,n): return tuple(x*n for x in a)
def _basis(i): return tuple(int(j==i) for j in range(6))
M,L,T,I,K,N=(_basis(i) for i in range(6))
V=_add(L,_mul(T,-1))
ACC=_add(V,_mul(T,-1))
FORCE=_add(M,ACC)
ENERGY=_add(FORCE,L)
POWER=_add(ENERGY,_mul(T,-1))
PRESSURE=_add(FORCE,_mul(L,-2))
CHARGE=_add(I,T)
VOLTAGE=_add(POWER,_mul(I,-1))
RESISTANCE=_add(VOLTAGE,_mul(I,-1))
FLUX=_add(VOLTAGE,T)
D={
    "mass":M,"length":L,"time":T,"electric current":I,"temperature":K,
    "amount of substance":N,"velocity":V,"speed":V,"acceleration":ACC,
    "force":FORCE,"weight":FORCE,"momentum":_add(M,V),"impulse":_add(FORCE,T),
    "work":ENERGY,"energy":ENERGY,"heat":ENERGY,"torque":ENERGY,"power":POWER,
    "pressure":PRESSURE,"stress":PRESSURE,"frequency":_mul(T,-1),
    "density":_add(M,_mul(L,-3)),"mass density":_add(M,_mul(L,-3)),
    "dynamic viscosity":_add(PRESSURE,T),
    "kinematic viscosity":_add(_mul(L,2),_mul(T,-1)),
    "electric charge":CHARGE,"charge":CHARGE,"electric potential":VOLTAGE,
    "potential difference":VOLTAGE,"voltage":VOLTAGE,"electrical resistance":RESISTANCE,
    "resistance":RESISTANCE,"electrical conductance":_mul(RESISTANCE,-1),
    "capacitance":_add(CHARGE,_mul(VOLTAGE,-1)),
    "inductance":_add(FLUX,_mul(I,-1)),"magnetic flux":FLUX,
    "magnetic flux density":_add(FLUX,_mul(L,-2)),
    "electric field strength":_add(VOLTAGE,_mul(L,-1)),
    "resistivity":_add(RESISTANCE,L),"electrical resistivity":_add(RESISTANCE,L),
    "conductivity":_mul(_add(RESISTANCE,L),-1),
    "surface tension":_add(FORCE,_mul(L,-1)),
    "specific heat capacity":_add(_add(ENERGY,_mul(M,-1)),_mul(K,-1)),
    "heat capacity":_add(ENERGY,_mul(K,-1)),
    "thermal conductivity":_add(_add(POWER,_mul(L,-1)),_mul(K,-1)),
    "entropy":_add(ENERGY,_mul(K,-1)),
    "gravitational constant":_add(FORCE,_add(_mul(L,2),_mul(M,-2))),
    "planck constant":_add(ENERGY,T),"planck's constant":_add(ENERGY,T),
}
UNITS={"kg":M,"m":L,"s":T,"A":I,"K":K,"mol":N,"Hz":D["frequency"],"N":FORCE,
       "J":ENERGY,"W":POWER,"Pa":PRESSURE,"C":CHARGE,"V":VOLTAGE,"Ω":RESISTANCE,
       "S":_mul(RESISTANCE,-1),"F":D["capacitance"],"H":D["inductance"],"Wb":FLUX,
       "T":D["magnetic flux density"]}
NAMES={"kilogram":"kg","meter":"m","metre":"m","second":"s","ampere":"A",
       "kelvin":"K","mole":"mol","hertz":"Hz","newton":"N","joule":"J","watt":"W",
       "pascal":"Pa","coulomb":"C","volt":"V","ohm":"Ω","siemens":"S",
       "farad":"F","henry":"H","weber":"Wb","tesla":"T"}
DIM_SYMBOLS={"M":M,"L":L,"T":T,"I":I,"Θ":K,"N":N}
def _parse(text, dimensions=False):
    s=text.strip().rstrip(".").replace("−","-").replace("·","*").replace("×","*")
    if dimensions:
        s=s.strip("[]")
        units=DIM_SYMBOLS
    else:
        units=UNITS
        if s.lower() in NAMES:
            s=NAMES[s.lower()]
    # Entire expression consists of named units, optional integral powers,
    # multiplication, and at most one slash. No ambiguous chained division.
    parts=s.split("/")
    if len(parts)>2:return None
    result=_ZERO
    for side,part in enumerate(parts):
        part=part.strip()
        if part=="1":continue
        tokens=part.replace("*"," ").split()
        if not tokens:return None
        for tok in tokens:
            m=re.fullmatch(r"([A-Za-zΩΘ]+)(?:\^?([+-]?[0-9]{1,2})|\^\{([+-]?[0-9]{1,2})\})?",tok)
            if not m or m[1] not in units:return None
            n=int(m[2] or m[3] or 1)
            result=_add(result,_mul(units[m[1]],n if side==0 else -n))
    return result

def infer(question,choices):
    if len(question)>400 or not re.search(r"\b(?:dimension|dimensional|unit|units)\b",question,re.I):
        return None
    q=" ".join(question.lower().split()).rstrip("?.")
    task=re.fullmatch(r"(?:(?:what (?:is|are)|which of the following is) (?:the )?|give (?:the )?|find (?:the )?)(si unit|si units|base si units|dimensional formula|dimensions|dimension) (?:of|for) (?:the )?([a-z' ]+)",q)
    if not task or task[2] not in D:return None
    kind,quantity=task.groups()
    dim=D[quantity]
    dimensions=kind.startswith("dimension")
    # Unit dimensions alone do not distinguish named SI units for torque
    # vs energy, or standard conventions for special units. Require either
    # all base-unit expressions or an unambiguous named unit question.
    if not dimensions:
        if quantity in {"torque","heat","work","energy"} and any(c.strip().lower().rstrip(".") in {"j","joule","n m","n*m"} for c in choices):
            return None
    parsed=[_parse(c,dimensions) for c in choices]
    hits=[i for i,v in enumerate(parsed) if v==dim]
    if len(hits)!=1:return None
    return hits[0],"dimensions_si" if not dimensions else "dimensions_exponents",f"SI exponent algebra for {quantity}: {dim} in (kg,m,s,A,K,mol)",str(dim)
