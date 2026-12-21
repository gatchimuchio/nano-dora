# SPDX-License-Identifier: Apache-2.0
"""Descriptive equilibrium and population-model arithmetic with explicit limits.

Only idealized model quantities in a question are evaluated. No preparation,
experimental optimization or biological intervention guidance is generated.
"""
import math
import re
from .stellar_relations import text, N, value, n, one, match_numeric
from .quantum_linear import _single


def sci(raw):
    return value(re.sub(r'(?<=\d)\s*[xX]\s*(?=10)', '*',text(raw)))


SC=r'(?:[+-]?10\s*\^\s*\{?[+-]?\d+\}?|[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*(?:[xX*]\s*10\s*\^\s*\{?[+-]?\d+\}?|e[+-]?\d+))?)'


def acid_ph(c,ka,kw=1e-14,na=0.):
    """Electroneutrality: H + Na = OH + analytical_acid * Ka/(Ka+H)."""
    if not c>=0 or not ka>0 or not kw>0 or not na>=0:raise ValueError('invalid equilibrium data')
    lo,hi=1e-16,max(10.,c+na+1.)
    for _ in range(150):
        h=math.sqrt(lo*hi)
        charge=h+na-kw/h-c*ka/(ka+h)
        if charge>0:hi=h
        else:lo=h
    return -math.log10(math.sqrt(lo*hi))


def dilute_acid(s,choices):
    if not re.search(r'\b(?:what is|calculate|find|determine)\b[^?]{0,70}\bpH\b',s,re.I) or not re.search(r'\baqueous solution\b',s,re.I):return ()
    if not re.search(r'\b(?:boric|acetic|formic|monoprotic weak) acid\b',s,re.I):return ()
    if re.search(r'\b(?:buffer|mixture|mix|salt|add|polyprotic|hydrochloric|sulfuric)\b',s,re.I):return ()
    if not re.search(r'25\s*(?:°\s*)?C\b',s,re.I):return ()
    c=one(rf'\bcontaining\s+({SC})\s*M\b',s);ka=one(rf'\bKa\s*=\s*({SC})',s)
    if c is None or ka is None:return ()
    return match_numeric(choices,acid_ph(sci(c),sci(ka)),'weak_acid_water_charge_balance',('monoprotic effective acid model at 25 C','mass balance, Ka and water autoionization, charge neutrality'),rtol=.0018)


def buffer_comparison(s,choices):
    if not (re.search(r'\bacetic acid\b|CH3COOH',s,re.I) and re.search(r'\bNaOH\b',s,re.I) and re.search(r'\bdifference\b[^?]{0,60}\bpH\b',s,re.I) and re.search(r'\bthird experiment\b',s,re.I)):return ()
    # All volumes/concentrations must be explicit and the third experiment independent.
    acid=one(rf'({N})\s*(?:cm3|cm\^3|mL)\s*({SC})\s*M\s*(?:CH3COOH|acetic acid)',s)
    bases=re.findall(rf'({N})\s*(?:cm3|cm\^3|mL)\s*({SC})\s*M\s*NaOH',s,re.I)
    water=n(rf'({N})\s*(?:cm3|cm\^3|mL)\s*water\b',s)
    ka=one(rf'\bKa(?:\s+for\s+acetic acid)?\s*(?:is|=)\s*({SC})',s)
    if acid is None or len(bases)!=3 or water is None or ka is None:return ()
    if not re.search(r'\bsolution\s*1\b[^.]{0,130}\bsolution\s*2\b',s,re.I) or not re.search(r'\bsolution\s*3\b[^?]{0,80}\bsolution\s*2\b',s,re.I):return ()
    av,ac=float(acid[0])/1000,sci(acid[1]);(v1,c1),(v2,c2),(v3,c3)=[(float(v)/1000,sci(c)) for v,c in bases]
    if min(av,ac,v1,c1,v2,c2,v3,c3,water)<=0:return ()
    total=av+v1+v2; ph2=acid_ph(av*ac/total,sci(ka),na=(v1*c1+v2*c2)/total)
    ph3=acid_ph(0.,sci(ka),na=v3*c3/(v3+water/1000))
    return match_numeric(choices,ph3-ph2,'sequential_monoprotic_buffer_charge_balance',('conserve analytical acid and strong-base cation moles','separate independent control solution','solve electroneutrality with Ka and Kw at standard aqueous temperature'),rtol=.002)


def cassie_pair(s,choices):
    if not (re.search(r'\bcontact angles?\b',s,re.I) and re.search(r'\bsmooth\b',s,re.I) and re.search(r'\brough\b',s,re.I) and re.search(r'\bwater and oil\b',s,re.I) and re.search(r'\bair\b',s,re.I)):return ()
    ang=one(rf'\bcontact angles?\b[^.!?]{{0,70}}?({N})\s*°\s+and\s+({N})\s*°\s+for\s+water and oil respectively',s)
    frac=one(rf'({N})\s*%\s+(?:coating|solid)\s+and\s+({N})\s*%\s+air',s)
    if ang is None or frac is None:return ()
    a,b=map(float,ang);f,g=map(float,frac)
    if not (0<a<180 and 0<b<180 and f>=0 and g>=0 and abs(f+g-100)<1e-7):return ()
    phi=f/100
    out=tuple(math.degrees(math.acos(phi*(math.cos(math.radians(t))+1)-1)) for t in (a,b))
    hits=[]
    for i,c in enumerate(choices):
        m=re.fullmatch(rf'\s*water\s*=\s*({N})\s*°\s*,\s*oil\s*=\s*({N})\s*°\s*',text(c),re.I)
        if m and all(abs(float(x)-y)<=.6 for x,y in zip(m.groups(),out)):hits.append(i)
    return _single(hits,'cassie_baxter_composite_contact_angles',f'{out[0]:.6g} deg water, {out[1]:.6g} deg oil',('same probe liquids and intrinsic smooth angles','cos(theta*)=f_s(cos(theta)+1)-1','explicit solid and air area fractions'))


def recessive_equilibrium(s,choices):
    if not (re.search(r'\bdeleterious recessive allele\b',s,re.I) and re.search(r'\bno back mutation\b',s,re.I) and re.search(r'\bfavored allele\b',s,re.I) and re.search(r'\bequilibrium frequency\b',s,re.I) and re.search(r'\bfitness\b',s,re.I)):return ()
    # Mathematical diploid population model only. No intervention or real risk estimation.
    if re.search(r'\b(?:virus|viral|pathogen|infect|virulence|resistance|toxin|engineer|edit|intervention)\w*\b',s,re.I):return ()
    sel=n(rf'\bselection coefficient(?:\s*\(s\))?\s+(?:of|=|is)\s*({N})',s)
    mut=n(rf'\bmutation rate(?:\s*\([^)]+\))?\s+(?:of|=|is)\s*({N})',s)
    if sel is None or mut is None or not 0<mut<sel<=1:return ()
    p=1-math.sqrt(mut/sel);hits=[]
    for i,c in enumerate(choices):
        m=re.fullmatch(rf'\s*({N})\s*,\s*({N})\s*,\s*({N})\s*',text(c))
        if m and abs(float(m[1])-1)<1e-9 and abs(float(m[2])-1)<1e-9 and abs(float(m[3])-p)<=.005:hits.append(i)
    return _single(hits,'recessive_mutation_selection_balance',f'1, 1, {p:.12g}',('complete recessivity implies equal homozygote/heterozygote fitness','unidirectional mutation-selection equilibrium q=sqrt(mu/s)','favored allele p=1-q'))


def find_equilibrium_relations(question,choices):
    s=' '.join(text(question).split());out=[]
    for f in (dilute_acid,buffer_comparison,cassie_pair,recessive_equilibrium):
        try:out.extend(f(s,choices))
        except (ValueError,SyntaxError,ArithmeticError,TypeError,IndexError):pass
    return tuple(out)
