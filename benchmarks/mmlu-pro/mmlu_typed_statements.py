# SPDX-License-Identifier: Apache-2.0
"""Verify explicit concept assertions; false requires contradictory evidence."""
import re
from mmlu_model_support import clean
from mmlu_semantic_queries import project,_REL,_REL_VERB
from mmlu_ontology_registry import ontology,extended_ontology
_REL_PAT="|".join(map(re.escape,sorted(_REL,key=len,reverse=True)))
_VERB_PAT="|".join(map(re.escape,sorted(_REL_VERB,key=len,reverse=True)))
_NEG_VERBS={"produce":"product","generate":"product","yield":"product","use":"input","consume":"input","require":"input",
            "occur in":"location","take place in":"location","target":"target","contain":"component","come from":"source",
            "serve to":"function","originate from":"source"}
_NV="|".join(map(re.escape,sorted(_NEG_VERBS,key=len,reverse=True)))

def _evidence(g,node,text):
    q=clean(text)
    # Named subject, or explicitly coreferential pronoun in a question
    # that already identifies the sole subject.
    label=r"(?:it|this (?:process|concept|term|mechanism|structure|system))"
    def bound(s):return g.known(s)==node or re.fullmatch(label,s) is not None
    m=re.fullmatch(rf"(?:the )?({_REL_PAT}) of (.+?) (?:is|are) (not )?(.+)",q)
    if m and bound(m[2]):
        vals=g.values(node,_REL[m[1]])
        if any(g.value_equal(m[4],v) for v in vals):return not bool(m[3]),f"{node} --{_REL[m[1]]}--> {m[4]}"
        return None
    m=re.fullmatch(rf"(.+?) (?:does|do) not ({_NV}) (.+)",q)
    if m and bound(m[1]):
        vals=g.values(node,_NEG_VERBS[m[2]])
        if any(g.value_equal(m[3],v) for v in vals):return False,f"contradicted explicit {node} relation {m[2]} {m[3]}"
        return None
    m=re.fullmatch(rf"(.+?) ({_VERB_PAT}) (.+)",q)
    if m and bound(m[1]):
        vals=g.values(node,_REL_VERB[m[2]])
        if any(g.value_equal(m[3],v) for v in vals):return True,f"{node} --{_REL_VERB[m[2]]}--> {m[3]}"
        return None
    m=re.fullmatch(r"(.+?) (?:is|are) (not )?(?:an? |the )?(?:type |form |kind |example |subtype |member )?of (.+)",q)
    if not m:m=re.fullmatch(r"(.+?) (?:is|are) (not )?(?:an? |the )?(.+)",q)
    if m and bound(m[1]):
        target=g.resolve(m[3])
        if target==node or (target and g.ancestor_path(node,target)):
            return not bool(m[2]),f"explicit membership {node} -> {target}"
        if g.describes(m[3],node,full=True):
            return not bool(m[2]),f"explicit defining features of {node}"
    return None

def _infer(question,choices,g):
    q=project(question)
    if q is None or q.mode!="statement":return None
    node=g.known(q.target)
    if node is None:return None
    observations=[_evidence(g,node,c) for c in choices]
    hits=[i for i,o in enumerate(observations) if o is not None and o[0]==q.polarity]
    if len(hits)!=1:return None
    i=hits[0];return i,"ontology_statement_truth",observations[i][1],str(q.polarity).lower()

def infer(question,choices):
    p=_infer(question,choices,ontology())
    return p if p is not None else _infer(question,choices,extended_ontology())
