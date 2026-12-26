# SPDX-License-Identifier: Apache-2.0
"""Explicit energetic coupling, Hill binding and metabolic equivalent balances."""
import math
from .chemical_model_input import role,read_state,checked_value,close_columns,reader,CONC,VOLTAGE,TEMPERATURE,MOL_ENERGY,R_GAS,FARADAY
from .quantity_laws import _DIMLESS

_POS=lambda x:x>0
_NONNEG=lambda x:x>=0
_FRACTION=lambda x:0<=x<=1
_ANY=math.isfinite


def _close(q,headers,roles,limits,forms,law,trace):
    p=read_state(q,headers,roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value(law+'_'+target,v[target],target,spec,display,s,trace,'derived state='+str(tuple(sorted(v.items()))))


def _hill(q):
    roles={'l':role(CONC,'mol/m^3','free ligand concentration','ligand concentration','substrate concentration'),
      'k':role(CONC,'mol/m^3','half saturation concentration','half-saturation concentration','half occupancy concentration','K half'),
      'n':role(_DIMLESS,'1','hill coefficient','hill exponent'),
      'f':role(_DIMLESS,'1','fractional occupancy','fractional saturation','fraction of occupied sites','fraction of maximum rate')}
    def forward(l,k,n):
        if l==0:return 0.
        a=n*(math.log(l)-math.log(k))
        return 1/(1+math.exp(-a)) if a>=0 else math.exp(a)/(1+math.exp(a))
    def inverse(f,k,n):return k*math.exp((math.log(f)-math.log1p(-f))/n) if 0<f<1 else (0. if f==0 else None)
    def invk(l,f,n):return l*math.exp((math.log1p(-f)-math.log(f))/n) if l>0 and 0<f<1 else None
    def invn(l,k,f):return (math.log(f)-math.log1p(-f))/(math.log(l)-math.log(k)) if l>0 and l!=k and 0<f<1 else None
    return _close(q,('hill binding model','hill occupancy model','cooperative binding hill model','hill saturation model'),roles,
       {'l':_NONNEG,'k':_POS,'n':_POS,'f':_FRACTION},(('f',('l','k','n'),forward),('l',('f','k','n'),inverse),('k',('l','f','n'),invk),('n',('l','k','f'),invn)),
       'hill_empirical_binding','fractional occupancy = L^n/(Khalf^n+L^n); empirical model, not number of sites')


def _coupled(q):
    roles={'u':role(MOL_ENERGY,'J/mol','uphill reaction free energy','target reaction free energy','endergonic reaction free energy'),
      'd':role(MOL_ENERGY,'J/mol','driving reaction free energy','downhill reaction free energy','exergonic reaction free energy'),
      'n':role(_DIMLESS,'1','number of driving reactions per target','driving reaction multiplicity','driving reaction count'),
      'g':role(MOL_ENERGY,'J/mol','net coupled free energy','coupled reaction free energy','net free energy'),
      'min':role(_DIMLESS,'1','minimum number of driving reactions for negative free energy','minimum driving reaction count for negative free energy','minimum driving reaction count')}
    p=read_state(q,('ideal coupled reaction model','coupled free-energy reaction model','biochemical free-energy coupling model','coupled reaction energetics model'),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s or 'min' in s:return None
    lim={'u':_POS,'d':lambda x:x<0,'n':lambda x:0<=x<=1e8 and float(x).is_integer(),'g':_ANY}
    forms=(('g',('u','d','n'),lambda u,d,n:u+d*n),('u',('g','d','n'),lambda g,d,n:g-d*n),
           ('d',('g','u','n'),lambda g,u,n:(g-u)/n if n else None),('n',('g','u','d'),lambda g,u,d:float(round((g-u)/d)) if math.isclose((g-u)/d,round((g-u)/d),rel_tol=1e-10,abs_tol=1e-10) else None))
    v=close_columns(s,lim,forms)
    if not v:return None
    if target=='min':
        if not {'u','d'}<=v.keys() or 'n' in s or 'g' in s:return None
        ratio=v['u']/-v['d']
        # Treat near-integer SI-conversion error as equality; strict
        # negative driving requires the next integer above that boundary.
        floor=round(ratio) if math.isclose(ratio,round(ratio),rel_tol=1e-12,abs_tol=1e-12) else math.floor(ratio)
        n=floor+1
        if n<1 or n>1e8 or not ratio-n<0:return None
        out=n
    elif target in v:out=v[target]
    else:return None
    return checked_value('coupled_biochemical_free_energy_'+target,out,target,spec,display,s,'net ΔG=uphill ΔG+n*driving ΔG; strict negative for thermodynamic favorability','derived state='+str(tuple(sorted(v.items()))))


def _gradient(q):
    roles={'source':role(CONC,'mol/m^3','source concentration','initial side concentration','outside concentration'),
      'dest':role(CONC,'mol/m^3','destination concentration','final side concentration','inside concentration'),
      'sp':role(VOLTAGE,'V','source electrical potential','outside electrical potential'),
      'dp':role(VOLTAGE,'V','destination electrical potential','inside electrical potential'),
      'dv':role(VOLTAGE,'V','destination minus source potential','inside relative to outside potential','membrane potential'),
      'z':role(_DIMLESS,'1','charge number','ion charge number','solute charge number'),
      't':role(TEMPERATURE,'K','temperature','absolute temperature'),
      'chem':role(MOL_ENERGY,'J/mol','chemical free energy change','chemical contribution'),
      'elec':role(MOL_ENERGY,'J/mol','electrical free energy change','electrical contribution'),
      'tot':role(MOL_ENERGY,'J/mol','electrochemical free energy change','net transport free energy','transport free energy')}
    forms=(('dv',('dp','sp'),lambda d,s:d-s),('dp',('dv','sp'),lambda d,s:d+s),('sp',('dp','dv'),lambda d,v:d-v),
       ('chem',('source','dest','t'),lambda s,d,t:R_GAS*t*(math.log(d)-math.log(s))),
       ('dest',('source','chem','t'),lambda s,c,t:s*math.exp(c/(R_GAS*t))),
       ('source',('dest','chem','t'),lambda d,c,t:d*math.exp(-c/(R_GAS*t))),
       ('elec',('z','dv'),lambda z,v:z*FARADAY*v),('dv',('z','elec'),lambda z,e:e/(z*FARADAY) if z else None),
       ('tot',('chem','elec'),lambda c,e:c+e),('chem',('tot','elec'),lambda t,e:t-e),('elec',('tot','chem'),lambda t,c:t-c))
    limits={k:_ANY for k in roles};limits.update(source=_POS,dest=_POS,t=_POS,z=lambda x:float(x).is_integer() and -12<=x<=12)
    return _close(q,('ideal electrochemical transport model','electrochemical gradient work model','ideal transmembrane solute transfer model','electrochemical free-energy transport model'),roles,limits,forms,'ideal_electrochemical_transport','source to destination: ΔG=RT ln(c_destination/c_source)+zF(psi_destination-psi_source); ideal dilute activities; no kinetics inferred')


def _yield(q):
    roles={'atp':role(_DIMLESS,'1','direct atp yield per substrate','substrate level atp yield','direct atp equivalents'),
      'n':role(_DIMLESS,'1','nadh yield per substrate','nadh equivalents per substrate'),
      'f':role(_DIMLESS,'1','fadh2 yield per substrate','fadh2 equivalents per substrate'),
      'pn':role(_DIMLESS,'1','atp yield per nadh','nadh atp equivalents'),
      'pf':role(_DIMLESS,'1','atp yield per fadh2','fadh2 atp equivalents'),
      'n_yield':role(_DIMLESS,'1','nadh derived atp yield'),
      'f_yield':role(_DIMLESS,'1','fadh2 derived atp yield'),
      'oxid':role(_DIMLESS,'1','oxidative atp yield','atp yield from reducing equivalents'),
      'loss':role(_DIMLESS,'1','atp equivalents consumed per substrate','atp investment per substrate','atp cost per substrate'),
      'net':role(_DIMLESS,'1','net atp yield per substrate','net atp yield','net atp equivalents per substrate')}
    limits={k:_NONNEG for k in roles};limits['net']=_ANY
    forms=(('n_yield',('n','pn'),lambda n,p:n*p),('f_yield',('f','pf'),lambda f,p:f*p),
      ('oxid',('n_yield','f_yield'),lambda n,f:n+f),('net',('atp','oxid','loss'),lambda a,o,c:a+o-c),
      ('loss',('atp','oxid','net'),lambda a,o,n:a+o-n),('atp',('net','oxid','loss'),lambda n,o,c:n-o+c),
      ('oxid',('net','atp','loss'),lambda n,a,c:n-a+c))
    return _close(q,('explicit metabolic atp accounting model','metabolic atp-equivalent yield model','ideal atp-equivalent accounting model','atp equivalent balance model'),roles,limits,forms,'metabolic_atp_equivalent_balance','ATP equivalents = direct ATP + NADH*explicit yield + FADH2*explicit yield - explicit costs; no empirical biochemical yield assumed')


def find_metabolic_energy_models(question,choices):return reader(question,choices,(_hill,_coupled,_gradient,_yield))
