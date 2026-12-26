# SPDX-License-Identifier: Apache-2.0
"""Abstract stoichiometric state-function linear combinations (Hess law).

Only signed numerical stoichiometric vectors and supplied standard-state
energy differences are used. No reaction synthesis or conditions inferred.
"""
from fractions import Fraction
import re
from .bulk_observation_support import sections,matrix,fractions,request_unit,result,reader
from .finite_science_units import quantity
from .quantity_laws import _DIMLESS
from .chemical_model_input import MOL_ENERGY


def _basis(rows,energies):
    # Row reduction including state-function observations. If a zero
    # stoichiometric row would imply nonzero state-function difference,
    # observations violate closed-cycle conservation and are rejected.
    width=len(rows[0]);m=[list(row)+[e] for row,e in zip(rows,energies)];k=0;piv=[]
    for col in range(width):
        j=next((j for j in range(k,len(m)) if m[j][col]),None)
        if j is None:continue
        m[k],m[j]=m[j],m[k];v=m[k][col];m[k]=[x/v for x in m[k]]
        for j in range(len(m)):
            if j!=k and m[j][col]:
                v=m[j][col];m[j]=[a-v*b for a,b in zip(m[j],m[k])]
        piv.append(col);k+=1
    if any(not any(r[:-1]) and r[-1]!=0 for r in m):return None
    return tuple((piv[i],tuple(row[:-1]),row[-1]) for i,row in enumerate(m[:k]))


def _reaction(q):
    p=sections(q,('abstract hess law vector model','standard state reaction energy balance model','stoichiometric hess law model'),
               ('species','reaction vectors','reaction energies','target vector'),('energy kind',))
    if not p:return None
    f,ask=p;names=tuple(x.strip() for x in f['species'].strip('[]').split(','))
    if not 2<=len(names)<=20 or len(names)!=len(set(names)) or not all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) for x in names):return None
    rows=matrix(f['reaction vectors'],maxn=24,maxm=20);target=fractions(f['target vector'],maxn=20)
    if not rows or not target or len(rows[0])!=len(names) or len(target)!=len(names) or not any(target):return None
    e=[]
    for raw in f['reaction energies'].strip('[]').split(','):
        v=quantity(raw,MOL_ENERGY)
        if not v:return None
        # Decimal SI conversion, then stable rational exact arithmetic.
        e.append(Fraction(str(v[0])))
    if len(e)!=len(rows):return None
    b=_basis(rows,e)
    if b is None:return None
    remaining=list(target);v=Fraction(0)
    for i,row,energy in b:
        z=remaining[i];remaining=[a-z*x for a,x in zip(remaining,row)];v+=z*energy
    if any(remaining):return None
    label,u=request_unit(ask);label=label.casefold()
    if label not in ('target standard reaction energy','target reaction energy','target state-function change','target standard enthalpy change','target standard free energy change'):return None
    kind=f.get('energy kind','unspecified common state function').casefold()
    if kind not in ('enthalpy','gibbs free energy','internal energy','unspecified common state function'):return None
    if label=='target standard enthalpy change' and kind!='enthalpy' or label=='target standard free energy change' and kind!='gibbs free energy':return None
    return result('stoichiometric_state_function_linear_combination',v,MOL_ENERGY,'J/mol',
        (f'abstract species order={names}; signed vectors={rows}; same-standard-state {kind} energies={e}',
         f'row-reduced reaction basis={b}; target={target}; remaining vector={remaining}',
         'sum of reactions by exact vector combination; redundant closed cycles require zero energy sum'),u)


def find_hess_reaction_balance_models(question,choices):
    if not isinstance(question,str) or len(question)>5000:return ()
    return reader(question,choices,(_reaction,))
