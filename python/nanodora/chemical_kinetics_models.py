# SPDX-License-Identifier: Apache-2.0
"""Integrated, single-reactant kinetic models and two-temperature Arrhenius law."""
import math
from .chemical_model_input import (
    R_GAS, CONC, TIME, RATE, MOL_ENERGY, TEMPERATURE, INV_TIME, ELAPSED,
    role, read_state, checked_value, close_columns, reader,
)
from .quantity_laws import _DIMLESS

_POS = lambda x: x > 0
_NONNEG = lambda x: x >= 0
_FRAC = lambda x: 0 <= x <= 1

def _generic_order(question, order):
    ordinal = ("zero","first","second")[order]
    kd = tuple((1-order)*d - t for d,t in zip(CONC,TIME))
    si = ("mol/m^3/s","1/s","m^3/mol/s")[order]
    roles = {
        "c0":role(CONC,"mol/m^3","initial reactant concentration","initial concentration","c0","[A]0"),
        "c":role(CONC,"mol/m^3","remaining reactant concentration","remaining concentration","final concentration","reactant concentration","concentration","[A]"),
        "k":role(kd,si,"rate constant","kinetic constant","k"),
        "t":ELAPSED,
    }
    extras = {
        "half":role(TIME,"s","half-life","half life","t1/2"),
        "fraction":role(_DIMLESS,"1","fraction remaining","fraction of reactant remaining","remaining fraction"),
        "conversion":role(_DIMLESS,"1","conversion","fraction reacted","fraction consumed","fraction of reactant consumed"),
        "rate":role(RATE,"mol/m^3/s","instantaneous reaction rate","instantaneous rate","disappearance rate"),
    }
    # Include outputs in the input schema too: a stated half-life or
    # conversion is a valid measured condition of that same model.
    roles = {**roles, **extras}
    parsed = read_state(question, (ordinal+"-order reaction",ordinal+" order reaction",
                       ordinal+"-order irreversible reaction",ordinal+" order irreversible reaction"), roles, roles)
    if parsed is None:
        return None
    s, target, spec, display = parsed
    if target in s or ("c0" not in s and "c" not in s):
        return None
    # Integrated decay equations for exactly the explicitly stated order.
    # Depletion is a hard boundary for zero order; a negative prediction is
    # not silently clamped. Inverse zero denominators are indeterminate.
    if order == 0:
        c_t = lambda c0,k,t: c0-k*t
        k_t = lambda c0,c,t: (c0-c)/t if t>0 else None
        t_k = lambda c0,c,k: (c0-c)/k
        c0_t = lambda c,k,t: c+k*t
        half = lambda c0,k: c0/(2*k)
        k_half = lambda c0,h: c0/(2*h)
    elif order == 1:
        c_t = lambda c0,k,t: c0*math.exp(-k*t)
        k_t = lambda c0,c,t: math.log(c0/c)/t if t>0 and c>0 else None
        t_k = lambda c0,c,k: math.log(c0/c)/k if c>0 else None
        c0_t = lambda c,k,t: c*math.exp(k*t)
        half = lambda c0,k: math.log(2)/k
        k_half = lambda c0,h: math.log(2)/h
    else:
        c_t = lambda c0,k,t: c0/(1+c0*k*t)
        k_t = lambda c0,c,t: (1/c-1/c0)/t if t>0 and c>0 else None
        t_k = lambda c0,c,k: (1/c-1/c0)/k if c>0 else None
        c0_t = lambda c,k,t: 1/(1/c-k*t) if c>0 and 1/c>k*t else None
        half = lambda c0,k: 1/(k*c0)
        k_half = lambda c0,h: 1/(c0*h)
    limits = {"c0":_POS,"c":_NONNEG if order==0 else _POS,"k":_POS,"t":_NONNEG,
              "half":_POS,"fraction":_FRAC,"conversion":_FRAC,"rate":_NONNEG}
    forms = [
        ("c",("c0","k","t"),c_t), ("c0",("c","k","t"),c0_t),
        ("half",("c0","k"),half), ("k",("c0","half"),k_half),
        ("fraction",("c0","c"),lambda c0,c:c/c0),
        ("conversion",("fraction",),lambda f:1-f),
        ("fraction",("conversion",),lambda f:1-f),
        ("c",("c0","fraction"),lambda c0,f:c0*f),
        ("rate",("k","c"),lambda k,c:k*c**order),
    ]
    # Only derive inverse quantities when time and reactant concentrations
    # discriminate k. t=0 is allowed for direct forward substitution.
    forms.append(("k",("c0","c","t"),lambda c0,c,t:k_t(c0,c,t) if t>0 else None))
    forms.append(("t",("c0","c","k"),t_k))
    v = close_columns(s,limits,forms)
    if v is None or target not in v:
        return None
    # Zero elapsed time can imply k=0 only from an indeterminate inverse;
    # no such inference is accepted. All observed concentrations remain
    # consistent with the solved interval.
    return checked_value("integrated_"+ordinal+"_order_"+target,v[target],target,spec,display,s,
                         "irreversible single-reactant integrated law", "derived="+str(tuple(sorted(v.items()))))


def _arrhenius(question):
    roles={
        "t1":role(TEMPERATURE,"K","initial temperature","lower temperature","first temperature","temperature 1","T1"),
        "t2":role(TEMPERATURE,"K","final temperature","higher temperature","second temperature","temperature 2","T2"),
        "k1":role(INV_TIME,"1/s","initial rate constant","first rate constant","rate constant 1","k1"),
        "k2":role(INV_TIME,"1/s","final rate constant","second rate constant","rate constant 2","k2"),
        "ratio":role(_DIMLESS,"1","rate constant ratio","ratio k2/k1","k2/k1","rate ratio"),
        "ea":role(MOL_ENERGY,"J/mol","activation energy","Ea","E_a"),
    }
    p=read_state(question,("arrhenius reaction","arrhenius kinetic model","reaction obeying the arrhenius equation",
                          "reaction obeying arrhenius kinetics"),roles,roles)
    if p is None:
        return None
    s,target,spec,display=p
    if target in s or not {"t1","t2"}<=s.keys() or s["t1"]<=0 or s["t2"]<=0:
        return None
    x=(1/s["t1"]-1/s["t2"])/R_GAS
    if x == 0:
        return None
    limits={k:_POS for k in roles}
    # Activation energy can be signed in an apparent Arrhenius model.
    limits["ea"]=lambda z:math.isfinite(z)
    forms=(
      ("ratio",("ea",),lambda e:math.exp(e*x)),
      ("ea",("ratio",),lambda r:math.log(r)/x),
      ("k2",("k1","ratio"),lambda k,r:k*r),
      ("k1",("k2","ratio"),lambda k,r:k/r),
      ("ratio",("k1","k2"),lambda a,b:b/a),
    )
    v=close_columns(s,limits,forms)
    if not v or target not in v:
        return None
    return checked_value("arrhenius_two_temperature_"+target,v[target],target,spec,display,s,
                         f"ln(k2/k1)=Ea/R*(1/T1-1/T2); coefficient={x:.17g}")


def find_chemical_kinetics_models(question,choices):
    return reader(question,choices,(lambda q:_generic_order(q,0),lambda q:_generic_order(q,1),
                                    lambda q:_generic_order(q,2),_arrhenius))
