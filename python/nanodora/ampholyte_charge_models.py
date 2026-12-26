# SPDX-License-Identifier: Apache-2.0
"""Ideal independent titratable-site charge and isoelectric-point inference.

Only supplied abstract site pKa values enter; no sequence or named molecule
pKa defaults, buffer recipes, or experimental instructions.
"""
import math
import re
from .bulk_observation_support import sections,fractions,request_unit,result,reader
from .quantity_laws import _DIMLESS
from .quantum_linear import _single


def _pka(q):
    p=sections(q,('independent ampholyte titration model','independent acidic and basic sites','ideal titratable site charge model'),
               ('acidic site pka values','basic site pka values'),('ph','permanent charge'))
    if not p:return None
    f,ask=p
    def parse(s):
        if s.strip()=='[]':return ()
        return fractions(s)
    acids,bases=parse(f['acidic site pka values']),parse(f['basic site pka values'])
    if acids is None or bases is None or not acids+bases or len(acids+bases)>48 or any(abs(x)>50 for x in acids+bases):return None
    fixed=fractions(f.get('permanent charge','0'),maxn=1)
    if not fixed:return None
    fixed=fixed[0]
    if fixed.denominator!=1 or abs(fixed)>100:return None
    def frac_protonated(ph,pka):
        x=math.log(10)*(ph-float(pka))
        if x>=0:
            y=math.exp(-x);return y/(1+y)
        return 1/(1+math.exp(x))
    def charge(ph):
        # Acidic deprotonated state=-1, protonated=0; basic protonated
        # state=+1, deprotonated=0.
        return float(fixed)+math.fsum(frac_protonated(ph,x) for x in bases)-math.fsum(frac_protonated(float(x),ph) for x in acids)
    label,u=request_unit(ask);label=label.casefold()
    trace=(f'acidic site pKa values={acids}; basic site pKa values={bases}; permanent charge={fixed}',
           'independent Henderson-Hasselbalch occupancies, acid charge=-(1-f_protonated), base charge=+f_protonated')
    if label in ('isoelectric point','isoelectric ph','pi'):
        if 'ph' in f or fixed+len(bases)<=0 or fixed-len(acids)>=0:return None
        lo,hi=float(min(acids+bases))-30,float(max(acids+bases))+30
        if charge(lo)<=0 or charge(hi)>=0:return None
        for _ in range(180):
            mid=(lo+hi)/2;v=charge(mid)
            if v>0:lo=mid
            elif v<0:hi=mid
            else:lo=hi=mid;break
        v=(lo+hi)/2
        if abs(charge(v))>1e-8:return None
        trace+=('unique finite zero-charge pH from strictly decreasing mean net charge',)
    elif 'ph' in f:
        p=fractions(f['ph'],maxn=1)
        if not p or abs(p[0])>50:return None
        ph=float(p[0])
        if label in ('mean net charge','net charge','average net charge'):v=charge(ph)
        elif label=='mean number of protonated basic sites':v=sum(frac_protonated(ph,x) for x in bases)
        elif label=='mean number of deprotonated acidic sites':v=sum(frac_protonated(float(x),ph) for x in acids)
        else:return None
        trace+=(f'pH={ph}; mean charge={charge(ph)}',)
    else:return None
    # Exact symmetric zero can differ by floating arithmetic noise.
    if abs(v)<1e-13:v=0.
    return result('independent_ampholyte_'+label.replace(' ','_'),v,_DIMLESS,'1',trace,u)


def _direction(question,choices):
    q=' '.join(question.strip().rstrip('?.').casefold().split())
    p=re.fullmatch(r'(?:for|in) an? (?:ordinary |ideal )?ampholyte(?: model)? with monotonically decreasing mean charge[,;] (?:the )?ph is (above|below|equal to) (?:its |the )?isoelectric (?:point|ph)\. (?:what is the sign of its net charge|what is its mean net charge sign|what is the charge sign)',q)
    if not p:return ()
    k={'above':'negative','below':'positive','equal to':'zero'}[p[1]]
    aliases={k,{'positive':'positively charged','negative':'negatively charged','zero':'neutral'}[k],f'{k} net charge'}
    return _single([i for i,c in enumerate(choices) if c.strip().rstrip('.').casefold() in aliases],
         'ampholyte_net_charge_sign_relative_to_pi',k,(f'pH is {p[1]} pI; explicitly monotonically decreasing mean charge; mean charge at pI is zero',))


def find_ampholyte_charge_models(question,choices):
    if not isinstance(question,str) or len(question)>3000:return ()
    a=reader(question,choices,(_pka,));b=_direction(question,choices)
    return a or b if not a or not b else ()
