# SPDX-License-Identifier: Apache-2.0
"""Signed regulatory graph reasoning with explicit local monotone effects.

All edges, perturbations and scope are named; a single path or concordant
acyclic paths can license initial downstream signs. Feedback polarity is
cycle-sign algebra, not an assertion about dynamical stability.
"""
from collections import defaultdict
import re
from .quantum_linear import _single

_NAME=r'([A-Za-z][A-Za-z0-9_]{0,18})'
_VERB=r'(activates|stimulates|increases|promotes|enhances|inhibits|suppresses|decreases|represses|reduces)'
_POS={'activates','stimulates','increases','promotes','enhances'}


def _edges(body):
    graph=defaultdict(dict);nodes=set()
    for sentence in re.split(r'\s*[.;]\s*|\s*,\s*(?:and\s+)?',body.strip()):
        m=re.fullmatch(rf'(?:protein |factor |node |signal )?{_NAME} {_VERB} (?:protein |factor |node |signal )?{_NAME}',sentence,re.I)
        if not m:return None
        a,verb,b=m.groups();s=1 if verb.casefold() in _POS else -1
        if a==b or b in graph[a]:return None
        graph[a][b]=s;nodes|={a,b}
        if len(nodes)>16 or sum(map(len,graph.values()))>40:return None
    return graph,nodes


def _paths(graph,src,dst,*,allow_return=False):
    signs=[];steps=0
    def dfs(x,sign,visited):
        nonlocal steps
        steps+=1
        if steps>10000:raise OverflowError
        if x==dst and (len(visited)>1 or allow_return and x in visited):signs.append(sign);return
        for y,s in graph.get(x,{}).items():
            if y not in visited:dfs(y,sign*s,visited|{y})
            elif allow_return and y==dst and len(visited)>1:signs.append(sign*s)
    dfs(src,1,{src})
    return tuple(signs)


def _cycles(graph,nodes):
    # Enumerate only simple loops; duplicates do not change loop polarity.
    out=[];limit=0
    for src in sorted(nodes):
        def dfs(x,sign,vis):
            nonlocal limit
            limit+=1
            if limit>10000:raise OverflowError
            for y,s in graph.get(x,{}).items():
                if y==src:out.append(sign*s)
                elif y not in vis:dfs(y,sign*s,vis|{y})
        dfs(src,1,{src})
    return tuple(out)


def _acyclic(graph,nodes):
    return not _cycles(graph,nodes)


def _pick(cs,aliases,law,val,trace):
    return _single([i for i,c in enumerate(cs) if ' '.join(c.strip().rstrip('.').lower().split()) in aliases],law,val,trace)


def find_regulatory_feedback_models(question,choices):
    if not isinstance(question,str) or len(question)>2400 or not 2<=len(choices)<=26:return ()
    q=' '.join(question.strip().rstrip('?.').split())
    # Intrinsic feedback sign, never infer response speed/stability from it.
    m=re.fullmatch(r'(?:in|consider) (?:a|an|the) (?:biological |gene |cellular |hormonal |regulatory )?(?:feedback loop|regulatory loop|feedback circuit|feedback network)\s*[:.]\s*(.+?)[.;]\s*(?:is (?:this|the) (?:loop|feedback) positive or negative|what (?:is|type of) feedback (?:is this|does this represent)|what is the (?:sign|polarity) of (?:this|the) feedback(?: loop)?)',q,re.I)
    if m:
        p=_edges(m[1]);
        if not p:return ()
        graph,nodes=p
        try:cycles=_cycles(graph,nodes)
        except OverflowError:return ()
        if not cycles or len(set(cycles))!=1:return ()
        sign=cycles[0];kind='positive' if sign>0 else 'negative'
        aliases={kind,kind+' feedback',kind+' feedback loop','reinforcing feedback' if sign>0 else 'balancing feedback'}
        return _pick(choices,aliases,'signed_regulatory_cycle_polarity',kind,(f'explicit signed edges={dict(graph)}',f'simple loop sign products={cycles}; each inhibitory edge flips polarity','polarity alone does not establish stability'))
    # Short-time acyclic perturbation in a purely monotone local model, with
    # all other external inputs held fixed. No cancellation prior is assumed.
    m=re.fullmatch(rf'(?:in|consider) (?:a|an|the) (?:monotone |biological |gene |cellular |regulatory )*(?:pathway|regulatory network|signaling cascade|signalling cascade)\s*[:.]\s*(.+?)[.;]\s*(?:with all other external inputs fixed, )?(?:if|when) {_NAME} (increases|decreases|is increased|is decreased), (?:what happens to|what is the initial directional effect on) {_NAME}(?:, holding all other external inputs fixed)?',q,re.I)
    if not m:return ()
    body,src,direction,dst=m.groups()
    if 'all other external inputs fixed' not in q.lower():return ()
    p=_edges(body)
    if not p:return ()
    graph,nodes=p
    if src not in nodes or dst not in nodes or src==dst:return ()
    try:
        if not _acyclic(graph,nodes):return ()
        paths=_paths(graph,src,dst)
    except OverflowError:return ()
    if not paths or len(set(paths))!=1:return ()
    s=paths[0]*(1 if 'increas' in direction.lower() else -1)
    k='increases' if s>0 else 'decreases'
    aliases={k,'increased' if s>0 else 'decreased','rises' if s>0 else 'falls',f'{dst.lower()} {k}'}
    return _pick(choices,aliases,'acyclic_regulatory_sign_propagation',k,(f'explicit signed edges={dict(graph)}; intervention={src} {direction}',f'all source-target simple path signs={paths}; direction={k}','fixed other external inputs; acyclic, no opposing paths'))
