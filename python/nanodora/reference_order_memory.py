# SPDX-License-Identifier: Apache-2.0
"""Exact directed partial orders obtained from independent source statements."""
from dataclasses import dataclass
from collections import defaultdict,deque
import re
from .evidence_frames import entity,entities,sentences,Witness,norm
from .quantity_comparison_memory import attribute, parse as numeric_parse

@dataclass(frozen=True,order=True)
class Edge:
    subject:str
    relation:str
    object:str
    tense:str
    positive:bool
    witness:Witness

@dataclass(frozen=True)
class Numeric:
    subject:str
    relation:str
    quantity:object
    positive:bool
    witness:Witness
    object:str=""

@dataclass(frozen=True)
class Request:
    mode:str
    relation:str
    subjects:tuple[str,...]
    choices:tuple[str,...]
    anchor:str|None
    inverse:bool
    tense:str
    query:str

_ADJ={
 "heavier":("mass",False),"lighter":("mass",True),
 "longer":("length",False),"shorter":("length",True),
 "taller":("height",False),"shorter in height":("height",True),
 "hotter":("temperature",False),"colder":("temperature",True),
 "faster":("speed",False),"slower":("speed",True),
 "more expensive":("cost",False),"less expensive":("cost",True),
 "earlier":("event-order",True),"later":("event-order",False),
 "older":("age",False),"younger":("age",True),
}
_ADJ_ALT="|".join(map(re.escape,sorted(_ADJ,key=len,reverse=True)))
_CMP=r"greater|higher|larger|longer|less|lower|smaller|shorter"
_LESS={"less","lower","smaller","shorter"}
_ORDER=(
 (r"(.+?) (?:must |does |did )?(not )?(?:precede|precedes|preceded|occur before|occurs before|occurred before|happen before|happens before|happened before|take place before|takes place before|took place before|come before|comes before|came before) (.+)",False),
 (r"(.+?) (?:must |does |did )?(not )?(?:follow|follows|followed|occur after|occurs after|occurred after|happen after|happens after|happened after|take place after|takes place after|took place after|come after|comes after|came after) (.+)",True),
 (r"(.+?) (?:is|was) (not )?(?:before|prior to) (.+)",False),
 (r"(.+?) (?:is|was) (not )?(?:after|subsequent to) (.+)",True),
)
def _edge(a,rel,b,less,t,positive,w):
    a,b=entity(a),entity(b)
    if not a or not b or a==b or not rel:return None
    return Edge(a if less else b,rel,b if less else a,t,positive,w)

def parse(source,text):
    for s,span in sentences(text):
        if re.search(r"\b(?:during|usually|often|sometimes|generally|typically|simultaneously|no later than|no earlier than|immediately|at the time|by a factor|in this case)\b",s,re.I):continue
        w=Witness(source,span)
        if m:=re.fullmatch(rf"(.+?) (is|was) (not )?({_ADJ_ALT}) than (.+)",s,re.I):
            rel,less=_ADJ[norm(m[4])]
            row=_edge(m[1],rel,m[5],less,"event" if rel=="event-order" else norm(m[2]),not m[3],w)
        elif m:=re.fullmatch(rf"(?:the )?(.+?) of (.+?) (is|was) (not )?({_CMP}) than (?:that of |the \1 of )(.+)",s,re.I):
            row=_edge(m[2],attribute(m[1]),m[6],norm(m[5]) in _LESS,norm(m[3]),not m[4],w)
        elif m:=re.fullmatch(rf"(.+?) (has|had) (not )?(?:a )?({_CMP}) (.+?) than (.+)",s,re.I):
            row=_edge(m[1],attribute(m[5]),m[6],norm(m[4]) in _LESS,"is" if norm(m[2])=="has" else "was",not m[3],w)
        else:
            row=None
            for pattern,inverse in _ORDER:
                if m:=re.fullmatch(pattern,s,re.I):
                    row=_edge(m[1],"event-order",m[3],not inverse,"event",not m[2],w)
                    break
        if row:yield row
    # Numeric comparisons are independent witnesses; preserve dimensions.
    for r in numeric_parse(source,text):
        if re.search(r"\b(?:was|had)\b",r.witness.span,re.I):continue
        yield Numeric(r.subject,r.attribute,r.quantity,r.positive,r.witness)

def request(question,choices):
    q=norm(question).strip(" ?");es=entities(choices)
    if len(es)<2 or len(q)>450:return None
    head=r"(?:which(?: of (?:these|the following))?(?: one)?|what)"
    if m:=re.fullmatch(rf"{head}(?: (?:event|step|stage|process|action))? (?:must |does |did )?(?:occur|happen|come|take place) (before|after) (.+)",q):
        a=entity(m[2]);inverse=m[1]=="before"
        if a and a not in es:return Request("relative-order","event-order",(a,),es,a,inverse,"event",a+" before after")
    if m:=re.fullmatch(rf"{head}(?: (?:event|step|stage|process|action))? (?:must )?(precede|follow) (.+)",q):
        a=entity(m[2]);inverse=m[1]=="precede"
        if a and a not in es:return Request("relative-order","event-order",(a,),es,a,inverse,"event",a+" before after")
    if m:=re.fullmatch(rf"{head} (is|was) ({_ADJ_ALT}) than (.+)",q):
        rel,inverse=_ADJ[m[2]];a=entity(m[3])
        if a and a not in es:return Request("relative-order",rel,(a,),es,a,inverse,"event" if rel=="event-order" else m[1],a+" "+rel)
    if m:=re.fullmatch(rf"{head} (has|had) (?:a )?({_CMP}) (.+?) than (.+)",q):
        a,rel=entity(m[4]),attribute(m[3]);inverse=m[2] in _LESS
        if a and rel and a not in es:return Request("relative-order",rel,(a,),es,a,inverse,"is" if m[1]=="has" else "was",a+" "+rel)
    if m:=re.fullmatch(rf"{head} (?:event|step|stage|process|action) (?:must )?(?:come|occur|happen|take place) (first|last|earliest|latest)",q):
        return Request("extreme-order","event-order",es,es,None,m[1] in {"first","earliest"},"event","event order")
    if m:=re.fullmatch(rf"{head} (has|had) (?:the )?(highest|largest|greatest|lowest|smallest|least|longest|shortest) (.+)",q):
        rel=attribute(m[3])
        if rel:return Request("extreme-order",rel,es,es,None,m[2] in {"lowest","smallest","least","shortest"},"is" if m[1]=="has" else "was",rel+" comparison")
    return None

def _evaluate(req,rows,missing=False):
    signs=defaultdict(set);proofs=defaultdict(set)
    nums=defaultdict(list)
    for r in rows:
        if r.relation!=req.relation:continue
        if isinstance(r,Numeric):
            if req.tense=="is":nums[r.subject].append(r)
            continue
        if r.tense!=req.tense:continue
        key=(r.subject,r.object);signs[key].add(r.positive)
        if r.positive:proofs[key].add(r.witness)
    if len(signs)>512 or len(nums)>64:return () if missing else None
    known={}
    for subject,obs in nums.items():
        ps={r.quantity for r in obs if r.positive}
        ns={r.quantity for r in obs if not r.positive}
        if len(ps)>1 or ps&ns:return () if missing else None
        if ps:
            val=next(iter(ps));known[subject]=(val,{r.witness for r in obs if r.positive})
    for a,(va,wa) in known.items():
        for b,(vb,wb) in known.items():
            if a==b or va.dimension!=vb.dimension:continue
            key=a,b
            signs[key].add(va.value<vb.value)
            if va.value<vb.value:proofs[key].update(wa|wb)
    if any(len(v)>1 for v in signs.values()):return () if missing else None
    g=defaultdict(set);back=defaultdict(set)
    for (a,b),polarity in signs.items():
        if polarity=={True}:g[a].add(b);back[b].add(a)
    nodes=set(g)|set(back)
    if len(nodes)>128:return () if missing else None
    for v in sorted(nodes):
        seen=set();todo=list(g[v])
        while todo:
            u=todo.pop()
            if u==v or False in signs.get((v,u),()):return () if missing else None
            if u not in seen:seen.add(u);todo.extend(g[u])
    def reachable(anchor,reverse):
        index=back if reverse else g
        frontier=deque([anchor]);traces={anchor:set()};need=set()
        while frontier:
            a=frontier.popleft()
            if not index[a]:need.add((a,req.relation,reverse))
            for b in sorted(index[a]):
                if b not in traces:
                    edge=(b,a) if reverse else (a,b)
                    traces[b]=traces[a]|proofs[edge]
                    frontier.append(b)
        return traces,need
    if req.mode=="relative-order":
        traces,need=reachable(req.anchor,req.inverse)
        matches=[(i,traces[c]) for i,c in enumerate(req.choices) if c in traces]
    else:
        matches=[];need=set()
        for i,c in enumerate(req.choices):
            reach,more=reachable(c,not req.inverse)
            if set(req.choices)<=set(reach):
                matches.append((i,set().union(*(reach[x] for x in req.choices))))
            else:need.update(more)
    if missing:return tuple(sorted(need)) if not matches else ()
    if len(matches)!=1 or not matches[0][1]:return None
    return matches[0][0],tuple(sorted(matches[0][1]))

def select(req,observations):return _evaluate(req,observations)
def missing(req,observations):return _evaluate(req,observations,True)
