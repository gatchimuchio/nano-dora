# SPDX-License-Identifier: Apache-2.0
"""Directed causal-path witnesses; no inference of total effects or causation from association."""
from collections import defaultdict, deque
from dataclasses import dataclass
import re
from .evidence_frames import entity, entities, norm, sentences, Witness

@dataclass(frozen=True, order=True)
class Edge:
    subject:str
    relation:str
    object:str
    positive:bool
    witness:Witness

@dataclass(frozen=True)
class Request:
    mode:str
    anchors:tuple[str,...]
    choices:tuple[str,...]
    relation:str
    query:str

_QUALIFIER=re.compile(r"\b(?:often|sometimes|usually|typically|generally|always|rarely|potentially|possibly|contributes?|associated|correlated|indirectly|directly|only|necessarily|sufficient|necessary|usually|never|not)\b",re.I)
_FORMS=(
    (r"(.+?) (?:causes?|leads? to|results? in|gives? rise to) (.+)",False,"causal-present",True),
    (r"(.+?) (?:is|are) caused by (.+)",True,"causal-present",True),
    (r"(.+?) results? from (.+)",True,"causal-present",True),
    (r"(.+?) (?:does|do) not (?:cause|lead to|result in|give rise to) (.+)",False,"causal-present",False),
    (r"(.+?) (?:is|are) not caused by (.+)",True,"causal-present",False),
    (r"(.+?) (?:caused|led to|resulted in|gave rise to) (.+)",False,"causal-past",True),
    (r"(.+?) (?:was|were) caused by (.+)",True,"causal-past",True),
    (r"(.+?) resulted from (.+)",True,"causal-past",True),
    (r"(.+?) did not (?:cause|lead to|result in|give rise to) (.+)",False,"causal-past",False),
    (r"(.+?) (?:was|were) not caused by (.+)",True,"causal-past",False),
)

def parse(source,text):
    for line,span in sentences(text):
        for pattern,reverse,relation,positive in _FORMS:
            m=re.fullmatch(pattern,line,re.I)
            if not m:continue
            a,b=map(entity,m.groups())
            if a and b and a!=b and not any(_QUALIFIER.search(v) or re.search(r"\b(?:cause[sd]?|leads?|led|results?|resulted)\b",v) for v in (a,b)):
                yield Edge(b if reverse else a,relation,a if reverse else b,positive,Witness(source,span))
                break

def request(question,choices):
    q=norm(question).strip(" ?");cs=entities(choices)
    if len(cs)<2:return None
    h=r"which(?: of (?:the following|these))?(?: one)?(?: (?:variable|factor|event|entity|condition|process|node))?"
    patterns=(
        ("causal-intermediate",rf"{h} (?:lies|is) on (?:a|the) (?:directed )?causal (?:path|chain) from (.+?) to (.+)","causal-present"),
        ("causal-intermediate",rf"{h} (?:is|acts as) (?:an?|the) (?:intermediate|mediator) (?:in|on) (?:a|the) causal (?:path|chain) from (.+?) to (.+)","causal-present"),
        ("causal-intermediate",rf"{h} (?:lay|was) on (?:a|the) (?:directed )?causal (?:path|chain) from (.+?) to (.+)","causal-past"),
        ("common-cause",rf"{h} is (?:a|the) common cause of (?:both )?(.+?) and (.+)","causal-present"),
        ("common-effect",rf"{h} is (?:a|the) common effect of (?:both )?(.+?) and (.+)","causal-present"),
        ("common-cause",rf"{h} was (?:a|the) common cause of (?:both )?(.+?) and (.+)","causal-past"),
        ("common-effect",rf"{h} was (?:a|the) common effect of (?:both )?(.+?) and (.+)","causal-past"),
    )
    for mode,pattern,rel in patterns:
        if m:=re.fullmatch(pattern,q):
            a,b=map(entity,m.groups())
            if a and b and a!=b and not {a,b}&set(cs):
                return Request(mode,(a,b),cs,rel,a+" "+b+" causal relation")
    return None

def _graph(req,observations):
    pos=defaultdict(set);neg=set()
    rows=tuple(r for r in observations if r.relation==req.relation)
    if len(rows)>512:return None
    for r in rows:
        k=(r.subject,r.object)
        if r.positive:pos[k].add(r.witness)
        else:neg.add(k)
    forward=defaultdict(set);backward=defaultdict(set)
    for a,b in pos:
        forward[a].add(b);backward[b].add(a)
    return pos,neg,forward,backward

def _paths(start,adj):
    # Reachability with a deterministic shortest simple path from the anchor.
    found={start:()};todo=deque([start])
    while todo:
        u=todo.popleft()
        for v in sorted(adj[u]):
            if v not in found:
                found[v]=(*found[u],(u,v));todo.append(v)
    return found

def _acyclic(nodes,edges):
    adj=defaultdict(set);indegree={a:0 for a in nodes}
    for a,b in edges:
        if a in nodes and b in nodes:
            adj[a].add(b);indegree[b]+=1
    todo=deque(a for a,v in indegree.items() if not v)
    seen=0
    while todo:
        a=todo.popleft();seen+=1
        for b in adj[a]:
            indegree[b]-=1
            if not indegree[b]:todo.append(b)
    return seen==len(nodes)

def select(req,observations):
    if req is None:return None
    g=_graph(req,observations)
    if g is None:return None
    pos,neg,forward,backward=g
    a,b=req.anchors
    hits=[]
    if req.mode=="causal-intermediate":
        left,right=_paths(a,forward),_paths(b,backward)
        region=set(left)&set(right)
        if not _acyclic(region,pos) or any(x in region and y in region for x,y in set(pos)&neg):
            return None
        for i,c in enumerate(req.choices):
            if c in region-{a,b}:
                edges=(*left[c],*((v,u) for u,v in right[c]))
                if len(edges)>12:continue
                hits.append((i,tuple(sorted(set().union(*(pos[e] for e in edges))))))
    else:
        for i,c in enumerate(req.choices):
            edges=((c,a),(c,b)) if req.mode=="common-cause" else ((a,c),(b,c))
            if any(e in pos and e in neg for e in edges):return None
            if all(e in pos for e in edges):
                hits.append((i,tuple(sorted(set().union(*(pos[e] for e in edges))))))
    return hits[0] if len(hits)==1 else None

def missing(req,observations):
    if req is None:return ()
    g=_graph(req,observations)
    if g is None:return ()
    _,_,forward,backward=g
    a,b=req.anchors
    if req.mode!="causal-intermediate":return ()
    # Extend anchored paths only, never external queries over choices.
    left,right=_paths(a,forward),_paths(b,backward)
    return tuple(sorted({(v,req.relation,False) for v,p in left.items() if len(p)<6}
                  |{(v,req.relation,True) for v,p in right.items() if len(p)<6}))
