# SPDX-License-Identifier: Apache-2.0
"""CIP local comparisons and orientation from explicit stereo observations.

Do not infer missing ligand graphs, symmetry, conformational state or
experimental selectivity. Complete layouts or checked local atom shells
are required for every stated conclusion.
"""
import re
from .quantum_linear import _single

_DIR={'top':(0,1),'right':(1,0),'bottom':(0,-1),'left':(-1,0)}
_Z={'H':1,'He':2,'Li':3,'Be':4,'B':5,'C':6,'N':7,'O':8,'F':9,'Ne':10,'Na':11,'Mg':12,'Al':13,'Si':14,'P':15,'S':16,'Cl':17,'Ar':18,'K':19,'Ca':20,'Br':35,'I':53}


def _pick(cs,aliases,law,value,trace):return _single([i for i,c in enumerate(cs) if ' '.join(c.strip().rstrip('.').lower().split()) in aliases],law,value,trace)


def _fischer(q,cs):
    p=re.fullmatch(r'(?:a|an|the) (?:tetrahedral )?(?:stereocenter|stereocentre|chiral center|chiral centre) (?:is drawn|is represented) (?:as|in) a Fischer projection[.;]\s*(?:the )?(?:cip )?priorities (?:are|:)\s*(.+?)[.;]\s*(?:assign|determine|what is) (?:its|the) (?:absolute )?(?:r/s |r or s )?configuration',q,re.I)
    if not p:return ()
    positions={}
    for f in re.split(r'\s*,\s*(?:and\s+)?|\s+and\s+',p[1]):
        m=re.fullmatch(r'(top|right|bottom|left)\s*(?:=|:|has priority|is priority|is)\s*([1-4])',f,re.I)
        if not m:return ()
        k=int(m[2]);v=m[1].lower()
        if k in positions or v in positions.values():return ()
        positions[k]=v
    if set(positions)!={1,2,3,4}:return ()
    a,b,c=(_DIR[positions[k]] for k in (1,2,3));area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);clockwise=area<0
    away=positions[4] in ('top','bottom');r=clockwise==away;k='R' if r else 'S'
    return _pick(cs,{k.lower(),f'({k.lower()})',k.lower()+' configuration'},'fischer_projection_absolute_configuration',k,(f'explicit priority positions={positions}; signed orientation area={area}','Fischer horizontal bonds point toward viewer, vertical bonds away; invert if lowest is horizontal'))


def _direction(q,cs):
    m=re.fullmatch(r'(?:at|for) (?:a|an|the) (?:tetrahedral )?(?:stereocenter|stereocentre|chiral center|chiral centre), (?:cip )?priorities 1,? 2,? (?:and )?3 (?:run|are arranged) (clockwise|counterclockwise|anticlockwise) (?:with|while) priority 4 (?:points|pointing|is pointing) (away from|toward|towards) the viewer[.;]\s*(?:assign|determine|what is) (?:its|the) (?:absolute )?(?:r/s |r or s )?configuration',q,re.I)
    if not m:return ()
    clockwise=m[1].lower()=='clockwise';away=m[2].lower()=='away from';k='R' if clockwise==away else 'S'
    return _pick(cs,{k.lower(),f'({k.lower()})',k.lower()+' configuration'},'explicit_cip_viewing_configuration',k,(f'priority 1->2->3 sense={m[1]}; lowest ligand={m[2]} viewer','clockwise with lowest away is R; invert if lowest toward'))


def _alkene(q,cs):
    m=re.fullmatch(r'(?:a|an|the) alkene (?:has|is drawn with) (?:the )?(?:cip )?(?:higher|highest)[- ]priority (?:substituents|groups) (?:on the two double.bond carbons )?(?:on|at) (?:the )?(same|opposite) sides? of the double bond[.;]\s*(?:assign|determine|what is) (?:its|the) (?:e/z |e or z )?configuration',q,re.I)
    if not m:return ()
    k='Z' if m[1].lower()=='same' else 'E'
    return _pick(cs,{k.lower(),f'({k.lower()})',k.lower()+' configuration'},'explicit_high_priority_alkene_configuration',k,('higher-priority groups same side=Z, opposite=E',f'observed high-priority groups {m[1].lower()} sides'))


def _atom(s):
    m=re.fullmatch(r'(?:(\d{1,3})\s*[- ]?)?([A-Z][a-z]?)',s.strip())
    if not m or m[2] not in _Z:return None
    z=_Z[m[2]];mass=int(m[1]) if m[1] else None
    if mass is not None and not z<=mass<=3*z+12:return None
    return z,mass


def _cip(q,cs):
    p=re.fullmatch(r'(?:(?:in|for) (?:a|an|the) cip priority comparison, )?group ([A-Z]) (?:is attached through|attaches through) (.+?) (?:and is bonded to|with attached atoms) \[([^\]]+)\][.;]\s*group ([A-Z]) (?:is attached through|attaches through) (.+?) (?:and is bonded to|with attached atoms) \[([^\]]+)\][.;]\s*(?:the atom lists include any duplicate atoms from multiple bonds[.;]\s*)?(?:which group has higher (?:cip )?priority|which group is higher priority)',q,re.I)
    if not p:return ()
    a,first,ash,b,second,bsh=p.groups();x=_atom(first);y=_atom(second)
    if a==b or not x or not y:return ()
    shells=[]
    for raw in (ash,bsh):
        entries=[_atom(z) for z in raw.split(',')]
        if not 1<=len(entries)<=4 or any(v is None for v in entries):return ()
        shells.append(tuple(sorted(entries,key=lambda z:(z[0],z[1] or 0),reverse=True)))
    if x[0]!=y[0]:sgn=x[0]-y[0]
    elif x[1] is not None and y[1] is not None and x[1]!=y[1]:sgn=x[1]-y[1]
    elif x[1]!=y[1]:return ()
    else:
        # Compare complete sorted shell by atomic numbers; isotopic details
        # matter only after atomic number equality and are fully observed.
        z1,z2=tuple(v[0] for v in shells[0]),tuple(v[0] for v in shells[1])
        if z1!=z2:sgn=1 if z1>z2 else -1
        else:
            ms1,ms2=tuple(v[1] for v in shells[0]),tuple(v[1] for v in shells[1])
            if any((u is None)!=(v is None) for u,v in zip(ms1,ms2)):return ()
            t1,t2=tuple(v or 0 for v in ms1),tuple(v or 0 for v in ms2)
            if t1==t2:return ()
            sgn=1 if t1>t2 else -1
    k=a if sgn>0 else b
    return _pick(cs,{k.lower(),'group '+k.lower()},'cip_explicit_local_atom_shell_comparison',k,(f'group {a}: directly attached atom and supplied sorted shell={x},{shells[0]}; group {b}: {y},{shells[1]}','higher atomic number; isotope mass only for equal atomic number; first point of difference in explicit atom list'))


def _relation(q,cs):
    p=re.fullmatch(r'(?:two|consider two) stereoisomers (?:have|with) (?:the )?same connectivity, (?:the )?same correspondingly labelled stereocenters, and no internal symmetry[.;]\s*(?:isomer|compound) A has configurations \[([RSrs, ]+)\][.;]\s*(?:isomer|compound) B has configurations \[([RSrs, ]+)\][.;]\s*(?:what is|determine) (?:their|the) (?:stereochemical )?relationship',q,re.I)
    if not p:return ()
    a,b=(tuple(z.upper().strip() for z in v.split(',')) for v in p.groups())
    if not 1<=len(a)<=20 or len(a)!=len(b) or set(a+b)-{'R','S'}:return ()
    diff=sum(x!=y for x,y in zip(a,b));k='identical' if diff==0 else ('enantiomers' if diff==len(a) else 'diastereomers')
    aliases={'identical','identical stereoisomers','same compound'} if k=='identical' else {k,k[:-1],k+' of each other'}
    return _pick(cs,aliases,'explicit_stereocenter_configuration_relationship',k,(f'corresponding center configurations={a},{b}; inversions={diff}','same connectivity; no internal symmetry; all stereocenters explicitly listed'))


def find_stereochemical_orientation_models(question,choices):
    if not isinstance(question,str) or len(question)>1800 or not 2<=len(choices)<=26:return ()
    q=' '.join(question.strip().rstrip('?.').split());out=[]
    for f in (_fischer,_direction,_alkene,_cip,_relation):out.extend(f(q,choices))
    return tuple(out) if len(out)==1 else ()
