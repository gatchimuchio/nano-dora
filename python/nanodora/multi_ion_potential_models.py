# SPDX-License-Identifier: Apache-2.0
"""Abstract monovalent membrane potential and initial electrochemical directions."""
import math
import re
from .bulk_observation_support import sections,result,request_unit,reader
from .finite_science_units import quantity
from .chemical_model_input import CONC,VOLTAGE,TEMPERATURE,R_GAS,FARADAY
from .quantity_laws import _DIMLESS
from .quantum_linear import _single

_NAME=r'[A-Za-z][A-Za-z0-9_]{0,10}'


def _goldman(q):
    p=sections(q,('ideal monovalent goldman membrane model','goldman hodgkin katz membrane model','constant field monovalent membrane model'),
               ('temperature','ions'))
    if not p:return None
    f,ask=p;t=quantity(f['temperature'],TEMPERATURE)
    if not t or t[0]<=0:return None
    ions={}
    for raw in f['ions'].split(';'):
        m=re.fullmatch(rf'\s*({_NAME})\s*\(\s*charge\s*=\s*([+-]?1)\s*,\s*inside\s*=\s*(.+?)\s*,\s*outside\s*=\s*(.+?)\s*,\s*relative permeability\s*=\s*(.+?)\s*\)\s*',raw,re.I)
        if not m or m[1] in ions:return None
        i,o,k=quantity(m[3],CONC),quantity(m[4],CONC),quantity(m[5],_DIMLESS)
        if not i or not o or not k or min(i[0],o[0])<=0 or k[0]<0:return None
        ions[m[1]]=(int(m[2]),i[0],o[0],k[0])
        if len(ions)>16:return None
    if len(ions)<2:return None
    numerator=math.fsum(k*(o if z>0 else i) for z,i,o,k in ions.values())
    denominator=math.fsum(k*(i if z>0 else o) for z,i,o,k in ions.values())
    if min(numerator,denominator)<=0:return None
    label,u=request_unit(ask)
    if label.casefold() in ('inside-relative-to-outside membrane potential','inside relative to outside membrane potential','membrane potential'):
        v=R_GAS*t[0]/FARADAY*math.log(numerator/denominator);dim=VOLTAGE;si='V';law='monovalent_constant_field_membrane_voltage'
    elif label.casefold()=='weighted concentration ratio':
        v=numerator/denominator;dim=_DIMLESS;si='1';law='monovalent_constant_field_concentration_ratio'
    else:return None
    return result(law,v,dim,si,(f'temperature={t[0]}; monovalent ion observations={ions}',f'weighted outside for cations/inside for anions={numerator}; opposite={denominator}','constant field, ideal independent monovalent diffusion, zero net electric current'),u)


def _direction(q,cs):
    # Driving-force sign relative to the equilibrium potential is exact for
    # passive individual ion movement, not an assumption on channel rates.
    q=' '.join(q.strip().rstrip('?.').split())
    p=re.fullmatch(r'(?:for|in) an? (?:ideal )?passive ion channel model[,:] (?:the )?ion is (?:a )?(cation|anion)[.;] (?:the )?inside-relative-to-outside membrane potential is (higher than|lower than|equal to) (?:the )?(?:ion\x27s )?equilibrium potential[.;] (?:what is the initial net direction of ion movement|which way does the ion move initially)',q,re.I)
    if not p:return ()
    sign={'higher than':1,'lower than':-1,'equal to':0}[p[2].lower()]*(1 if p[1].lower()=='cation' else -1)
    k='outward' if sign>0 else 'inward' if sign<0 else 'none'
    cases={'outward':{'outward','outside','out of the cell','from inside to outside','inside to outside'},
           'inward':{'inward','inside','into the cell','from outside to inside','outside to inside'},
           'none':{'no net flow','no net movement','no net ion movement','neither direction'}}[k]
    return _single([i for i,c in enumerate(cs) if c.strip().rstrip('.').casefold() in cases],
                   'passive_ion_electrochemical_force_direction',k,(f'ion charge type={p[1]}; Vm relative to Eion={p[2]}',
                   'inside minus outside electrochemical driving energy=zF(Vm-Eion); passive net movement lowers electrochemical potential'))


def find_multi_ion_potential_models(question,choices):
    if not isinstance(question,str) or len(question)>3000:return ()
    a=reader(question,choices,(_goldman,));b=_direction(question,choices)
    return a or b if not a or not b else ()
