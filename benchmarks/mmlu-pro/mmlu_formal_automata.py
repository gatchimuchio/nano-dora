# SPDX-License-Identifier: Apache-2.0
"""Exact DFA/NFA execution with nondeterminism and epsilon closure."""
import re
from mmlu_extended_model_support import *
_REL=rf"\(\s*({ID})\s*,\s*([a-z0-9]|epsilon)\s*,\s*({ID})\s*\)"
_R=rf"\(\s*{ID}\s*,\s*(?:[a-z0-9]|epsilon)\s*,\s*{ID}\s*\)"
_RELS=rf"\[\s*(?:{_R}(?:\s*,\s*{_R})*)?\s*\]"
_ALPH=r"\[\s*[a-z0-9](?:\s*,\s*[a-z0-9])*\s*\]"

def infer(question,choices):
    # The model uses lowercase symbols and identifiers. Do not collapse
    # case-sensitive literal inputs into a different accepted word.
    if any(re.search(r"[A-Z]",x) for x in re.findall(r"[\"']([a-zA-Z0-9]*)[\"']", question)):return None
    q=" ".join(question.strip().rstrip("?.").split())
    m=re.fullmatch(rf"(dfa|nfa|deterministic finite automaton|nondeterministic finite automaton)\s*:\s*states\s*[:=]\s*({IDS})\s*;\s*alphabet\s*[:=]\s*({_ALPH})\s*;\s*start\s*[:=]\s*({ID})\s*;\s*accepting\s*[:=]\s*({IDS})\s*;\s*transitions\s*\(state,\s*symbol,\s*next\)\s*[:=]\s*({_RELS})\s*[.;]\s*(.+)",q,flags=re.I)
    if not m:return None
    try:
        if any(m[i]!=m[i].lower() for i in range(2,7)):return None
        dfa=m[1].lower() in ("dfa","deterministic finite automaton");states=ids(m[2]);alphabet=tuple(x.strip() for x in m[3][1:-1].split(","))
        start=m[4];acc=ids(m[5]);edges=re.findall(_REL,m[6]);t=m[7].lower();tr={}
        if not 1<=len(states)<=40 or len(set(states))!=len(states) or len(set(alphabet))!=len(alphabet) or len(set(acc))!=len(acc) or start not in states or not set(acc)<=set(states) or len(edges)>300:return None
        for a,s,b in edges:
            if a not in states or b not in states or (s not in alphabet and s!="epsilon") or (s=="epsilon" and dfa):return None
            tr.setdefault((a,s),set())
            if dfa and tr[a,s]:return None
            if b in tr[a,s]:return None
            tr[a,s].add(b)
        if dfa and any((a,s) not in tr for a in states for s in alphabet):return None
        def close(pts):
            done=set(pts);pending=list(done)
            while pending:
                a=pending.pop()
                for b in tr.get((a,"epsilon"),()):
                    if b not in done:done.add(b);pending.append(b)
            return done
        def run(word):
            pts=close((start,))
            for s in word:
                if s not in alphabet:raise ValueError("outside alphabet")
                pts=close({b for a in pts for b in tr.get((a,s),())})
            return pts
        target=re.fullmatch(r"(does the automaton accept|is this word accepted:|(?:find|what is) (?:the )?(?:final state after|reachable state set after)) (?:the )?(?:word )?[\"']([a-z0-9]{0,150})[\"']",t)
        if target:
            pts=run(target[2])
            trace="start epsilon closure, advance each symbol along all edges, and close again"
            if "accept" in target[1]:return yes_no("automata_accept",trace,bool(pts&set(acc)),choices)
            if "final state" in target[1] and len(pts)==1:return unique("automata_final",trace,next(iter(pts)),choices,lambda x:x)
            if "state set" in target[1]:return unique("automata_set",trace,frozenset(pts),choices,lambda x:frozenset(ids(x)))
        if t=="which word is accepted":
            hits=[]
            for i,c in enumerate(choices):
                if re.search(r"[A-Z]",c):return None
                z=re.fullmatch(r"[\"']([a-z0-9]{0,150})[\"']",clean(c))
                if not z:return None
                if run(z[1])&set(acc):hits.append(i)
            if len(hits)==1:return hits[0],"automata_language","execute the full automaton on each literal word",clean(choices[hits[0]])
    except (ValueError,TypeError,KeyError):return None
