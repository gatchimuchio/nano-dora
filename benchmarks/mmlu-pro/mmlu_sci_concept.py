# SPDX-License-Identifier: Apache-2.0
"""Independent typed-science ontology, including constrained logical joins.

A relation is warranted only by a declared positive edge (or a subtype path).
No score, item identifiers or evaluation materials are used. Absence of an
edge is not evidence of the opposite. Ambiguous or incomplete matches abstain.
"""
from functools import lru_cache
import mmlu_regex_cache as re
from mmlu_concept_graph import ConceptGraph, concept, _normal, _term, _BLOCK, _match

C=concept
_TYPES=r"(?:(?:physiological|anatomical|neurological|biochemical|genetic|ecological|geological|electrical|mechanical|chemical|immunological|biological|physical|material) )?(?:concept|term|process|phenomenon|mechanism|structure|organ|cell|tissue|gland|hormone|protein|enzyme|molecule|vitamin|mineral|nutrient|receptor|pathway|phase|property|defect|material|method|device|principle|reaction|type|factor|force|relationship|function|effect|trait|pattern|zone|layer|system|element|component|class|description|model|test|respiratory structure|blood vessel|nerve|brain structure|photoreceptor|neuron|alveolar cell|endocrine hormone|anatomical plane|synovial joint)"
_ASK=r"(?:which(?: of the following)?|what)"
_REL={
"origin":"origin", "site of production":"origin","site of synthesis":"origin",
"source":"source","location":"location","site":"location","site of action":"location",
"function":"function","main function":"function","primary function":"function","role":"function","main role":"function","primary role":"function",
"target":"target","main target":"target","receptor":"receptor","precursor":"precursor","product":"product",
"main product":"product","end product":"product","effect":"effect","major effect":"effect","primary effect":"effect",
"cause":"cause","main cause":"cause","underlying cause":"cause","characteristic":"characteristic","property":"characteristic",
"component":"component","main component":"component","constituent":"component","substrate":"input","input":"input",
"opposite":"opposite","unit":"unit","carrier":"carrier","innervation":"innervation","blood supply":"supply",
"drainage":"drainage","parent structure":"part of","part":"component","direction":"direction",
"stimulus":"stimulus","inhibitor":"inhibitor","activator":"activator","product of":"product",
}
_VERB={
"produces":"product","secretes":"product","synthesizes":"product","generates":"product","yields":"product",
"is produced by":"origin","is secreted by":"origin","is synthesized in":"origin",
"is located in":"location","is found in":"location","occurs in":"location","takes place in":"location",
"is a part of":"part of","is part of":"part of","belongs to":"part of","contains":"component","consists of":"component",
"has the function of":"function","is responsible for":"function","is involved in":"function","is used for":"function",
"causes":"effect","results in":"effect","leads to":"effect","is caused by":"cause","arises from":"cause",
"acts on":"target","targets":"target","binds to":"receptor","is activated by":"activator","is inhibited by":"inhibitor",
"uses":"input","consumes":"input","requires":"input","is derived from":"precursor","is measured in":"unit",
"has":"characteristic","is supplied by":"supply","is innervated by":"innervation","drains into":"drainage",
"is stimulated by":"stimulus","is transported by":"carrier",
}
_VERB_P="|".join(re.escape(x) for x in sorted(_VERB,key=len,reverse=True))
_REL_P="|".join(re.escape(x) for x in sorted(_REL,key=len,reverse=True))
def _evidence(desc,c):
    hits=[]; spans=[]
    for group in c.criteria:
        candidates=[]
        for phrase in group:
            candidates.extend((m.start(),m.end(),phrase) for m in _pattern(phrase).finditer(desc))
        # Non-overlap: independent features cannot use the same words twice.
        if len(candidates)>64:return None
        hits.append(candidates)
        if not candidates:return None
    budget=[2048]
    def assign(i,used):
        budget[0]-=1
        if budget[0]<0:return None
        if i==len(hits):return used
        for a,b,p in hits[i]:
            if budget[0]<0:return None
            if all(b<=x or a>=y for x,y,_ in used):
                r=assign(i+1,used+[(a,b,p)])
                if r:return r
        return None
    picked=assign(0,[])
    if not picked:return None
    visible=list(desc)
    for a,b,_ in picked:
        visible[a:b]=" "*(b-a)
    if _BLOCK.search("".join(visible)):return None
    return tuple(p for _,_,p in picked)
@lru_cache(maxsize=8192)
def _pattern(phrase):
    return re.compile(r"(?<![\w-])"+re.escape(phrase)+r"(?![\w-])")

class ScienceGraph(ConceptGraph):
    def __init__(self,domain,items):
        super().__init__(domain,items)
        self.links={c.name:tuple((r,self.resolve(o)) for r,o in c.relations) for c in items}
        concrete={x for ps in self.parents.values() for x in ps if x}
        self.type_pattern="(?:"+_TYPES+"|"+ "|".join(re.escape(x) for x in sorted(concrete,key=len,reverse=True))+")"

    def _has(self,name,rel,obj):
        if rel=="part of":
            return ("part of",obj) in self.links.get(name,())
        return (rel,obj) in self.links.get(name,())

    def _values(self,subject,rel):
        return {o for r,o in self.links.get(subject,()) if r==rel}

    def _identify(self,desc,choices,requested=None):
        desc=_normal(desc)
        hits=[]
        for c in self.items:
            if not self._type_allowed(c.name,requested):continue
            observed=_evidence(desc,c)
            if observed:hits.append((c,observed))
        if len(hits)!=1:return None
        c,observed=hits[0]
        return self._answer(choices,lambda x:self.resolve(x)==c.name,"science_mechanism",
                            "explicit non-overlapping feature conjunction: "+"; ".join(observed),c.name)

    def _forward(self,s,rel,choices):
        s=self.resolve(s); values=self._values(s,rel)
        if not values:return None
        v=", ".join(sorted(values))
        return self._answer(choices,lambda x:self.resolve(x) in values,"science_relation",s+" --"+rel+"--> "+v,v)

    def _type_allowed(self,name,requested):
        if not requested:return True
        t=self.resolve(requested)
        # Broad interrogative words do not assert a biological kind. Specific
        # types, however, require an explicit parent relation or subtype path.
        if t in {"structure","concept","term","principle","mechanism","process","phenomenon","relationship","function","description","model","type","effect","factor","property","class","category","component","system","layer","zone","method"}:return True
        t=self.resolve(re.sub(r"^(?:physiological|anatomical|neurological|biochemical|genetic|ecological|geological|electrical|mechanical|chemical|immunological|biological|physical|material) ","",requested))
        if t in {"structure","concept","term","principle","mechanism","process","phenomenon","relationship","function","description","model","type","effect","factor","property","class","category","component","system","layer","zone","method"}:return True
        return any(a==t or a.endswith(" "+t) for a in self.ancestors(name))

    def _inverse(self,clauses,choices,requested=None):
        pred=[]
        for clause in clauses:
            m=re.fullmatch(rf"({_VERB_P}) (.+)",clause)
            if not m:return None
            pred.append((_VERB[m[1]],self.resolve(m[2])))
        hits={c.name for c in self.items if self._type_allowed(c.name,requested) and all(self._has(c.name,r,o) for r,o in pred)}
        if not hits:return None
        # Every selected alternative needs positive edges for each clause.
        return self._answer(choices,lambda x:self.resolve(x) in hits,"science_relation_join",
                            "; ".join(r+"="+o for r,o in pred),", ".join(sorted(hits)))

    def infer(self,q,choices):
        if not isinstance(q,str) or len(q)>1800 or len(choices)<2:return None
        q=_normal(q)
        polarity=re.sub(r"\bincorrect base pairing\b","",q)
        if re.search(r"\b(?:except|least likely|incorrect|false|not true|not correct|none of|not one of)\b",polarity):return None
        # Definition by direct description of a known term. Non-overlap holds
        # also in definition direction (the base graph uses phrase coverage).
        m=re.fullmatch(rf"(?:{_ASK} (?:best )?(?:defines|describes|characterizes|explains|identifies)|what is) (.+)",q)
        if m and self.resolve(m[1]) in self.by:
            c=self.by[self.resolve(m[1])]
            return self._answer(choices,lambda x:_evidence(_normal(x),c) is not None,
                                "science_definition","all independent declared features of "+c.name,c.name)

        # Typed edges, subject explicitly named, both directions of inquiry.
        m=re.fullmatch(rf"{_ASK} (?:is|are) (?:the )?({_REL_P}) (?:of|for) (.+)",q)
        if m:
            p=self._forward(m[2],_REL[m[1]],choices)
            if p:return p
        m=re.fullmatch(r"where (?:is|are|does|do) (.+?)(?: located| found| occur| take place)?",q)
        if m:
            p=self._forward(m[1],"location",choices)
            if p:return p
        m=re.fullmatch(r"what (?:does|do) (.+?) (produce|secrete|synthesize|generate|yield|cause|target|use|consume|require|do)",q)
        if m:
            rel={"produce":"product","secrete":"product","synthesize":"product","generate":"product","yield":"product","cause":"effect","target":"target","use":"input","consume":"input","require":"input","do":"function"}[m[2]]
            p=self._forward(m[1],rel,choices)
            if p:return p
        m=re.fullmatch(rf"{_ASK} (?:causes|produces|secretes|synthesizes) (.+)",q)
        if m:
            v=q.split(" ",1)[1].split(" ",1)[0]
            if v=="causes":
                p=self._forward(m[1],"cause",choices)
                if p:return p
        # Conjunction splits only where the next segment is a relation verb.
        m=re.fullmatch(rf"{_ASK}(?: ({self.type_pattern}))? ((?:{_VERB_P}) .+)",q)
        if m and not _BLOCK.search(m[2]):
            clauses=re.split(rf"\s+and\s+(?=(?:{_VERB_P}) )",m[2])
            return self._inverse(clauses,choices,m[1])

        # New domain types, scenario-first forms, and nominal definition.
        for f in (
            rf"{_ASK}(?: ({self.type_pattern}))? (?:best |most accurately )?(?:describes|defines|characterizes|refers to|represents|identifies|matches|explains) (.+)",
            rf"{_ASK}(?: ({self.type_pattern}))? (?:is|are) (?:defined as|characterized by|described as|illustrated by|exemplified by|demonstrated by) (.+)",
        ):
            m=re.fullmatch(f,q)
            if m:return self._identify(m[2],choices,m[1])
        m=re.fullmatch(rf"(.+?)[.;:]\s*{_ASK}(?: ({self.type_pattern}))? (?:is (?:being )?(?:illustrated|described|used|applied|demonstrated|represented|involved)|does (?:this|the scenario|the example) (?:illustrate|describe|demonstrate|represent)|is this)",q)
        if m:return self._identify(m[1],choices,m[2])
        for f in (
            rf"what (?:is|are) (?:the )?(?:term|name|concept|type|process|mechanism|phenomenon) (?:for|by which|whereby|in which) (.+)",
            r"(.+?) (?:is|are) (?:called|known as|referred to as)(?: which of the following| what|:|\s*_+)?",
        ):
            m=re.fullmatch(f,q)
            if m:return self._identify(m[1],choices)
        return super().infer(q,choices)
