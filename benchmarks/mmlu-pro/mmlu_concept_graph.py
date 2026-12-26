# SPDX-License-Identifier: Apache-2.0
"""Conservative, reusable concept/feature graph independent of benchmark inputs.

Each concept is declared by a conjunction of independently observable
features.  Alternatives within each feature are synonyms, not votes.  The
graph supports explicit ontology and relation traversals, plus mechanism
identification in either direction.  Missing, negated, or ambiguous facts
never become positive evidence.  Unknown facts are not assumed false.
"""
from dataclasses import dataclass
from functools import lru_cache
import mmlu_regex_cache as re
from mmlu_model_support import clean

def _normal(s):
    return clean(s).replace("–","-").replace("—","-").replace("'", "").replace("’", "")

def _term(s):
    return re.sub(r"^(?:a|an|the)\s+", "",_normal(s)).rstrip(" :;,")

@dataclass(frozen=True)
class Concept:
    name: str
    aliases: tuple[str,...]
    parents: tuple[str,...]
    criteria: tuple[tuple[str,...],...]
    relations: tuple[tuple[str,str],...]

def concept(name, aliases="", parents="", features="", facts=""):
    """Semicolon-separated conjunction; pipe-separated explicit alternatives."""
    groups=tuple(tuple(_normal(a) for a in g.split("|") if a) for g in features.split(";") if g)
    rels=tuple(tuple(map(_term,f.split("=",1))) for f in facts.split(";") if f)
    if len(groups)<2 or any(not g for g in groups):raise ValueError("two independent feature groups required")
    if any(len(x)!=2 for x in rels):raise ValueError("typed relation required")
    return Concept(_term(name),tuple(map(_term,filter(None,aliases.split("|")))),
                   tuple(map(_term,filter(None,parents.split("|")))),groups,rels)

# A negated or counterfactual description is not a positive occurrence of a
# diagnostic mechanism. Explicit negative expressions in a declared criterion
# (e.g. no oxygen) remain available, because their polarity is represented.
_BLOCK=re.compile(r"\b(?:not|never|no|none|neither|nor|except|false|incorrect|hypothetically|rather than being|unlike|unless|didnt|doesnt|isnt|arent|wasnt|werent|could have|might have|would have)\b")
@lru_cache(maxsize=32768)
def _feature_pattern(phrase):
    # Cache only declaration text, never benchmark inputs or decisions.
    return re.compile(r"(?<![\w-])"+re.escape(phrase)+r"(?![\w-])")

def _match(desc, c):
    desc=_normal(desc)
    matches=[]
    for group in c.criteria:
        hit=None
        for phrase in sorted(group,key=len,reverse=True):
            m=_feature_pattern(phrase).search(desc)
            if m:hit=m;break
        if not hit:return None
        matches.append(hit.group())
    # Avoid reusing the exact same observation for distinct conditions.
    if len(set(matches))!=len(matches):return None
    visible=desc
    for phrase in sorted(matches,key=len,reverse=True):
        visible=_feature_pattern(phrase).sub(" ",visible)
    if _BLOCK.search(visible):return None
    return tuple(matches)

_QUESTION_TYPE=r"(?:(?:educational|psychological|developmental|behavioral|biological|chemical|physical|organizational|administrative|management|marketing|economic|computing|instructional|learning|cognitive|scientific|ecological|network|database) )?(?:term|concept|principle|process|phenomenon|mechanism|strategy|method|approach|model|theory|practice|effect|structure|system|technique|type(?: of [\w -]{1,55})?|form(?: of [\w -]{1,55})?|kind(?: of [\w -]{1,55})?|stage|property|relationship|component|category|function|explanation|classification|policy|framework|factor|feature)"
_ASK_PREFIX=r"(?:which(?: of the following)?|what)"
_RELATION={
    "function":"function","main function":"function","primary function":"function","role":"function","main role":"function",
    "purpose":"function","main purpose":"function","primary purpose":"function",
    "location":"location","site":"location","product":"product","main product":"product","end product":"product",
    "input":"input","main input":"input","substrate":"input","source":"source","domain":"domain","target":"target","opposite":"opposite",
    "unit":"unit","principal component":"component","primary component":"component","component":"component","carrier":"carrier",
}
_REL_VERBS={
    "produces":"product","generates":"product","yields":"product","uses":"input","consumes":"input","requires":"input",
    "occurs in":"location","takes place in":"location","is located in":"location","is found in":"location","targets":"target",
    "is composed of":"component","consists of":"component","is measured in":"unit","is transported by":"carrier",
}
_PAIRS={"which of the following","which","what"}

class ConceptGraph:
    def __init__(self, domain, items):
        self.domain=domain; self.items=tuple(items); self.by={c.name:c for c in items}
        if len(self.by)!=len(self.items):raise ValueError("duplicate concept")
        self.terms={}
        for c in items:
            for alias in (c.name,)+c.aliases:
                if alias in self.terms and self.terms[alias]!=c.name:raise ValueError("ambiguous concept alias "+alias)
                self.terms[alias]=c.name
        # Parent types may be external labels. Only declared edges are added.
        self.parents={c.name:tuple(self.resolve(p) for p in c.parents) for c in items}

    def resolve(self, text):
        s=_term(text)
        return self.terms.get(s,s)

    def ancestors(self, name):
        seen=set();queue=list(self.parents.get(name,()))
        while queue:
            n=queue.pop()
            if n==name:continue
            if n not in seen:
                seen.add(n);queue.extend(self.parents.get(n,()))
        return seen

    def _answer(self, choices, predicate, rule, trace, value):
        hits=[i for i,choice in enumerate(choices) if predicate(choice)]
        return (hits[0],f"{self.domain}_{rule}",trace,value) if len(hits)==1 else None

    def _identify(self, desc, choices):
        # All known concepts compete, even if a term is absent from choices.
        hits=[(c,_match(desc,c)) for c in self.items]
        true=[(c,obs) for c,obs in hits if obs]
        if len(true)!=1:return None
        c,observed=true[0]
        return self._answer(choices,lambda v:self.resolve(v)==c.name,"mechanism",
          "explicit feature conjunction: "+"; ".join(observed),c.name)

    def infer(self, question, choices):
        if not isinstance(question,str) or len(question)>1800 or len(choices)<2:return None
        q=_normal(question)
        # False null hypothesis is a named statistical state; it is not a
        # request to select the false answer. Only these phrases are exempt.
        prompt_polarity=re.sub(r"\b(?:false null hypothesis|null hypothesis is false)\b","",q)
        if re.search(r"\b(?:except|least likely|incorrect|false|not true|not correct)\b",prompt_polarity) or re.match(rf"{_ASK_PREFIX}(?: {_QUESTION_TYPE})? (?:is not|are not|does not|do not)\b",q):return None
        # Relation query from explicitly named subject; return literal node.
        m=re.fullmatch(rf"(?:what|which(?: of the following)?) (?:is|are) (?:the )?({'|'.join(sorted(_RELATION,key=len,reverse=True))}) of (.+)",q)
        if m:
            c=self.by.get(self.resolve(m[2]))
            if c:
                p=_RELATION[m[1]]; values={self.resolve(o) for k,o in c.relations if p==k}
                if values:return self._answer(choices,lambda x:self.resolve(x) in values,"relation",f"{c.name} --{p}--> "+", ".join(sorted(values)),", ".join(sorted(values)))
        m=re.fullmatch(rf"{_ASK_PREFIX}(?: {_QUESTION_TYPE})? ({'|'.join(sorted(_REL_VERBS,key=len,reverse=True))}) (.+)",q)
        if m:
            rel=_REL_VERBS[m[1]]; obj=self.resolve(m[2])
            vals={c.name for c in self.items if any(rel==r and self.resolve(o)==obj for r,o in c.relations)}
            if len(vals)==1:
                val=next(iter(vals))
                return self._answer(choices,lambda x:self.resolve(x)==val,"inverse_relation",f"{val} --{rel}--> {obj}",val)
        # Membership requires positive transitive graph evidence.
        m=re.fullmatch(rf"{_ASK_PREFIX}(?: {_QUESTION_TYPE})? (?:is|are) (?:an? |the )?(?:example|type|kind|subtype|form|member|category) of (.+)",q)
        if m:
            target=self.resolve(m[1]); matches={c.name for c in self.items if target in self.ancestors(c.name)}
            if matches:
                return self._answer(choices,lambda x:self.resolve(x) in matches,"taxonomy",f"explicit subtype path to {target}",target)
        # Definition and mechanism direction: term -> description.
        m=re.fullmatch(rf"{_ASK_PREFIX} (?:best |most accurately )?(?:describes|defines|characterizes|explains|identifies) (.+)",q)
        if not m:m=re.fullmatch(r"what (?:is|are) (.+)",q)
        if m and self.resolve(m[1]) in self.by:
            c=self.by[self.resolve(m[1])]
            return self._answer(choices,lambda x:_match(x,c) is not None,"definition",f"all independent declared features of {c.name}",c.name)
        # Description -> concept. Strict grammatical question form with
        # arbitrary variable domain, subjects and predicate word order.
        forms=(
            rf"{_ASK_PREFIX}(?: {_QUESTION_TYPE})? (?:best |most accurately )?(?:describes|defines|characterizes|refers to|represents|identifies|matches|explains) (.+)",
            rf"{_ASK_PREFIX}(?: {_QUESTION_TYPE})? (?:is|are) (?:defined as|characterized by|described as|illustrated by|exemplified by|demonstrated by) (.+)",
            rf"what (?:is|are) (?:the )?(?:term|word|name|concept|type|process|strategy|theory|mechanism) (?:for|by which|whereby|in which) (.+)",
            rf"(.+?)[.;:]\s*{_ASK_PREFIX}(?: {_QUESTION_TYPE})? (?:is (?:being )?(?:illustrated|described|used|applied|demonstrated|represented|involved)|does (?:this|the scenario|the example) (?:illustrate|describe|demonstrate|represent)|is this)",
            r"(.+?) (?:is|are) (?:called|known as|referred to as)(?: which of the following| what|:|\s*_+)?",
        )
        for f in forms:
            m=re.fullmatch(f,q)
            if m:return self._identify(re.sub(r"^(?:the following (?:description|scenario|example|situation)|this (?:description|scenario|situation)):\s*","",m[1]),choices)
        return None
