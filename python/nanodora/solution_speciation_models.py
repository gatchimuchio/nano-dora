# SPDX-License-Identifier: Apache-2.0
"""Finite mass balances for sequential ligand binding and ionic mixtures.

Binding constants use the 1 M standard state. Free ligand is obtained by a
monotone balance, not by setting it equal to analytical total ligand.
"""
import math
import re
from .chemical_model_input import CONC
from .finite_science_units import quantity
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,request_unit,result,reader


def _numbers(data):
    a=fractions(data,maxn=16)
    if a is None:return None
    b=tuple(float(x) for x in a)
    return b if all(math.isfinite(x) for x in b) else None


def _concentration(raw):
    v=quantity(raw,CONC)
    return v[0]/1000. if v and v[0]>=0 else None


def _distribution(logbeta,l):
    if l<=0:return (1.,)+(0.,)*(len(logbeta)-1)
    x=math.log(l)
    logs=tuple(b+i*x for i,b in enumerate(logbeta));m=max(logs)
    w=tuple(math.exp(t-m) for t in logs);s=math.fsum(w)
    return tuple(t/s for t in w)


def _binding(question):
    p=sections(question,("sequential ligand binding system","metal ligand speciation system","sequential metal-ligand binding","ligand binding polynomial"),
               ("total metal concentration",),("total ligand concentration","free ligand concentration","stepwise formation constants","cumulative formation constants","stepwise association constants"))
    if not p:return None
    fields,ask=p
    constants=[k for k in ("stepwise formation constants","cumulative formation constants","stepwise association constants") if k in fields]
    ligands=[k for k in ("total ligand concentration","free ligand concentration") if k in fields]
    if len(constants)!=1 or len(ligands)!=1:return None
    m=_concentration(fields['total metal concentration']);l=_concentration(fields[ligands[0]])
    c=_numbers(fields[constants[0]])
    if m is None or l is None or m<=0 or not c or any(x<=0 for x in c):return None
    logs=[0.]
    for x in c:logs.append(math.log(x)+(0. if constants[0].startswith('cumulative') else logs[-1]))
    logbeta=tuple(logs)
    def mean(f):return math.fsum(i*x for i,x in enumerate(f))
    if ligands[0].startswith('free'):
        free=l;f=_distribution(logbeta,free);total=l+m*mean(f)
    else:
        total=l
        if total==0:free=0.;f=_distribution(logbeta,free)
        else:
            lo,hi=0.,total
            for _ in range(320):
                mid=(lo+hi)/2
                if mid==lo or mid==hi:break
                if mid+m*mean(_distribution(logbeta,mid))>total:hi=mid
                else:lo=mid
            free=(lo+hi)/2;f=_distribution(logbeta,free)
    occupancy=mean(f)
    if abs(free+m*occupancy-total)>1e-10*max(total,1e-300) or not math.isclose(math.fsum(f),1.,rel_tol=1e-12):return None
    label,display=request_unit(ask)
    if label is None:return None
    trace=(f"metal={m} M; free ligand={free} M; total ligand={total} M",
           f"log standard-state betas={logbeta}; species fractions ML0..MLn={f}",
           "metal conservation and ligand mass balance satisfied")
    key=label.casefold()
    if key in ('free ligand concentration','total ligand concentration','bound ligand concentration','free metal concentration'):
        x={'free ligand concentration':free,'total ligand concentration':total,'bound ligand concentration':m*occupancy,'free metal concentration':m*f[0]}[key]
        return result('sequential_binding_'+key.replace(' ','_'),x*1000,CONC,'mol/m^3',trace,display)
    if key in ('average occupancy','mean occupancy','mean number of bound ligands','average number of bound ligands','mean fractional site occupancy','fraction of occupied sites','fraction of bound metal'):
        x=(1-f[0]) if key=='fraction of bound metal' else (occupancy/len(c) if 'site' in key else occupancy)
        return result('sequential_binding_'+key.replace(' ','_'),x,_DIMLESS,'1',trace,display)
    match=re.fullmatch(r'(concentration|fraction) of (?:ML\s*\[?(\d+)\]?|ML|M)',label,re.I)
    if match:
        k=int(match[2]) if match[2] else (0 if label.upper().endswith(' M') else 1)
        if k>=len(f):return None
        if match[1].lower()=='fraction':return result('sequential_binding_species_fraction',f[k],_DIMLESS,'1',trace,display)
        return result('sequential_binding_species_concentration',1000*m*f[k],CONC,'mol/m^3',trace,display)
    return None


def _ionic_mixture(question):
    p=sections(question,("ionic mixture","ideal ionic solution","ion mixture"),("ions",),("solvent temperature",))
    if not p:return None
    fields,ask=p
    # Temperature is not consumed by these ideal charge/molarity observations.
    if 'solvent temperature' in fields:return None
    ions={}
    for row in re.split(r'\s*,\s*|\s*;\s*',fields['ions']):
        m=re.fullmatch(r'([A-Za-z][A-Za-z0-9]{0,12})\s*\(\s*(?:charge\s*=\s*)?([+-]?\d+)\s*\)\s*:\s*(.+)',row,re.I)
        if not m or m[1] in ions:return None
        z=int(m[2]);c=_concentration(m[3])
        if not -8<=z<=8 or z==0 or c is None:return None
        ions[m[1]]=(z,c)
    if not ions or len(ions)>32:return None
    label,display=request_unit(ask)
    if label is None:return None
    strength=.5*math.fsum(z*z*c for z,c in ions.values())
    charge=math.fsum(z*c for z,c in ions.values())
    total=math.fsum(c for _,c in ions.values())
    values={'ionic strength':strength,'net charge concentration':charge,'total ion concentration':total,
            'cation concentration':math.fsum(c for z,c in ions.values() if z>0),
            'anion concentration':math.fsum(c for z,c in ions.values() if z<0)}
    key=label.casefold()
    if key not in values:return None
    return result('ionic_mixture_'+key.replace(' ','_'),values[key]*1000,CONC,'mol/m^3',
                  (f"explicit ions (charge, M)={tuple(ions.items())}",f"ionic strength=0.5 sum(z^2 c)={strength} M; net charge={charge} M"),display)


def find_solution_speciation_models(question,choices):
    return reader(question,choices,(_binding,_ionic_mixture))
