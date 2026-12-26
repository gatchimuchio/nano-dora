# SPDX-License-Identifier: Apache-2.0
"""One-site mutually exclusive binding and competition, with mass balance.

All ligand activities are treated as ideal concentrations; no independent
site cooperativity, receptor signaling or real molecular identity inferred.
"""
import math
import re
from .bulk_observation_support import sections,request_unit,result,reader
from .finite_science_units import quantity
from .chemical_model_input import CONC
from .quantity_laws import _DIMLESS
from .quantum_linear import _single

_NAME=r'[A-Za-z][A-Za-z0-9]{0,10}'


def _molar(s):
    v=quantity(s,CONC)
    return v[0]/1000 if v and v[0]>=0 else None


def _binding(q):
    p=sections(q,('single-site competitive binding model','mutually exclusive ligand binding model','competitive receptor binding model'),('ligands',),('total receptor concentration',))
    if not p:return None
    fields,ask=p;lig={};mode=None
    for text in fields['ligands'].split(';'):
        m=re.fullmatch(r'\s*('+_NAME+r')\s*\(\s*(free|total) concentration\s*=\s*(.+?)\s*,\s*(?:Kd|dissociation constant)\s*=\s*(.+?)\s*\)\s*',text,re.I)
        if not m or m[1] in lig:return None
        name,k,cr,kd=m.groups();k=k.casefold();c=_molar(cr);d=_molar(kd)
        if c is None or d is None or d<=0 or mode is not None and k!=mode:return None
        mode=k;lig[name]=(c,d)
    if not 2<=len(lig)<=20:return None
    rt=_molar(fields['total receptor concentration']) if 'total receptor concentration' in fields else None
    if 'total receptor concentration' in fields and (rt is None or rt<=0):return None
    if mode=='total':
        if rt is None:return None
        # R_free + sum(R_free * L_total/(Kd+R_free)) = R_total.
        lo,hi=0.,rt
        for _ in range(360):
            r=(lo+hi)/2
            if r==lo or r==hi:break
            val=r+math.fsum(r*c/(d+r) for c,d in lig.values())
            if val>rt:hi=r
            else:lo=r
        r=(lo+hi)/2
        bound={k:r*c/(d+r) for k,(c,d) in lig.items()}
        free={k:max(0.,c-bound[k]) for k,(c,d) in lig.items()}
        fractions={k:v/rt for k,v in bound.items()};unoccupied=r/rt
        if not math.isclose(r+sum(bound.values()),rt,rel_tol=1e-10,abs_tol=1e-15*rt):return None
    else:
        free={k:c for k,(c,d) in lig.items()};w={k:c/d for k,(c,d) in lig.items()}
        den=1+math.fsum(w.values());unoccupied=1/den;fractions={k:v/den for k,v in w.items()}
        bound={k:v*rt for k,v in fractions.items()} if rt is not None else {}
    if abs(unoccupied+math.fsum(fractions.values())-1)>1e-10:return None
    label,display=request_unit(ask);t=(f'mode={mode}; supplied ligand concentrations and Kd in M={lig}; receptor total={rt}',f'free ligand={free}; bound={bound}; receptor occupancy fractions={fractions}; unoccupied={unoccupied}','mutually exclusive receptor conservation and ligand mass balance')
    if label is None:return None
    k=label.casefold()
    if k in ('unoccupied fraction','free receptor fraction','fraction of unoccupied receptors','total occupancy','fraction of occupied receptors'):
        v=1-unoccupied if k in ('total occupancy','fraction of occupied receptors') else unoccupied
        return result('competitive_single_site_receptor_fraction',v,_DIMLESS,'1',t,display)
    if k=='free receptor concentration' and rt is not None:return result('competitive_single_site_free_receptor',1000*rt*unoccupied,CONC,'mol/m^3',t,display)
    m=re.fullmatch(r'(fraction of receptors bound to|occupancy by|bound concentration of|free concentration of) ('+_NAME+')',label,re.I)
    if m and m[2] in lig:
        role,species=m.groups();role=role.lower()
        if role in ('fraction of receptors bound to','occupancy by'):return result('competitive_single_site_ligand_fraction',fractions[species],_DIMLESS,'1',t,display)
        if role=='free concentration of':return result('competitive_single_site_free_ligand',1000*free[species],CONC,'mol/m^3',t,display)
        if species in bound:return result('competitive_single_site_bound_ligand',1000*bound[species],CONC,'mol/m^3',t,display)
    m=re.fullmatch(r'(?:occupancy ratio|ratio of bound receptors) (?:of )?('+_NAME+') to ('+_NAME+')',label,re.I)
    if m and m[1] in fractions and m[2] in fractions and fractions[m[2]]>0:return result('competitive_single_site_occupancy_ratio',fractions[m[1]]/fractions[m[2]],_DIMLESS,'1',t,display)
    return None


def _qual(q,cs):
    q=' '.join(q.strip().rstrip('?.').split())
    p=re.fullmatch(rf'(?:two ligands|ligands) ({_NAME}) and ({_NAME}) compete for (?:the )?same single binding site (?:on a receptor|on the receptor|of a receptor)[.;]\s*(?:at equilibrium, )?(?:if|when) (?:the )?(?:free concentration|dissociation constant) of (?:ligand )?({_NAME}) (increases|decreases) while all other free concentrations and binding constants remain fixed, what happens to (?:the )?(?:fraction of receptors bound to|occupancy by) (?:ligand )?({_NAME})',q,re.I)
    if not p:return ()
    a,b,s,d,target=p.groups();
    if a==b or s not in (a,b) or target not in (a,b):return ()
    is_k='dissociation constant of' in q.lower();own=s==target
    sign=(1 if d.lower()=='increases' else -1)*(1 if own else -1)*(-1 if is_k else 1)
    k='increases' if sign>0 else 'decreases'
    aliases={k,'rises' if sign>0 else 'falls','higher' if sign>0 else 'lower'}
    return _single([i for i,c in enumerate(cs) if c.strip().rstrip('.').casefold() in aliases],'competitive_receptor_occupancy_monotonicity',k,(f'ligands={a},{b}; altered {s}: {d}; target={target}','theta_i = ([L_i]/Kd_i)/(1+sum_j [L_j]/Kd_j) for positive free ligands; own and competitor derivatives have opposite signs'))


def find_competitive_binding_models(question,choices):
    if not isinstance(question,str) or len(question)>3000:return ()
    a=reader(question,choices,(_binding,));b=_qual(question,choices)
    return a or b if not a or not b else ()
