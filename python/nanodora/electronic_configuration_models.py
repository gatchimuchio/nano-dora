# SPDX-License-Identifier: Apache-2.0
"""Orbital filling, crystal-field occupancy, and electron-count balances.

The assumed geometry, electron-count convention and splitting limit are
explicit. No inference about ligand strength, geometry or actual complexes.
"""
from fractions import Fraction
import math
import re
from .quantity_laws import _DIMLESS
from .bulk_observation_support import sections,fractions,request_unit,result,reader


def _int(raw,lo,hi):
    a=fractions(raw,maxn=1)
    if a and a[0].denominator==1 and lo<=a[0]<=hi:return int(a[0])
    return None


def _filling(d,levels,high_spin):
    # Levels: ordered (degeneracy,e) and e in units delta. In the explicitly
    # high-spin limit, maximize singles across all orbitals before pairing.
    # Low-spin means local Hund filling inside each degenerate lower level.
    if high_spin:
        ordered=tuple(i for i,(g,e) in enumerate(levels) for _ in range(g))*2
    else:
        ordered=tuple(i for i,(g,e) in enumerate(levels) for _ in range(2*g))
    occ=[0]*len(levels)
    for i in ordered[:d]:occ[i]+=1
    pairs=sum(max(0,n-g) for n,(g,e) in zip(occ,levels));u=d-2*pairs
    energy=sum(n*e for n,(g,e) in zip(occ,levels))
    return tuple(occ),pairs,u,energy


def _crystal_field(question):
    p=sections(question,("ideal crystal-field configuration","crystal-field d-electron configuration","crystal field occupancy"),("geometry","spin limit"),("d electrons","metal group","oxidation state","pairing energy in delta units"))
    if not p:return None
    fields,ask=p;geo=fields['geometry'].lower();spin=fields['spin limit'].lower().replace('-',' ')
    if geo not in ('octahedral','tetrahedral') or spin not in ('high spin','low spin'):return None
    if geo=='tetrahedral' and spin=='low spin':return None  # unconstrained tetra low-spin assumptions are rare
    if 'd electrons' in fields:
        if 'metal group' in fields or 'oxidation state' in fields:return None
        d=_int(fields['d electrons'],0,10)
    else:
        if not {'metal group','oxidation state'}<=fields.keys():return None
        g=_int(fields['metal group'],3,12);o=_int(fields['oxidation state'],-2,10)
        if g is None or o is None:return None
        d=g-o
    if d is None or not 0<=d<=10:return None
    levels=((3,Fraction(-2,5)),(2,Fraction(3,5))) if geo=='octahedral' else ((2,Fraction(-3,5)),(3,Fraction(2,5)))
    occ,pairs,u,energy=_filling(d,levels,spin=='high spin')
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold();t=(f"d electrons={d}; geometry={geo}; spin={spin}; orbital levels (degeneracy,E/delta)={levels}",f"occupancies={occ}; pairs={pairs}; unpaired={u}; E/delta={energy}","ideal strong/weak crystal-field limit with Hund occupancy")
    values={'unpaired electrons':u,'number of unpaired electrons':u,'electron pairs':pairs,'number of electron pairs':pairs,'spin quantum number':Fraction(u,2),
            'spin multiplicity':u+1,'lower level electrons':occ[0],'upper level electrons':occ[1]}
    if geo=='octahedral':values.update({'t2g electrons':occ[0],'eg electrons':occ[1]})
    else:values.update({'e electrons':occ[0],'t2 electrons':occ[1]})
    values.update({'cfse in delta units':energy,'crystal-field energy in delta units':energy,'stabilization magnitude in delta units':-energy,'spin-only magnetic moment in bohr magnetons':math.sqrt(u*(u+2))})
    if 'pairing energy in delta units' in fields:
        v=fractions(fields['pairing energy in delta units'],maxn=1)
        if not v or v[0]<0 or key!='total electronic energy in delta units':return None
        return result('ideal_crystal_field_energy_with_pairing',energy+pairs*v[0],_DIMLESS,'1',t+(f"pair cost/delta={v[0]}",),display)
    return result('ideal_crystal_field_'+key.replace(' ','_'),values[key],_DIMLESS,'1',t,display) if key in values else None


def _coordination(question):
    p=sections(question,("ionic electron-count coordination model","ionic-method electron count","coordination electron-count model"),
              ("metal group","complex charge","ligands"))
    if not p:return None
    fields,ask=p;g=_int(fields['metal group'],3,12);q=_int(fields['complex charge'],-12,12)
    if g is None or q is None:return None
    ligands=[]
    for entry in fields['ligands'].split(';'):
        m=re.fullmatch(r'\s*(\d+)\s+(?:ligands?|donors?)\s*\(\s*charge\s*=\s*([+-]?\d+)\s*,\s*(?:electron donation|donated electrons|donation)\s*=\s*(\d+)\s*(?:,\s*denticity\s*=\s*(\d+))?\s*\)\s*',entry,re.I)
        if not m:return None
        n,z,e=map(int,m.group(1,2,3));dent=int(m[4]) if m[4] else None
        if not 1<=n<=20 or not -8<=z<=8 or not 0<=e<=12 or (dent is not None and not 1<=dent<=8):return None
        ligands.append((n,z,e,dent))
        if len(ligands)>12:return None
    ox=q-sum(n*z for n,z,e,d in ligands);d=g-ox
    if not 0<=d<=10:return None
    valence=d+sum(n*e for n,z,e,dent in ligands)
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold()
    values={'oxidation state of metal':ox,'metal oxidation state':ox,'metal d electron count':d,'d electron count':d,'d electrons':d,
            'valence electron count':valence,'total electron count':valence,'electrons needed to reach 18':18-valence}
    if all(dent is not None for n,z,e,dent in ligands):values['coordination number']=sum(n*dent for n,z,e,dent in ligands)
    # Reject unused denticity facts only when partially given: all provided
    # denticities are checked, but counting oxidation does not depend on them.
    if any(dent is not None for n,z,e,dent in ligands) and not all(dent is not None for n,z,e,dent in ligands):return None
    if key not in values:return None
    return result('ionic_coordination_'+key.replace(' ','_'),values[key],_DIMLESS,'1',(f"metal group={g}; complex charge={q}; ligands (n,charge,e donor,denticity)={ligands}",f"oxidation={ox}; d electrons={d}; ionic count={valence}"),display)


def _formal_charge(question):
    p=sections(question,("lewis electron bookkeeping","explicit lewis electron structure","lewis atom electron model"),("valence electrons","nonbonding electrons","bond orders"))
    if not p:return None
    fields,ask=p;v=_int(fields['valence electrons'],1,8);n=_int(fields['nonbonding electrons'],0,12);b=fractions(fields['bond orders'])
    if v is None or n is None or not b or len(b)>12 or any(x<=0 or x>4 for x in b):return None
    label,display=request_unit(ask)
    if label is None:return None
    key=label.casefold();fc=v-n-sum(b)
    values={'formal charge':fc,'bonding electron count':2*sum(b),'bonded electrons':2*sum(b),'electron count around atom':n+2*sum(b),'total valence shell electron count':n+2*sum(b)}
    if n%2==0:values.update({'lone pairs':n//2,'number of lone pairs':n//2})
    if key not in values:return None
    return result('lewis_bookkeeping_'+key.replace(' ','_'),values[key],_DIMLESS,'1',(f"neutral valence={v}; nonbonding={n}; bond order sum={sum(b)}",f"formal charge=V-N-sum(bond orders)={fc}"),display)


def _mo(question):
    p=sections(question,("independent molecular orbital filling model","molecular orbital filling model","explicit molecular orbital levels"),("electron count","levels"))
    if not p:return None
    fields,ask=p;d=_int(fields['electron count'],0,100)
    if d is None:return None
    levels=[]
    for entry in fields['levels'].split(';'):
        m=re.fullmatch(r'\s*(\d+)\s+(bonding|antibonding|nonbonding)\s+orbitals?\s*',entry,re.I)
        if not m:return None
        n=int(m[1]);kind=m[2].lower()
        if not 1<=n<=20:return None
        levels.append((n,kind))
        if len(levels)>20:return None
    if d>2*sum(n for n,k in levels):return None
    left=d;e={'bonding':0,'antibonding':0,'nonbonding':0};u=0
    for n,kind in levels:
        occ=min(left,2*n);left-=occ;e[kind]+=occ;u+=occ-2*max(0,occ-n)
    key,display=request_unit(ask)
    if key is None:return None
    key=key.casefold();values={'bond order':Fraction(e['bonding']-e['antibonding'],2),'unpaired electrons':u,'number of unpaired electrons':u,'spin multiplicity':u+1,'spin-only magnetic moment in bohr magnetons':math.sqrt(u*(u+2))}
    values.update({k+' electrons':v for k,v in e.items()})
    if key not in values:return None
    return result('explicit_molecular_orbital_'+key.replace(' ','_'),values[key],_DIMLESS,'1',(f"energy-ordered orbital groups (degenerate count,character)={levels}; electrons={d}",f"Aufbau + local Hund occupancies={e}; unpaired={u}"),display)


def find_electronic_configuration_models(question,choices):return reader(question,choices,(_crystal_field,_coordination,_formal_charge,_mo))
