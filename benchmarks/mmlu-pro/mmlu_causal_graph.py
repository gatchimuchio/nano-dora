# SPDX-License-Identifier: Apache-2.0
"""Causal graph structural identification from explicitly supplied directed edges.

D-separation via ancestral moralization, and the sufficient back-door
criterion (not a claim of causal identification from observational prose).
"""
import re
from mmlu_model_support import clean,result
NODE=r"[a-z][a-z0-9_-]*(?: [a-z][a-z0-9_-]*){0,3}"
def _name(s):
    s=s.strip()
    if not re.fullmatch(NODE,s) or any(w in s.split() for w in ("and","or","causes","affects","influences","not","may","could","from","to","is","are","of")):raise ValueError("bad node")
    return s
def _list(s):
    s=s.strip()
    if s in ("none","nothing","empty set","no variables","{}","[]"):return frozenset()
    if s.startswith(("{","[")) and s.endswith(("}","]")):s=s[1:-1]
    xs=[_name(x) for x in re.split(r",\s*(?:and\s+)?|\s+and\s+",s)]
    if len(xs)!=len(set(xs)):raise ValueError("duplicate nodes")
    return frozenset(xs)
def _path_count(edges,x,y):
    from functools import lru_cache
    @lru_cache(None)
    def count(node):
        return 1 if node==y else sum(count(b) for a,b in edges if a==node)
    return count(x)
def _closure(edges,nodes,reverse=False):
    reached=set(nodes)
    while True:
        more={a if reverse else b for a,b in edges if (b if reverse else a) in reached}
        if more<=reached:return reached
        reached|=more
def d_separated(edges,x,y,z):
    if x==y or x in z or y in z:raise ValueError("overlapping targets")
    # Ancestors of X∪Y∪Z, then moralize the induced DAG.
    anc=_closure(edges,{x,y}|set(z),True);parents={v:set() for v in anc};neigh={v:set() for v in anc}
    for a,b in edges:
        if a in anc and b in anc:
            parents[b].add(a);neigh[a].add(b);neigh[b].add(a)
    for p in parents.values():
        for a in p:neigh[a]|=p-{a}
    visited={x};front=[x]
    while front:
        u=front.pop()
        if u==y:return False
        for v in neigh[u]-visited-set(z):visited.add(v);front.append(v)
    return True
def _dag(edges):
    nodes=set().union(*(set(e) for e in edges))
    if not 2<=len(nodes)<=25 or len(edges)>80:raise ValueError("graph budget")
    left=set(nodes)
    while left:
        root={a for a in left if not any(b==a and c in left for c,b in edges)}
        if not root:raise ValueError("cyclic graph")
        left-=root
    return nodes
def _extract(s):
    edges=[]
    for part in re.split(r";|\.(?=\s)|,\s*",s):
        part=part.strip()
        m=re.fullmatch(rf"(?:the )?({NODE})\s*(?:->|→|causes|directly affects|directly influences|is a direct cause of)\s*(?:the )?({NODE})",part)
        if not m:raise ValueError("unparsed edge")
        a,b=map(_name,m.groups())
        if a==b or (a,b) in edges:raise ValueError("self/duplicate edge")
        edges.append((a,b))
    return tuple(edges)
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:causal graph|causal dag|in (?:this|a) causal (?:graph|dag)|causal diagram|direct causal relations|assume the following causal graph)\s*:\s*(.+)[.;]\s*(.+)",q)
        if not m:return None
        e=_extract(m[1]);nodes=_dag(e);t=m[2];trace=f"explicit DAG={sorted(e)}"
        # D-separation is a graphical property; conditional independence is
        # implied under the explicitly supplied Markov semantics, not faithfulness.
        m=re.fullmatch(rf"are ({NODE}) and ({NODE}) d-separated(?: (?:given|conditional on) (.+))?",t)
        if m:
            x,y=map(_name,m.groups()[:2]);z=_list(m[3]) if m[3] else frozenset()
            if not ({x,y}|z)<=nodes:return None
            answer="yes" if d_separated(e,x,y,z) else "no"
            hits=[i for i,c in enumerate(choices) if clean(c)==answer]
            return (hits[0],"causal_dseparation",trace+"; ancestral moral graph and conditioning",answer) if len(hits)==1 else None
        m=re.fullmatch(rf"which (?:set of variables|variables|set|variable) (?:would d-separate|d-separates?) ({NODE}) and ({NODE})",t)
        mode="separate" if m else ""
        if not m:
            m=re.fullmatch(rf"which (?:set of variables|variables|set|variable) (?:satisfies|satisfy) the back-door criterion (?:for|to estimate the total effect of) ({NODE}) (?:on|for outcome) ({NODE})",t)
            mode="backdoor"
        if m:
            x,y=map(_name,m.groups())
            if not {x,y}<=nodes or x==y:return None
            hits=[]
            for i,c in enumerate(choices):
                z=_list(clean(c))
                if not z<=nodes or z&{x,y}:continue
                if mode=="backdoor":
                    if z&_closure(e,{x}):continue
                    graph=tuple((a,b) for a,b in e if a!=x)
                else:graph=e
                if d_separated(graph,x,y,z):hits.append((i,z))
            if len(hits)!=1:return None
            j,z=hits[0];return j,"causal_"+mode,trace+"; test each adjustment set by graphical separation",str(tuple(sorted(z)))
        m=re.fullmatch(rf"(?:which variable is (?:a |the )?)(mediator|direct common cause|collider) (?:of|between|for) ({NODE}) (?:and|on) ({NODE})",t)
        if m:
            role=m[1];x,y=map(_name,m.groups()[1:])
            if not {x,y}<=nodes or x==y:return None
            if role=="mediator":vs=(_closure(e,{x})&_closure(e,{y},True))-{x,y}
            elif role=="direct common cause":vs={v for v in nodes-{x,y} if (v,x) in e and (v,y) in e}
            elif role=="collider":vs={v for v in nodes-{x,y} if (x,v) in e and (y,v) in e}
            else:return None
            if len(vs)!=1:return None
            v=next(iter(vs));hits=[i for i,c in enumerate(choices) if clean(c)==v]
            return (hits[0],"causal_"+role.replace(" ","_"),trace+"; derive node role from directed paths",v) if len(hits)==1 else None
        m=re.fullmatch(rf"how many directed (?:causal )?paths (?:are there|lead) from ({NODE}) to ({NODE})",t)
        if m:
            x,y=map(_name,m.groups())
            if not {x,y}<=nodes or x==y:return None
            return result("causal_path_count",trace,_path_count(e,x,y),choices)
    except (ValueError,KeyError,OverflowError):return None
    return None
