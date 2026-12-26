# SPDX-License-Identifier: Apache-2.0
"""Composed typed graph with relation-specific phrase identity."""
from functools import lru_cache
from collections import defaultdict
import re
from mmlu_r30n_kb import Knowledge,term
from mmlu_r30_graphs import GRAPHS_R30
from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
from mmlu_semantic_features import text_tokens
from mmlu_r30n_semantic_rewrite import rewrite as lexical
NOM={
"production":"produce","generation":"generate","synthesis":"synthesize","secretion":"secrete","transport":"transport","transfer":"transfer","conversion":"convert","regulation":"regulate","measurement":"measure","estimation":"estimate","calculation":"calculate","prevention":"prevent","removal":"remove","separation":"separate","absorption":"absorb","release":"release","storage":"store","allocation":"allocate","distribution":"distribute","classification":"classify","identification":"identify","evaluation":"evaluate","assessment":"assess","selection":"select","representation":"represent","interpretation":"interpret","communication":"communicate","transmission":"transmit","reduction":"reduce","increase":"increase","decrease":"decrease","stabilization":"stabilize","protection":"protect","detection":"detect","comparison":"compare","control":"control","analysis":"analyze","organization":"organize","integration":"integrate","maintenance":"maintain","development":"develop","formation":"form","coordination":"coordinate","inhibition":"inhibit","activation":"activate","amplification":"amplify","excretion":"excrete","filtration":"filter","oxidation":"oxidize","reproduction":"reproduce","digestion":"digest","prediction":"predict","migration":"migrate","replication":"replicate","translation":"translate","transcription":"transcribe","modification":"modify","reconstruction":"reconstruct"}
_NOM="|".join(map(re.escape,sorted(NOM,key=len,reverse=True)))
_CONCEPT_ROLES={"function","effect","characteristic"}
def action(s):
    s=term(s);s=re.sub(r"^(?:to |in order to |the act of |the process of )","",s)
    m=re.fullmatch(rf"({_NOM}) of (.+)",s)
    if m:s=NOM[m[1]]+" "+m[2]
    return text_tokens(lexical(s))
class Roles(Knowledge):
    def __init__(self,graphs):
        super().__init__(graphs)
        self.role_index=defaultdict(set)
        for (n,r),vals in self.facts.items():
            for v in vals:
                if r in _CONCEPT_ROLES:self.role_index[r,action(v)].add(n)
    def role_equal(self,r,a,b):
        if self.equal(a,b):return True
        if r not in _CONCEPT_ROLES:return False
        x,y=self.resolve(a),self.resolve(b)
        if not x or not y or x in self.nodes or y in self.nodes:return False
        return bool(action(x)) and action(x)==action(y)
    def role_holds(self,s,r,o):
        return any(self.role_equal(r,v,o) for v in self.values(s,r))
    def role_subjects(self,r,o):
        ns=set(self.subjects(r,o))
        if r in _CONCEPT_ROLES and self.resolve(o) not in self.nodes and self.resolve(o):
            ns.update(self.role_index.get((r,action(o)),()))
        return tuple(sorted(ns))
    def role_select(self,choices,values,r):
        vs=tuple(values)
        hits=[i for i,c in enumerate(choices) if any(self.role_equal(r,c,v) for v in vs)]
        return hits[0] if len(hits)==1 else None
@lru_cache(maxsize=1)
def kb():
    from mmlu_r31_graphs import GRAPHS_R31
    return Roles((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31))
