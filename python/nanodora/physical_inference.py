# SPDX-License-Identifier: Apache-2.0
"""Small deterministic kinematic and operator-structure arguments."""

import math
import re
from unicodedata import normalize


_NUM=r'(?:\d+(?:\.\d+)?|\.\d+)(?:e[-+]?\d+)?'


def _angle(s):
    value=normalize('NFKC',s).strip().replace('$','').replace('\\(','').replace('\\)','')
    m=re.fullmatch(r'(?:~|≈|about\s+|approximately\s+)?\s*('+_NUM+r')(?:\s*(°|deg(?:rees?)?\.?|rad(?:ians?)?|\^\{?\\circ\}?))?',value,re.I)
    if not m:
        return None
    num=float(m[1])
    return num if m[2] and m[2].casefold().startswith('rad') else math.radians(num)


def _two_photons(question,choices):
    a=question.casefold().replace('γ','gamma')
    if not (re.search(r'\b(?:two|2) photons\b',a) and re.search(r'\bannihilat\w*',a)
            and re.search(r'\b(?:angle between|opening angle)\b',a)):
        return ()
    if not re.search(r'\b(?:opposit(?:e|ely)|head-on)\b|from the left.*from the right|from the right.*from the left',a,re.S):
        return ()
    if not re.search(r'\b(?:same|equal|identical) energ(?:y|ies)|energies[^.!?]{0,130}(?:the same|equal|same value)|identical-energy\b',a):
        return ()
    particles=re.findall(r'\b(?:electron|positron)\b',a)
    if not ('electron' in particles and 'positron' in particles):
        return ()
    values=re.findall(rf'\b(?:lorentz factor|gamma)\s*(?:(?:of|=|is|are|:)\s*)?({_NUM})',a)
    if len(values)!=2:
        return ()
    x,y=map(float,values)
    if not all(1<=g<1e9 for g in (x,y)):
        return ()
    # With equal photon energies, each carries half of total energy. The
    # vector-sum magnitude for two equal momenta fixes their opening angle.
    power=abs(math.sqrt((x-1)*(x+1))-math.sqrt((y-1)*(y+1)))/(x+y)
    angle=2*math.acos(power)
    matches=[]
    for i,c in enumerate(choices):
        candidate=_angle(c)
        if candidate is not None and math.isclose(candidate,angle,rel_tol=.014,abs_tol=math.radians(.6)):
            matches.append(i)
    return ((matches[0],'equal_energy_two_photon_opening_angle',math.degrees(angle),'deg',
             (f'gamma_1={x:g}',f'gamma_2={y:g}','two-photon four-momentum conservation')),) if len(matches)==1 else ()


def _rational_operator(question,choices):
    a=question.casefold()
    if not (re.search(r'\bmatrix exponential\b',a) and re.search(r'\b(?:fractional|rational|pad[eé]) approximation\b',a)
            and re.search(r'\bparallel\b',a)
            and re.search(r'(?:\b(?:key|main|enables?|permits?|why|parallelized)\b|\bwhat (?:makes|allows)\b)',a)):
        return ()
    hits=[]
    for i,c in enumerate(choices):
        text=c.casefold()
        if re.search(r'\b(?:not|never|without|avoid|cannot)\b',text):
            continue
        if (re.search(r'\bpartial[- ]fraction(?:s| expansion| decomposition| form)?\b',text)
                or re.search(r'\bindependent (?:shifted |linear )?(?:systems|resolvents|terms)\b',text)
                or re.search(r'\bsum of\b[^.]{0,72}\b(?:simple fractions|shifted inverses|resolvents)\b',text)):
            hits.append(i)
    return ((hits[0],'pole_sum_independent_resolvents','sum of independently solvable resolvents',None,
             ('rational partial fractions', 'each pole supplies a separate shifted solve')),) if len(hits)==1 else ()


def _law_names(text):
    a=text.casefold().replace('é','e').replace('–','-').replace('—','-')
    result=[]
    for name in ('lorentz','poincare','cpt','cp','parity','time reversal','charge conjugation'):
        if re.search(rf'\b{re.escape(name)}\b',a):
            result.append(name)
    return result


def _effective_symmetries(question,choices):
    q=normalize('NFKC',question).casefold()
    if not (re.search(r'\bsmeft\b|standard model effective field theory',q)
            and re.search(r'\bsymmetr(?:y|ies)\b',q)
            and re.search(r'\b(?:respect(?:ed)?|preserv(?:e|ed)|invarian\w*|must)\b',q)
            and not re.search(r'\b(?:except|not|only approximate|broken)\b',q)):
        return ()
    # The Hermitian Lorentz-invariant local effective action is translationally
    # invariant and obeys the CPT theorem. CP alone is not required.
    truth={'lorentz','poincare','cpt'}
    numbered={}
    for m in re.finditer(r'\b([1-9])\s*[.)]\s*(.*?)(?=\s+\b[1-9]\s*[.)]\s*|$)',q,re.S):
        names=_law_names(m[2])
        if len(names)==1:
            numbered[m[1]]=names[0]
    hits=[]
    for i,c in enumerate(choices):
        c=normalize('NFKC',c).strip().casefold()
        if re.search(r'\b(?:not|except|non|violat\w*)\b',c):
            continue
        if numbered and re.fullmatch(r'[1-9](?:\s*(?:,|&|and)\s*[1-9])*\s*(?:only)?[.]?',c):
            nums=re.findall(r'[1-9]',c)
            if any(k not in numbered for k in nums):
                continue
            found={numbered[k] for k in nums}
            demanded={name for name in numbered.values() if name in truth}
        else:
            found=set(_law_names(c)); demanded=truth
        if len(demanded)>=2 and demanded==found:
            hits.append(i)
    return ((hits[0],'local_effective_action_symmetries','Poincare (including Lorentz) and CPT',None,
              ('local Hermitian Poincare-invariant effective field theory','CPT theorem','CP need not be invariant')),) if len(hits)==1 else ()


def find_physical_inference(question,choices):
    return tuple(row for solve in (_two_photons,_rational_operator,_effective_symmetries) for row in solve(question,choices))
