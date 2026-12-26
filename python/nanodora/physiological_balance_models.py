# SPDX-License-Identifier: Apache-2.0
"""Abstract physiological flow conservation and compartment mass balances.

Educational algebra with complete labelled observations; no patient data,
assessment, normative thresholds, treatment or intervention is inferred.
"""
import math
from .chemical_model_input import role,read_state,checked_value,close_columns,reader,CONC,INV_TIME
from .quantity_laws import _DIMLESS
from .finite_science_units import match

VOL=(0,3,0,0,0,0);FLOW=(0,3,-1,0,0,0);AMOUNTRATE=(0,0,-1,0,1,0)
MASSCONC=(1,-3,0,0,0,0);MASSRATE=(1,0,-1,0,0,0)
_FRACTION=lambda x:0<=x<=1
_NONNEG=lambda x:x>=0
_POS=lambda x:x>0

def _div(a,b):return a/b if b else None


def _solve(q,headers,roles,limits,forms,law,trace):
    p=read_state(q,headers,roles,roles)
    if p is None:return None
    s,target,spec,display=p
    if target in s:return None
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value(law+'_'+target,v[target],target,spec,display,s,trace,'conservation-closed role state='+str(tuple(sorted(v.items()))))


def _fick(q,dim,rate,si,rate_si):
    # Consumption is positive for arterial -> venous removal. No presumed
    # normal concentration, clinical units conversion or empirical coefficient.
    roles={
        'flow':role(FLOW,'m^3/s','blood flow','flow rate','cardiac output','perfusion flow'),
        'a':role(dim,si,'arterial oxygen concentration','arterial concentration','inlet concentration'),
        'v':role(dim,si,'venous oxygen concentration','venous concentration','outlet concentration'),
        'u':role(rate,rate_si,'oxygen consumption rate','oxygen uptake rate','solute uptake rate','net uptake rate','uptake rate'),
        'd':role(dim,si,'arteriovenous concentration difference','inlet outlet concentration difference','concentration difference'),
        'e':role(_DIMLESS,'1','oxygen extraction fraction','extraction fraction','extraction ratio'),
    }
    headers=('steady-state fick principle model','steady-state fick oxygen balance','fick principle model','fick principle at steady state','steady-state tissue uptake model','steady-state organ uptake model')
    limits={k:_NONNEG for k in roles};limits.update(flow=_POS,e=_FRACTION)
    forms=(('d',('a','v'),lambda a,v:a-v),('a',('d','v'),lambda d,v:d+v),('v',('a','d'),lambda a,d:a-d),
           ('u',('flow','d'),lambda f,d:f*d),('flow',('u','d'),_div),('d',('u','flow'),_div),
           ('e',('d','a'),_div),('d',('e','a'),lambda e,a:e*a),('a',('d','e'),_div))
    return _solve(q,headers,roles,limits,forms,'steady_fick_balance','uptake=flow*(inlet concentration-outlet concentration); extraction=(inlet-outlet)/inlet')


def _renal(q,dim,rdim,si,rsi):
    roles={
     'p':role(dim,si,'plasma solute concentration','plasma concentration'),
     'u':role(dim,si,'urine solute concentration','urine concentration'),
     'v':role(FLOW,'m^3/s','urine flow rate','urine flow'),
     'c':role(FLOW,'m^3/s','renal clearance','solute clearance','clearance'),
     'g':role(FLOW,'m^3/s','glomerular filtration rate','filtration flow rate','filtration rate'),
     'f':role(rdim,rsi,'filtered solute load','filtered load','filtration load'),
     's':role(rdim,rsi,'secretion rate','secreted solute rate','tubular secretion rate'),
     'r':role(rdim,rsi,'reabsorption rate','reabsorbed solute rate','tubular reabsorption rate'),
     'e':role(rdim,rsi,'excreted solute rate','excretion rate','solute excretion rate'),
     'fe':role(_DIMLESS,'1','fractional excretion','excreted fraction of filtered load'),
    }
    headers=('steady-state renal solute balance','renal clearance balance model','renal clearance model','renal solute balance model','freely filtered solute balance model')
    limits={k:_NONNEG for k in roles}
    forms=(('e',('u','v'),lambda u,v:u*v),('u',('e','v'),_div),('v',('e','u'),_div),
           ('e',('p','c'),lambda p,c:p*c),('p',('e','c'),_div),('c',('e','p'),_div),
           ('f',('p','g'),lambda p,g:p*g),('p',('f','g'),_div),('g',('f','p'),_div),
           ('e',('f','s','r'),lambda f,s,r:f+s-r),('f',('e','s','r'),lambda e,s,r:e-s+r),
           ('s',('e','f','r'),lambda e,f,r:e-f+r),('r',('f','s','e'),lambda f,s,e:f+s-e),
           ('fe',('e','f'),_div),('e',('fe','f'),lambda fe,f:fe*f),('f',('e','fe'),_div),
           ('fe',('c','g'),_div),('c',('fe','g'),lambda fe,g:fe*g),('g',('c','fe'),_div))
    if 'freely filtered' not in q.casefold():
        # Renal clearance alone does not imply freely filtered solute.
        observations=read_state(q,headers,roles,roles)
        if observations is None:return None
        state,target,_,_=observations
        if (set(state)|{target})&{'g','f','s','r','fe'}:return None
    return _solve(q,headers,roles,limits,forms,'renal_mass_balance','freely filtered solute: filtered=p*GFR; excreted=U*V=p*clearance=filtered+secreted-reabsorbed; fractional excretion=excreted/filtered')


def _ventilation(q):
    roles={
      't':role(VOL,'m^3','tidal volume','volume per breath'),
      'd':role(VOL,'m^3','dead space volume','dead-space volume','anatomical dead space per breath'),
      'f':role(INV_TIME,'1/s','breathing frequency','breathing rate','respiratory frequency','respiratory rate'),
      'm':role(FLOW,'m^3/s','minute ventilation','total ventilation','total ventilation flow'),
      'a':role(FLOW,'m^3/s','alveolar ventilation','alveolar ventilation flow'),
      'dv':role(FLOW,'m^3/s','dead space ventilation','dead-space ventilation'),
      'df':role(_DIMLESS,'1','dead space fraction','dead-space fraction'),
      'av':role(VOL,'m^3','alveolar volume per breath','effective ventilation per breath'),
    }
    limits={k:_NONNEG for k in roles};limits.update(f=_POS,df=_FRACTION)
    forms=(('av',('t','d'),lambda t,d:t-d),('t',('av','d'),lambda a,d:a+d),('d',('t','av'),lambda t,a:t-a),
           ('m',('t','f'),lambda t,f:t*f),('t',('m','f'),_div),('f',('m','t'),_div),
           ('a',('av','f'),lambda a,f:a*f),('av',('a','f'),_div),('f',('a','av'),_div),
           ('dv',('d','f'),lambda d,f:d*f),('d',('dv','f'),_div),('f',('dv','d'),_div),
           ('a',('m','dv'),lambda m,d:m-d),('m',('a','dv'),lambda a,d:a+d),('dv',('m','a'),lambda m,a:m-a),
           ('df',('d','t'),_div),('d',('df','t'),lambda f,t:f*t),('t',('d','df'),_div))
    return _solve(q,('steady breathing ventilation model','ideal breathing ventilation model','respiratory ventilation model','alveolar ventilation model','breath volume balance model'),roles,limits,forms,'breath_volume_balance','tidal = alveolar volume + nonexchanging dead-space volume; ventilation = per-breath volume * frequency')


def _cardiac(q):
    roles={
      'edv':role(VOL,'m^3','end diastolic volume','end-diastolic volume'),
      'esv':role(VOL,'m^3','end systolic volume','end-systolic volume'),
      'sv':role(VOL,'m^3','stroke volume','volume ejected per beat'),
      'f':role(INV_TIME,'1/s','heart rate','beat frequency','cardiac frequency'),
      'q':role(FLOW,'m^3/s','cardiac output','cardiac flow'),
      'ef':role(_DIMLESS,'1','ejection fraction'),
    }
    limits={k:_NONNEG for k in roles};limits.update(f=_POS,ef=_FRACTION)
    forms=(('sv',('edv','esv'),lambda ed,es:ed-es),('edv',('sv','esv'),lambda s,e:s+e),('esv',('edv','sv'),lambda e,s:e-s),
           ('q',('sv','f'),lambda s,f:s*f),('sv',('q','f'),_div),('f',('q','sv'),_div),
           ('ef',('sv','edv'),_div),('sv',('ef','edv'),lambda f,e:f*e),('edv',('sv','ef'),_div))
    return _solve(q,('ideal cardiac flow model','cardiac volume balance model','cardiac output model','ventricular ejection model'),roles,limits,forms,'cardiac_volume_balance','stroke volume=EDV-ESV; cardiac output=stroke volume*beat frequency; ejection fraction=stroke volume/EDV')


def find_physiological_balance_models(question,choices):
    observers=(lambda q:_fick(q,CONC,AMOUNTRATE,'mol/m^3','mol/s'),
        lambda q:_fick(q,MASSCONC,MASSRATE,'kg/m^3','kg/s'),
        lambda q:_renal(q,CONC,AMOUNTRATE,'mol/m^3','mol/s'),
        lambda q:_renal(q,MASSCONC,MASSRATE,'kg/m^3','kg/s'),_ventilation,_cardiac)
    try:
        # Amount- and mass-based balance models have identical flow-only
        # subproblems. Exact identical proof values are not ambiguity.
        vals=[]
        for f in observers:
            v=f(question)
            if v is not None and v not in vals:vals.append(v)
        return match(vals[0],choices) if len(vals)==1 else ()
    except (ArithmeticError,ValueError,TypeError):return ()
