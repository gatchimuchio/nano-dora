# SPDX-License-Identifier: Apache-2.0
"""Finite canonical ensemble from declared energies and degeneracies only.

The state partition and probabilities are computed before choices. The
Hamiltonian levels must be given explicitly, at one fixed positive temperature.
No inference of inaccessible states or approximation by the nearest choice.
"""
import math
import re
from fractions import Fraction
from .finite_science_units import BOLTZMANN,Value,quantity,unit,match,_E_PER_K,_TEMP
from .quantity_laws import _DIMLESS,_ENERGY,Unit


def _list(raw,dimensions):
    m=re.fullmatch(r"\[([^\[\]]+)\]\s*(.*)",raw.strip())
    if not m:
        return None
    suffix=unit(m[2]) if m[2] else None
    if m[2] and (suffix is None or suffix.dimensions!=dimensions):
        return None
    parts=m[1].split(",")
    if not 2<=len(parts)<=32:
        return None
    values=[]
    for v in parts:
        x=quantity(v,dimensions,suffix)
        if x is None:
            return None
        values.append(x[0])
    return tuple(values)


def _target(raw):
    name,sep,units=raw.strip().partition(" in ")
    requested=unit(units) if sep else None
    if sep and requested is None:
        return None
    aliases={
       "partition function":("partition",_DIMLESS,"1"),
       "canonical partition function":("partition",_DIMLESS,"1"),
       "mean energy":("energy",_ENERGY,"J"),
       "internal energy":("energy",_ENERGY,"J"),
       "average energy":("energy",_ENERGY,"J"),
       "helmholtz free energy":("free",_ENERGY,"J"),
       "entropy":("entropy",_E_PER_K,"J/K"),
       "heat capacity":("capacity",_E_PER_K,"J/K"),
       "constant-volume heat capacity":("capacity",_E_PER_K,"J/K"),
       "energy variance":("variance",(2,4,-4,0,0,0),"J^2"),
    }
    row=aliases.get(name.casefold())
    if row is not None:
        if requested is not None and requested.dimensions!=row[1]:
            return None
        return *row,requested,None
    if m:=re.fullmatch(r"probability of (?:the )?energy(?: level)?\s*(?:=|of|at)?\s*(.+)",name,re.I):
        x=quantity(m[1],_ENERGY)
        if x is None or (requested is not None and requested.dimensions!=_DIMLESS):
            return None
        return "probability",_DIMLESS,"1",requested,x[0]
    return None


def observe(question):
    q=" ".join(question.strip().split())
    if not 1<=len(q)<=3000 or re.search(r"\b(?:not|except|unless|before|after|instead|or|approximately)\b",q,re.I):
        return None
    h=re.fullmatch(r"(?:(?:for|given)\s+)?(?:(?:an?|the)\s+)?(?:finite\s+)?canonical ensemble\s*(?:has\s+|with\s+|[:,]\s*)"
                   r"(.+?)\.\s*(?:calculate|find|determine|what is)\s+(?:the\s+)?(.+?)\s*[?.]?",q,re.I)
    if not h:
        return None
    # Only labels outside bracketed lists divide the supplied observations.
    parts=re.split(r"\s*(?:;|,\s*(?:and\s+)?(?=(?:temperature|thermal energy|kBT|energy levels|energies|degeneracies)\s*[:=])|\s+and\s+(?=(?:temperature|thermal energy|kBT|energy levels|energies|degeneracies)\s*[:=]))\s*",h[1],flags=re.I)
    vals={}
    for part in parts:
        m=re.fullmatch(r"(temperature|thermal energy|kBT|energy levels|energies|degeneracies)\s*(?:=|:)\s*(.+)",part,re.I)
        if not m:
            return None
        label={"thermal energy":"thermal","kbt":"thermal","energy levels":"energies"}.get(m[1].casefold(),m[1].casefold())
        if label in vals:
            return None
        vals[label]=m[2]
    if set(vals) not in ({"temperature","energies","degeneracies"},{"thermal","energies","degeneracies"}):
        return None
    if "temperature" in vals:
        t=quantity(vals["temperature"],_TEMP)
        thermal=t[0]*BOLTZMANN if t else None
    else:
        t=quantity(vals["thermal"],_ENERGY)
        thermal=t[0] if t else None
    energies=_list(vals["energies"],_ENERGY)
    raw=re.fullmatch(r"\[([0-9,\s]+)\]",vals["degeneracies"])
    target=_target(h[2])
    if (thermal is None or thermal<=0 or not energies or len(set(energies))!=len(energies)
            or not raw or target is None):
        return None
    digits=[v.strip() for v in raw[1].split(",")]
    if any(not re.fullmatch(r"[1-9]\d{0,5}",v) for v in digits):
        return None
    degeneracy=tuple(map(int,digits))
    if len(degeneracy)!=len(energies):
        return None
    mode,dims,si,display,requested=target
    # Shift by minimum energy before exponentiation to avoid cancellation
    # and preserve the supplied absolute energy reference for Z and F.
    minimum=min(energies)
    shifted=tuple((e-minimum)/thermal for e in energies)
    if not all(map(math.isfinite,shifted)) or abs(minimum/thermal)>10**6:
        return None
    weights=tuple(g*math.exp(-d) for g,d in zip(degeneracy,shifted))
    z=sum(weights)
    if not z>0:
        return None
    ps=tuple(w/z for w in weights)
    u=sum(p*e for p,e in zip(ps,energies))
    variance=sum(p*(e-u)**2 for p,e in zip(ps,energies))
    logz=math.log(z)-minimum/thermal
    if mode=="partition":
        val=math.exp(logz)
        if val==0:
            return None
    elif mode=="energy":
        val=u
    elif mode=="free":
        val=-thermal*logz
    elif mode=="entropy":
        # Per-microstate probabilities of degenerate states; avoid subtracting
        # large absolute energies or taking log(0) for underflowed weights.
        val=-BOLTZMANN*sum(p*math.log(p/g) for p,g in zip(ps,degeneracy) if p>0)
    elif mode=="capacity":
        val=BOLTZMANN*sum(p*((e-u)/thermal)**2 for p,e in zip(ps,energies))
    elif mode=="variance":
        val=variance
    else:
        possible=[i for i,e in enumerate(energies) if abs(e-requested)<=abs(e)/10**10]
        if len(possible)!=1:
            return None
        val=ps[possible[0]]
        if val==0:
            return None
    if not math.isfinite(val):
        return None
    trace=(f"thermal_energy={thermal:.17g} J",f"energies={energies} J",
           f"degeneracies={degeneracy}",f"level_probabilities={ps}",
           "canonical weights=g*exp(-E/kBT); normalization verified",f"requested={mode}")
    if abs(sum(ps)-1)>1e-12 or any(not math.isfinite(p) or p<0 for p in ps):
        return None
    return Value("finite_canonical_ensemble_"+mode,val,dims,si,trace,display)


def find_finite_thermal_ensemble(question,choices):
    try:
        value=observe(question)
        return match(value,choices) if value else ()
    except (ArithmeticError,ValueError,re.error):
        return ()
