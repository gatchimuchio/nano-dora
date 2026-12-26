# SPDX-License-Identifier: Apache-2.0
"""Exact compatibility of small hypothetical Mendelian pedigrees.

Complete penetrance, one locus, no novel mutation and no phenocopies are
explicit. Sex-specific segregation is checked by finite genotype search,
not by assuming rarity or turning finite sample frequencies into certainty.
"""
from itertools import product
import re
from .quantum_linear import _single

_MODES={'AD':{'autosomal dominant','autosomal dominant inheritance'},'AR':{'autosomal recessive','autosomal recessive inheritance'},
 'XD':{'x-linked dominant','x linked dominant','x-linked dominant inheritance'},'XR':{'x-linked recessive','x linked recessive','x-linked recessive inheritance'},
 'MT':{'mitochondrial','mitochondrial inheritance','maternal mitochondrial inheritance'},'Y':{'y-linked','y linked','y-linked inheritance'}}
_SEX={'woman':'F','female':'F','girl':'F','daughter':'F','mother':'F','man':'M','male':'M','boy':'M','son':'M','father':'M'}


def _states(mode,sex,aff):
    if mode in ('AD','AR') or mode in ('XD','XR') and sex=='F':
        gen=range(3)
        pred=lambda g:g>0 if mode in ('AD','XD') else g==2
    elif mode in ('XD','XR','MT') or mode=='Y' and sex=='M':gen=range(2);pred=lambda g:g==1
    else:gen=(0,);pred=lambda g:False
    return tuple(g for g in gen if pred(g)==aff)


def _egg(g):return [0] if g==0 else ([1] if g==2 else [0,1])


def _offspring(mode,m,f,sex):
    if mode in ('AD','AR'):return {a+b for a,b in product(_egg(m),_egg(f))}
    if mode in ('XD','XR'):return {a+f for a in _egg(m)} if sex=='F' else set(_egg(m))
    if mode=='MT':return {m}
    return {f} if sex=='M' else {0}


def _feasible(mode,people,children):
    options={person:_states(mode,*state) for person,state in people.items()}
    if any(not v for v in options.values()):return False
    # Topological order ensures both parents assigned before checking child.
    order=[];remaining=set(people)
    while remaining:
        batch=sorted(k for k in remaining if k not in children or set(children[k])<=set(order))
        if not batch:return None
        order.extend(batch);remaining-=set(batch)
    assigned={};visits=0
    def dfs(i):
        nonlocal visits
        visits+=1
        if visits>250000:raise OverflowError('genotype search cap')
        if i==len(order):return True
        name=order[i];avail=options[name]
        if name in children:
            m,f=children[name];allowed=_offspring(mode,assigned[m],assigned[f],people[name][0]);avail=tuple(g for g in avail if g in allowed)
        for g in avail:
            assigned[name]=g
            if dfs(i+1):return True
            assigned.pop(name)
        return False
    return dfs(0)


def _parse(q):
    q=' '.join(q.strip().rstrip('?.').split())
    p=re.fullmatch(r'(?:assume|in this hypothetical pedigree assume) (?:a )?single[- ]locus Mendelian trait, complete penetrance, no (?:new|de novo) mutations, and no phenocopies[.;]\s*(.+?)[.;]\s*(which (?:of the following )?(?:inheritance (?:patterns?|modes?)|mode of inheritance|pattern of inheritance) (?:is|are) (?:compatible|consistent|incompatible|inconsistent)(?: with (?:this|the) pedigree)?|which (?:mode|pattern) of inheritance (?:must be true|is uniquely consistent))',q,re.I)
    if not p:return None
    body,ask=p.groups();body=body.strip();people={};children={}
    # Natural single-family case.
    m=re.fullmatch(r'an? (affected|unaffected) father and an? (affected|unaffected) mother have (.+)',body,re.I)
    if m:
        people={'F':('M',m[1].lower()=='affected'),'M':('F',m[2].lower()=='affected')}
        for i,child in enumerate(re.split(r'\s*,\s*(?:and\s+)?|\s+and\s+',m[3])):
            n=re.fullmatch(r'(?:an? )?(affected|unaffected) (son|daughter)',child,re.I)
            if not n:return None
            k=f'C{i}';people[k]=(_SEX[n[2].lower()],n[1].lower()=='affected');children[k]=('M','F')
    else:
        # Named individuals, then explicit parent edges, in any sentence order.
        relations=[]
        for clause in re.split(r'\s*[.;]\s*',body):
            n=re.fullmatch(r'([A-Z][A-Z0-9]{0,5}) is an? (affected|unaffected) (woman|man|male|female|boy|girl)',clause,re.I)
            if n:
                k=n[1].upper()
                if k in people:return None
                people[k]=(_SEX[n[3].lower()],n[2].lower()=='affected');continue
            n=re.fullmatch(r'([A-Z][A-Z0-9]{0,5}) and ([A-Z][A-Z0-9]{0,5}) are the parents of (.+)',clause,re.I)
            if not n:return None
            cs=tuple(z.upper() for z in re.split(r'\s*,\s*(?:and\s+)?|\s+and\s+',n[3]))
            relations.append((n[1].upper(),n[2].upper(),cs))
        for x,y,cs in relations:
            if x not in people or y not in people or people[x][0]==people[y][0]:return None
            m,f=(x,y) if people[x][0]=='F' else (y,x)
            for c in cs:
                if c not in people or c in children or c in (m,f):return None
                children[c]=(m,f)
    if not 3<=len(people)<=14 or not children:return None
    return people,children,ask.lower()


def find_pedigree_consistency_models(question,choices):
    if not isinstance(question,str) or len(question)>3000 or not 2<=len(choices)<=26:return ()
    parsed=_parse(question)
    if not parsed:return ()
    people,children,ask=parsed
    try:feasible={k:_feasible(k,people,children) for k in _MODES}
    except OverflowError:return ()
    if any(v is None for v in feasible.values()) or not any(feasible.values()):return ()
    incompatible='incompatible' in ask or 'inconsistent' in ask
    if 'must be true' in ask or 'uniquely consistent' in ask:
        if sum(feasible.values())!=1:return ()
    mapped=[]
    for c in choices:
        val=[k for k,a in _MODES.items() if ' '.join(c.strip().rstrip('.').lower().split()) in a]
        if len(val)!=1:return ()
        mapped.append(val[0])
    if len(set(mapped))!=len(mapped):return ()
    hits=[i for i,k in enumerate(mapped) if feasible[k]!=incompatible]
    return _single(hits,'mendelian_pedigree_exact_compatibility',mapped[hits[0]] if len(hits)==1 else '',(f'people (sex,affected)={people}; children parent pairs={children}',f'complete penetrance genotype compatibility={feasible}','no prevalence priors or certainty from sample proportions'))
