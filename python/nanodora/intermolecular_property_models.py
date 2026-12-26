# SPDX-License-Identifier: Apache-2.0
"""Qualitative interactions from explicit abstract molecular site properties."""
import re
from .bulk_observation_support import sections
from .quantum_linear import _single

_N=r'[A-Za-z][A-Za-z0-9_]{0,12}'


def _molecules(raw):
    out={}
    for row in raw.split(';'):
        m=re.fullmatch(rf'\s*({_N})\s*\(\s*charge\s*=\s*(positive|negative|neutral)\s*,\s*permanent dipole\s*=\s*(yes|no)\s*,\s*accessible hydrogen bond donor\s*=\s*(yes|no)\s*,\s*accessible hydrogen bond acceptor\s*=\s*(yes|no)(?:\s*,\s*polarizable\s*=\s*(yes|no))?\s*\)\s*',row,re.I)
        if not m or m[1] in out:return None
        out[m[1]]=(m[2].casefold(),*(x.casefold()=='yes' for x in m.groups()[2:5]),None if m[6] is None else m[6].casefold()=='yes')
    return out if 2<=len(out)<=24 else None


def _interaction(a,b,kind):
    za,pa,da,aa,la=a;zb,pb,db,ab,lb=b
    if kind=='opposite-charge attraction':return {za,zb}=={'positive','negative'}
    if kind=='same-charge repulsion':return za==zb and za!='neutral'
    if kind=='hydrogen bonding':return da and ab or db and aa
    if kind=='ion-dipole interaction':return (za!='neutral' and zb=='neutral' and pb) or (zb!='neutral' and za=='neutral' and pa)
    if kind=='permanent dipole-dipole interaction':return za==zb=='neutral' and pa and pb
    if kind=='dispersion interaction':return la and lb if la is not None and lb is not None else None
    return None


def find_intermolecular_property_models(question,choices):
    if not isinstance(question,str) or len(question)>5000 or not 2<=len(choices)<=26:return ()
    p=sections(question,('abstract particle interaction model','explicit intermolecular property model','molecular site compatibility model'),
               ('particles',))
    if not p:return ()
    f,ask=p;d=_molecules(f['particles'])
    if not d:return ()
    m=re.fullmatch(r'(?:which pair (?:can exhibit|has the necessary properties for)|which pair is compatible with) (opposite-charge attraction|same-charge repulsion|hydrogen bonding|ion-dipole interaction|permanent dipole-dipole interaction|dispersion interaction)',ask,re.I)
    if not m:return ()
    kind=m[1].casefold();hits=[];seen=set()
    for i,c in enumerate(choices):
        x=re.fullmatch(rf'\s*({_N})\s*(?:and|,|–|-)\s*({_N})\s*\.?\s*',c)
        if not x or x[1] not in d or x[2] not in d:return ()
        key=tuple(sorted(x.groups()))
        if key in seen:return ()
        seen.add(key)
        v=_interaction(d[x[1]],d[x[2]],kind)
        if v is None:return ()
        if v:hits.append(i)
    return _single(hits,'explicit_molecular_property_compatibility',kind,
          (f'abstract charged/dipolar/exposed donor-acceptor entities={tuple(d.items())}; requested compatibility={kind}',
           'site compatibility or electrostatic class only; no binding affinity, dominant force or actual geometry inferred'))
