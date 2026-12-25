# SPDX-License-Identifier: Apache-2.0
"""Finite homogeneous ideal-mixture reaction equilibrium.

The declared balanced equation, its own equilibrium constant, all initial
concentrations, constant volume and ideal activity model determine an extent.
The reaction quotient is monotone in that feasible extent. No reaction
mechanisms, data tables, or products are inferred.
"""
import math
import re

from .reaction_stoichiometry import balance,_ARROW,_species,_FORMULA
from .finite_science_units import Value,quantity,match,unit
from .composed_quantity_laws import _MOLARITY
from .quantity_laws import _DIMLESS


def _observation(question):
    q=" ".join(question.strip().split())
    if not 1<=len(q)<=3000 or re.search(r"\b(?:not|except|unless|nonideal|approximate|varying volume|other reactions)\b",q,re.I):
        return None
    m=re.fullmatch(r"(?:(?:for|given)\s+)?(?:(?:an?|the)\s+)?(ideal dilute solution|ideal gas mixture)\s+at constant volume"
                   r"\s+with\s+(?:the\s+)?balanced (?:equilibrium reaction|reaction|equation)\s*:\s*(.+?)\.\s*"
                   r"(?:the\s+)?(?:dimensionless concentration equilibrium constant|concentration equilibrium constant|Kc|K_c)"
                   r"\s*(?:=|is|:)\s*(.+?)\.\s*"
                   r"(?:the\s+)?initial concentrations\s+(?:are|are given by)\s+(.+?)\.\s*"
                   r"(?:calculate|find|determine|what is)\s+(?:the\s+)?(.+?)\s*[?.]?",q,re.I)
    if not m:
        return None
    phase,equation,k_text,initial,target=m.groups()
    if re.search(r"\((?:s|l)\)",equation,re.I):
        return None
    if phase.casefold()=="ideal dilute solution" and re.search(r"\(g\)",equation):
        return None
    if phase.casefold()=="ideal gas mixture" and re.search(r"\(aq\)",equation):
        return None
    reaction=balance(equation,require_balanced=True)
    kval=quantity(k_text,_DIMLESS)
    if reaction is None or kval is None or kval[0]<=0:
        return None
    # K belongs to exactly the stated equation, not its primitive multiple.
    sides=re.split(_ARROW,equation)
    reactants,products=(tuple(_species(s) for s in side.split("+")) for side in sides)
    coefficients=tuple(-x[2] for x in reactants)+tuple(x[2] for x in products)
    names=reaction.species
    values={}
    for p in re.split(r"\s*(?:,\s*(?:and\s+)?|;\s*|\s+and\s+)\s*",initial,flags=re.I):
        row=re.fullmatch(rf"({_FORMULA})\s*(?:=|:)\s*(.+)",p)
        if row is None or row[1] not in names or row[1] in values:
            return None
        concentration=quantity(row[2],_MOLARITY)
        if concentration is None or concentration[0]<0:
            return None
        values[row[1]]=concentration[0]/1000 # activity c/(1 mol/L)
    if set(values)!=set(names):
        return None
    c=tuple(values[n] for n in names)
    if any(x>1e9 or (x>0 and x<1e-100) for x in c):
        return None
    lower=max(-x/v for x,v in zip(c,coefficients) if v>0)
    upper=min(-x/v for x,v in zip(c,coefficients) if v<0)
    if not lower<upper:
        return None
    logk=math.log(kval[0])
    def concentrations(extent):
        return tuple(x+v*extent for x,v in zip(c,coefficients))
    def quotient(extent):
        state=concentrations(extent)
        if min(state)<=0:
            return None
        return sum(v*math.log(x) for x,v in zip(state,coefficients))
    # Endpoint singularities are physical; use an interior root with a
    # verified residual and bounds. The derivative is sum(nu^2/c)>0.
    lo,hi=lower,upper
    for _ in range(180):
        mid=(lo+hi)/2
        z=quotient(mid)
        if z is None:
            return None
        if abs(z-logk)<1e-11:
            break
        if z<logk:
            lo=mid
        else:
            hi=mid
        if mid==lo==hi or (hi-lo)<=1e-15*max(abs(lo),abs(hi),1e-100):
            break
    extent=(lo+hi)/2 if abs(z-logk)>=1e-11 else mid
    val=quotient(extent)
    final=concentrations(extent)
    if val is None or abs(val-logk)>1e-7 or not all(x>0 for x in final):
        return None
    trace=(f"model={phase}; constant volume; c standard=1 mol/L",f"Kc={kval[0]}",
           f"signed_stoichiometry={tuple(zip(names,coefficients))}",
           f"initial_concentrations={tuple(zip(names,c))} mol/L",
           f"extent={extent:.17g} mol/L",f"equilibrium_concentrations={tuple(zip(names,final))} mol/L",
           f"log_quotient_residual={val-logk:.3g}; strict monotonicity and positivity checked")
    role,sep,unit_name=target.partition(" in ")
    display=unit(unit_name) if sep else None
    if sep and display is None:
        return None
    if a:=re.fullmatch(r"(?:equilibrium )?concentration of ("+_FORMULA+r")",role,re.I):
        if a[1] not in names or display is not None and display.dimensions!=_MOLARITY:
            return None
        return Value("ideal_reaction_equilibrium_concentration",1000*final[names.index(a[1])],
                     _MOLARITY,"mol/m^3",trace,display)
    if role.casefold() in {"equilibrium reaction extent concentration","extent concentration","equilibrium extent concentration"}:
        if display is not None and display.dimensions!=_MOLARITY:
            return None
        return Value("ideal_reaction_equilibrium_extent_concentration",1000*extent,_MOLARITY,"mol/m^3",trace,display)
    if role.casefold() in {"initial reaction quotient","initial concentration quotient"} and not sep:
        a=quotient(0)
        if a is None:
            return None
        return Value("ideal_reaction_initial_quotient",math.exp(a),_DIMLESS,"1",trace)
    return None


def find_ideal_reaction_equilibrium(question,choices):
    try:
        value=_observation(question)
        return match(value,choices) if value else ()
    except (ValueError,ArithmeticError,re.error):
        return ()
