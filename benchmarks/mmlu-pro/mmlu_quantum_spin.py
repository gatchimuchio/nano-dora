# SPDX-License-Identifier: Apache-2.0
"""Angular momentum eigenvalues and invariant rest energy, with dimensional matches."""
from fractions import Fraction
from math import pi, sqrt
import re
from mmlu_thermal import _clean, _N

_HBAR = 6.62607015e-34/(2*pi)
_SPIN_HALF = frozenset(('proton', 'neutron', 'electron', 'positron', 'muon'))

def _pick(choices, value, unit, rule, trace):
    hits=[]
    for i, raw in enumerate(choices):
        s=_clean(raw)
        m=re.fullmatch(rf'({_N})(?: *(?:x|×)? *10\^(-?\d{{1,2}}))? *{re.escape(unit)}',s)
        if not m:continue
        scale=10.**int(m[2] or 0)
        step=scale*10.**(-len(m[1].partition('.')[2]))
        if abs(float(m[1])*scale-value)<step/2:hits.append(i)
    if len(hits)==1:return hits[0], 'quantum_'+rule, trace, format(value,'.16g')

def infer(question, choices):
    if len(question)>1000:return None
    q=_clean(question.replace('⁄','/'))
    if m:=re.fullmatch(r'(?:what is the maximum value of the z-component of|calculate(?: the magnitude of)?) the spin angular momentum of (?:an? )?([a-z0-9]+)[.?]? *(?:\[i=([0-9]{1,3}(?:/[1-9][0-9]{0,2})?)\]|give a numerical answer)',q):
        spin=Fraction(m[2]) if m[2] else Fraction(1,2) if m[1] in _SPIN_HALF else None
        if spin is None or spin<0 or (2*spin).denominator!=1:return None
        z=q.startswith('what is the maximum')
        value=float(spin)*_HBAR if z else sqrt(float(spin*(spin+1)))*_HBAR
        return _pick(choices,value,'j s','spin_projection' if z else 'spin_magnitude',f'I={spin}; '+('J_z(max)=I*hbar' if z else '|J|=sqrt(I(I+1))*hbar'))
    if m:=re.fullmatch(rf'the rest mass of a particle with total energy ({_N}) (ev|kev|mev|gev|tev) and momentum ({_N}) \2/c is approximately',q):
        e,p=map(Fraction,(m[1],m[3]))
        if e<=0 or p>e:return None
        return _pick(choices,sqrt(float(e*e-p*p)),m[2]+'/c^2','mass_invariant',f'(mc^2)^2=E^2-(pc)^2={e*e-p*p} {m[2]}^2')
