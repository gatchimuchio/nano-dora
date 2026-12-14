# SPDX-License-Identifier: Apache-2.0
"""Solve positional constraints on a single substituted aromatic ring."""

from itertools import permutations
import re


_DIST = {'ortho':1, 'meta':2, 'para':3}
_TITLES = {
    'acid':('carboxylic acid','carboxyl','carboxy'),
    'aldehyde':('carbaldehyde','carboxaldehyde','aldehyde','formyl'),
    'cyano':('nitrile','cyano'),
    'hydroxy':('hydroxyl','hydroxy','hydroxy group','alcohol'),
    'dimethylamino':('n,n-dimethylamino','dimethylamino','dimethyl amino'),
    'methoxy':('methoxy','methoxyl'),
    'ethoxy':('ethoxy',),
    'methyl':('methyl',),
    'ethyl':('ethyl',),
    'fluoro':('fluorine','fluoro'),
    'chloro':('chlorine','chloro'),
    'bromo':('bromine','bromo'),
    'iodo':('iodine','iodo'),
    'amino':('amino','amine'),
}
_WORDS = {alias:name for name, variants in _TITLES.items() for alias in variants}
_GROUP = '|'.join(re.escape(x) for x in sorted(_WORDS,key=len,reverse=True))
_TERM = rf'\b(?:{_GROUP})\b'
_DIST_RE = r'ortho|meta|para'
_PREF = ('acid','cyano','aldehyde','hydroxy','amino')
_BASE = {'benzoic acid':'acid', 'benzaldehyde':'aldehyde', 'benzonitrile':'cyano',
         'phenol':'hydroxy', 'aniline':'amino', 'benzene':None}
_LABELS = {'aldehyde':'formyl','cyano':'cyano','hydroxy':'hydroxy','acid':'carboxy'}


def _group_list(text):
    found=tuple(_WORDS[m[0]] for m in re.finditer(_TERM,text))
    residue=re.sub(_TERM,' ',text)
    residue=re.sub(r'\b(?:a|an|the|and|groups?|substituents?|both|also|located|which|are|is)\b',' ',residue)
    return found if not residue.strip(' ,') and len(found)==len(set(found)) else ()


def _edges(clauses):
    out=[]
    for clause in clauses:
        if not clause:
            return None
        m=re.fullmatch(rf'(.+?)\s+(?:all\s+|each\s+|pairwise\s+)?({_DIST_RE}) to (?:one another|each other)',clause)
        if m:
            groups=_group_list(m[1])
            if len(groups)<2:
                return None
            out.extend((a,b,_DIST[m[2]]) for j,a in enumerate(groups) for b in groups[j+1:])
            continue
        first=re.fullmatch(rf'({_DIST_RE}) to (?:the\s+)?({_TERM})(?: group)?\s+(?:are|is)\s+(.+)',clause)
        if first:
            items=_group_list(first[3])
            if not items:
                return None
            out.extend((_WORDS[first[2]],item,_DIST[first[1]]) for item in items)
            continue
        last=re.fullmatch(rf'(.+?)\s+(?:are|is)\s+(?:(?:both|also|all)\s+)*({_DIST_RE}) to (?:the\s+)?({_TERM})(?: group)?',clause)
        if not last:
            return None
        items=_group_list(last[1])
        if not items:
            return None
        out.extend((item,_WORDS[last[3]],_DIST[last[2]]) for item in items)
    return out if len(out)>=2 and all(a!=b for a,b,_ in out) else None


def _structure(name):
    surface=name.strip().casefold().replace('−','-').replace('–','-')
    surface=re.sub(r'[()]','',surface)
    for base, head in sorted(_BASE.items(),key=lambda p:len(p[0]),reverse=True):
        if surface.endswith(base):
            prefix=surface[:-len(base)].strip(' -')
            break
    else:
        return None
    pattern=rf'([1-6])\s*[- ]\s*({_GROUP})(?=$|[- ]|[1-6][- ])'
    found=list(re.finditer(pattern,prefix))
    if re.sub(pattern,'',prefix).strip(' -'):
        return None
    locs=[(_WORDS[m[2]],int(m[1])-1) for m in found]
    if head:
        locs.append((head,0))
    if len({k for k,_ in locs})!=len(locs) or len({v for _,v in locs})!=len(locs):
        return None
    return head,dict(locs),tuple(k for k,_ in locs if k!=head)


def _distance(a,b):
    x=(a-b)%6
    return min(x,6-x)


def _rank(locs,head):
    others=sorted((k for k in locs if k!=head),key=lambda k:_LABELS.get(k,k))
    return tuple(sorted(locs[k] for k in others)), tuple(locs[k] for k in others)


def _canonical(locs,head):
    variants=[{k:(offset+sign*v)%6 for k,v in locs.items()}
              for offset in (range(6) if head is None else (0,)) for sign in (-1,1)]
    return _rank(locs,head)==min(_rank(x,head) for x in variants)


def find_ring_constraints(question,choices):
    q=' '.join(question.casefold().split())
    q=re.sub(r'[-‐–](?=amino\b)',' ',q)
    start=re.match(r'(?:(?:a|the) )?(?:benzene|aromatic) ring (?:has|contains|bears|carries) ',q)
    goal=re.search(r'(?:what is|select|identify|choose) the (?:correct |preferred )?(iupac name|structure)(?: for| of)?(?: this molecule| the compound| it)?\s*[?.]*$',q)
    if not start or not goal:
        return ()
    text=q[start.end():goal.start()].strip(' .,;')
    clauses=re.split(r'[.;]\s*|\band\s+(?=(?:ortho|meta|para) to\b)',text)
    restrictions=_edges(clauses)
    if not restrictions:
        return ()
    groups=sorted({x for a,b,_ in restrictions for x in (a,b)})
    if len(groups)>6:
        return ()
    head=next((x for x in _PREF if x in groups),None)
    solutions=[]
    for indexes in permutations(range(6),len(groups)):
        locs=dict(zip(groups,indexes))
        if locs[head if head else groups[0]]!=0:
            continue
        if all(_distance(locs[a],locs[b])==d for a,b,d in restrictions):
            solutions.append(locs)
    if not solutions:
        return ()
    # Accept only when all satisfying assignments are the same labeled ring,
    # independent of which candidates were supplied.
    def ring_key(locs):
        return min(tuple((offset+sign*locs[g])%6 for g in groups)
                   for offset in range(6) for sign in (-1,1))
    keys={ring_key(s) for s in solutions}
    if len(keys)!=1:
        return ()
    found=[]
    for i,choice in enumerate(choices):
        x=_structure(choice)
        if x is not None and x[0]==head and set(x[1])==set(groups) and ring_key(x[1]) in keys:
            alpha=tuple(sorted(x[2],key=lambda k:_LABELS.get(k,k)))
            if goal[1]=='structure' or (_canonical(x[1],head) and x[2]==alpha):
                found.append(i)
    if len(found)!=1:
        return ()
    return ((found[0],'benzene_position_consistency','one labeled ring',None,
             tuple(f'{a}:{d}:{b}' for a,b,d in restrictions)),)
