# SPDX-License-Identifier: Apache-2.0
"""Bounded explicit propositional prose; no real-world assumptions."""
import re
from mmlu_model_support import clean
from mmlu_r31n_logic_ast import variables,truth,worlds
RESERVED=r"\b(?:all|every|each|none|some|any|most|few|many|no one|unless|only if|if|then|iff|and|or|either|neither|nor|not both|always|sometimes|might|may|must|should|possibly|probably)\b"
WORD=r"[a-z][a-z0-9'-]*"
SUB=rf"(?:the |a |an )?{WORD}(?: {WORD}){{0,4}}"
PRED=rf"{WORD}(?: {WORD}){{0,6}}"
def neg(t):return ("not",t)
def atom(s):
    s=s.strip()
    if s in ("true","false"):return ("const",s=="true")
    if re.search(RESERVED,s):return None
    m=re.fullmatch(rf"({SUB}) (is|are|was|were|has|have|can|will) (not )?({PRED})",s)
    if m:
        subject,verb,n,p=m.groups()
        if subject.startswith(("a ","an ")) or " not " in subject or " not " in p or p.startswith("not "):return None
        t=("var",re.sub(r"^the ","",subject)+" "+verb+" "+p)
        return neg(t) if n else t
    m=re.fullmatch(r"[a-z][a-z0-9_]{0,14}",s)
    if m:return ("var",s)
    return None
def enclosed(s):
    if not s.startswith("(") or not s.endswith(")"):return False
    depth=0
    for i,c in enumerate(s):
        depth+=(c=="(")-(c==")")
        if depth<0 or (not depth and i<len(s)-1):return False
    return depth==0
def positions(s,needle):
    depth=0;out=[]
    for i,c in enumerate(s):
        if c=="(":depth+=1
        elif c==")":depth-=1
        elif depth==0 and s.startswith(needle,i):out.append(i)
        if depth<0:return ()
    return tuple(out) if depth==0 else ()
def parse(raw,depth=0):
    if depth>18 or len(raw)>900:return None
    s=clean(raw).strip(" ,;")
    if not s:return None
    while enclosed(s):s=s[1:-1].strip()
    for p in ("it is not the case that ","not "):
        if s.startswith(p):
            rest=s[len(p):]
            if p=="not " and not enclosed(rest) and any(positions(rest,x) for x in (" and "," or "," if "," iff "," unless ")):return None
            t=parse(rest,depth+1);return neg(t) if t else None
    if s.startswith("if "):
        ps=positions(s," then ")
        if len(ps)!=1:return None
        i=ps[0];a=parse(s[3:i].strip(" ,"),depth+1);b=parse(s[i+6:],depth+1)
        return ("imp",a,b) if a and b else None
    for sep,op,rev in ((" if and only if ","iff",False),(" iff ","iff",False),(" only if ","imp",False),(" if ","imp",True),(" unless ","or",False)):
        ps=positions(s,sep)
        if len(ps)==1:
            i=ps[0];a=parse(s[:i],depth+1);b=parse(s[i+len(sep):],depth+1)
            if not a or not b:return None
            return (op,b,a) if rev else (op,a,b)
        if len(ps)>1:return None
    xor=s.endswith(", but not both") or s.endswith(" but not both")
    if xor:s=re.sub(r",? but not both$","",s)
    if s.startswith("either "):s=s[7:]
    if s.startswith("both "):s=s[5:]
    if s.startswith("neither "):
        s=s[8:];ps=positions(s," nor ")
        if len(ps)!=1:return None
        i=ps[0];a=parse(s[:i],depth+1);b=parse(s[i+5:],depth+1)
        return ("and",neg(a),neg(b)) if a and b else None
    ands=positions(s," and ");ors=positions(s," or ")
    if ands and ors:return None
    if xor and not ors:return None
    sep,locs,op=(" and ",ands,"and") if ands else (" or ",ors,"xor" if xor else "or")
    if locs:
        if xor and len(locs)!=1:return None
        parts=[];start=0
        for i in locs:parts.append(s[start:i]);start=i+len(sep)
        parts.append(s[start:])
        nodes=[parse(x,depth+1) for x in parts]
        if None in nodes:return None
        t=nodes[0]
        for x in nodes[1:]:t=(op,t,x)
        return t
    return atom(s)
def parse_premises(raw):
    parts=re.split(r"\s*[.;]\s*",raw.strip(" .;"))
    ts=tuple(parse(x) for x in parts)
    return ts if 1<=len(ts)<=16 and None not in ts else ()
def consistent_worlds(premises,others=()):
    return tuple(w for w in worlds((*premises,*others)) if all(truth(t,w) for t in premises))
