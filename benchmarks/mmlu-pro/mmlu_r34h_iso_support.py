# SPDX-License-Identifier: Apache-2.0
"""Typed territorial registration and explicit standards predicates."""
import re
from mmlu_knowledge_relations import KnowledgeGraph,norm,node
class SubdivisionGraph(KnowledgeGraph):
    def infer(self,question,choices):
        if not isinstance(question,str) or len(question)>1800 or len(choices)<2:return None
        q=norm(question)
        m=re.fullmatch(r"(?:what|which) (?:is|was) the (?:iso 3166-2 (?:subdivision )?code|administrative subdivision code) (?:for|of) (.+)",q)
        if m:
            s=self.resolve(m[1]);e=self.by.get(s);vals=dict(e.facts).get("code",()) if e else ()
            # Code is a literal identifier, not an alias-valued entity answer.
            indexes=[i for i,c in enumerate(choices) if node(c) in vals]
            if len(indexes)!=1:return None
            return indexes[0],self.domain+"_code",f"{s} --code--> {vals}",vals[0]
        m=re.fullmatch(r"(?:what|which) (?:is|was) the (?:administrative subdivision type|subdivision type) of (.+)",q)
        if m:
            s=self.resolve(m[1]);vals=self.values(s,"domain")
            return self._select(choices,vals,"administrative_type",f"{s} --administrative type--> {vals}") if vals else None
        m=re.fullmatch(r"which(?: of the following)? (?:administrative subdivision|region|province|state|county) (?:has|uses) (?:the )?(?:iso 3166-2 (?:subdivision )?code )?([a-z]{2}-[a-z0-9]{1,4})",q)
        if m:
            code=m[1];vals=tuple(e.name for e in self.entities if code in dict(e.facts).get("code",()))
            return self._select(choices,vals,"inverse_code",f"code {code} denotes {vals}") if vals else None
        return super().infer(question,choices)
