# SPDX-License-Identifier: Apache-2.0
"""Common unit-normalized scalar reading for explicit finite science models."""
from dataclasses import dataclass
from fractions import Fraction
import math

from .quantity_laws import _QTY, _number, Unit, _DIMLESS
from .composed_quantity_laws import parse_unit

BOLTZMANN=1.380649e-23
_E_PER_K=(1,2,-2,-1,0,0)
_MOLAR_ENERGY=(1,2,-2,0,-1,0)
_TEMP=(0,0,0,1,0,0)
_TIME=(0,0,1,0,0,0)


def unit(raw):
    if raw in {"%", "percent"}:
        return Unit(_DIMLESS,Fraction(1,100))
    if raw in {"k_B", "kB", "k_B units", "Boltzmann constants"}:
        return Unit(_E_PER_K,Fraction("1.380649e-23"))
    return parse_unit(raw)


def quantity(raw,dimensions,default=None,*,difference=False):
    """Read a signed named quantity. Return SI value and rounding interval."""
    m=_QTY.fullmatch(raw.strip())
    if not m:
        return None
    u=unit(m["unit"]) if m["unit"] else default
    if u is None and not m["unit"] and dimensions==_DIMLESS:
        u=Unit(_DIMLESS,Fraction(1))
    if u is None or u.dimensions!=dimensions:
        return None
    number,rounding=_number(m["number"])
    value=float(number*u.scale+(0 if difference else u.offset))
    error=float(rounding*u.scale)
    return (value,error) if math.isfinite(value) and math.isfinite(error) else None


@dataclass(frozen=True)
class Value:
    law:str
    value:float
    dimensions:tuple
    si:str
    trace:tuple[str,...]
    display:Unit|None=None


def match(value,choices):
    if not math.isfinite(value.value) or not 2<=len(choices)<=26:
        return ()
    found=[]
    for i,text in enumerate(choices):
        if not isinstance(text,str) or len(text)>256:
            return ()
        m=_QTY.fullmatch(text.strip())
        if not m:
            return ()
        u=unit(m["unit"]) if m["unit"] else value.display
        if u is None and not m["unit"] and value.dimensions==_DIMLESS:
            u=Unit(_DIMLESS,Fraction(1))
        if u is None:
            return ()
        if u.dimensions!=value.dimensions:
            continue
        parsed=quantity(text,value.dimensions,value.display)
        if parsed is None:
            return ()
        number,rounding=parsed
        # Require the candidate's stated precision, capped to 2% of the
        # computed quantity. A near match never wins by relative ranking.
        tolerance=max(min(rounding,abs(value.value)/50),abs(value.value)/10**9)
        if abs(number-value.value)<=tolerance:
            found.append(i)
    if len(found)!=1:
        return ()
    return ((found[0],value.law,value.value,value.si,value.trace),)
