# SPDX-License-Identifier: Apache-2.0
"""Independent domain knowledge as typed, inspectable relations and criteria.

No benchmark text is stored. The same declarative domain can answer multiple
directions of a relation or independently identify a concept. Incomplete or
ambiguous witnesses abstain; only positive assertions are made.
"""
from dataclasses import dataclass
import mmlu_regex_cache as re
from mmlu_concept_graph import ConceptGraph, concept
from mmlu_model_support import clean

_ADJECTIVE = (
    "historical|world historical|artistic|architectural|literary|rhetorical|"
    "religious|theological|ethical|philosophical|linguistic|grammatical|"
    "legal|international legal|political|sociological|geographical|geographic|"
    "anthropological|economic historical|cultural|demographic|musical"
)
def norm(s):
    return " ".join(clean(s).replace("’","'").replace("–","-").replace("—","-").split())

def node(s):
    return re.sub(r"^(?:a|an|the) ", "", norm(s)).strip(" ,;:")

@dataclass(frozen=True)
class RelationNode:
    name: str
    aliases: tuple
    facts: tuple

def entity(name, aliases="", **facts):
    return RelationNode(node(name),tuple(node(x) for x in aliases.split("|") if x),
        tuple((k, tuple(node(p) for p in v.split("|") if p)) for k,v in facts.items()))

# Each grammar binds exactly one typed relation to a named subject.
ASK = r"(?:what|which(?: of the following)?)"
FORWARD = (
    (r"(?:who (?:wrote|authored|composed|painted|designed|sculpted)|"+ASK+r" (?:author|writer|artist|composer|architect|sculptor) (?:wrote|created|designed|composed|painted|sculpted)) (.+)", "creator"),
    (r"(?:who (?:is|was) the (?:author|writer|creator|artist|composer|architect) of) (.+)", "creator"),
    (r"(?:what|which) (?:country|region|continent) (?:is|was) (.+) (?:located in|situated in|found in)", "location"),
    (r"where (?:is|was|are|were) (.+) (?:located|situated|found)", "location"),
    (r"(?:what|which) (?:country|region|continent) (?:contains|includes) (.+)", "location"),
    (r"(?:what|which) (?:is|was) (?:the )?capital (?:city )?of (.+)", "capital"),
    (r"(?:what|which) (?:is|was) the (?:seat|headquarters) of (.+)", "seat"),
    (r"(?:what|which) (?:is|was) the (?:dominant|principal|original) language of (.+)", "language"),
    (r"in which language (?:was|is) (.+?) (?:originally )?written", "language"),
    (r"(?:what|which) (?:is|was) the (?:chronological period|historical period|era) of (.+)", "era"),
    (r"(?:what|which) (?:is|was) the (?:style|artistic movement|literary movement|genre|medium) of (.+)", "genre"),
    (r"(?:what|which) (?:is|was) the (?:main |principal )?(?:purpose|function|role) of (.+)", "function"),
    (r"(?:what|which) (?:is|was) the (?:subject|area|domain) of (.+)", "domain"),
    (r"(?:which|what) (?:religion|religious tradition|religious community|tradition) (?:is|was) (.+) (?:associated with|a sacred text of|a text of|part of)", "domain"),
    (r"in (?:what|which) (?:religion|religious tradition|tradition) (?:is|was) (.+) (?:a sacred text|a holy text|scripture)", "domain"),
    (r"(?:what|which) (?:is|was) the (?:family|language family) of (.+)", "family"),
    (r"(?:what|which) (?:is|was) the (?:origin|place of origin) of (.+)", "origin"),
    (r"(?:where did|in (?:what|which) (?:country|region) did) (.+) (?:originate|begin|emerge|develop)", "origin"),
    (r"(?:what|which) (?:is|was) the (?:founder|originator) of (.+)", "founder"),
    (r"who (?:founded|established|originated) (.+)", "founder"),
    (r"(?:what|which) (?:is|was) the (?:year|date) of (.+)", "year"),
    (r"(?:in (?:what|which) year did|when did) (.+) (?:occur|happen|take place)", "year"),
    (r"(?:in (?:what|which) year was|when was) (.+) (?:signed|published|founded|established|issued|adopted|created)", "year"),
    (r"(?:in (?:what|which) year did|when did) (.+) (?:begin|start)", "start_year"),
    (r"(?:in (?:what|which) year did|when did) (.+) (?:end|finish)", "end_year"),
    (r"(?:what|which) (?:is|was) the (?:start|starting|beginning) year of (.+)", "start_year"),
    (r"(?:what|which) (?:is|was) the (?:end|ending) year of (.+)", "end_year"),
    (r"(?:what|which) (?:is|was) the (?:consequence|result|effect) of (.+)", "effect"),
)
INVERSE = (
    (r"which(?: of the following)? (?:work|book|novel|play|poem|painting|sculpture|building|opera|treatise|literary work|artwork) (?:was written|was composed|was painted|was created|was designed|was sculpted|was authored) by (.+)", "creator"),
    (r"which(?: of the following)? (?:country|state|nation) has (.+) as (?:its )?capital", "capital"),
    (r"which(?: of the following)? (?:country|city|region|landmark|river|lake|mountain|desert|organization|institution) (?:is|was) located in (.+)", "location"),
    (r"which(?: of the following)? (?:artistic movement|literary movement|school|style|movement|tradition) (?:originated|began|emerged|developed) in (.+)", "origin"),
    (r"which(?: of the following)? (?:event|document|treaty|declaration|institution|organization) (?:occurred|took place|was issued|was adopted|was signed|was founded|was established) in (.+)", "year"),
    (r"which(?: of the following)? (?:text|scripture|sacred text|religious text) (?:is|was) associated with (.+)", "domain"),
    (r"which(?: of the following)? (?:organization|international organization|institution|international institution|international court|court) (?:has its (?:seat|headquarters) in|is headquartered in|is seated in) (.+)", "seat"),
    (r"(?:what|which(?: of the following)?) (?:event|historical event) (?:began|started) in (.+)", "start_year"),
    (r"(?:what|which(?: of the following)?) (?:event|historical event) (?:ended|finished) in (.+)", "end_year"),
)
FORWARD=tuple((re.compile(p),r) for p,r in FORWARD)
INVERSE=tuple((re.compile(p),r) for p,r in INVERSE)

class KnowledgeGraph:
    def __init__(self,domain,concepts=(),entities=()):
        self.domain=domain
        self.concepts=ConceptGraph(domain,tuple(concepts))
        self.items=self.concepts.items
        self.entities=tuple(entities)
        self.terms={}
        self.by={}
        for e in self.entities:
            if e.name in self.by:raise ValueError("duplicate entity "+e.name)
            self.by[e.name]=e
            for key in (e.name,*e.aliases):
                if key in self.terms and self.terms[key]!=e.name:raise ValueError("ambiguous entity "+key)
                self.terms[key]=e.name
            if any(not vals for _r,vals in e.facts):raise ValueError("empty relation")
    def resolve(self,text):
        s=node(text)
        return self.terms.get(s,s)
    def values(self,subject,relation):
        ent=self.by.get(self.resolve(subject))
        if ent is None:return ()
        return tuple(self.resolve(v) for r,vs in ent.facts if r==relation for v in vs)
    def _select(self,choices,values,rule,trace):
        vals=set(values)
        indexes=[i for i,c in enumerate(choices) if self.resolve(c) in vals]
        if len(indexes)!=1:return None
        return indexes[0],self.domain+"_"+rule,trace,"; ".join(sorted(vals))
    def _year(self,subject):
        vals=self.values(subject,"year")
        if len(vals)==1 and re.fullmatch(r"[1-9][0-9]{0,3}(?: bc| bce| ad| ce)?",vals[0]):
            v=vals[0]; year=int(v.split()[0]); return -year if v.endswith(("bc","bce")) else year
        return None
    def infer(self,question,choices):
        if not isinstance(question,str) or len(question)>1800 or len(choices)<2:return None
        q=norm(question)
        # Only domain adjectives are transparent, never negation, comparative,
        # tense or a condition. This extends the older grammar without editing it.
        cq=re.sub(r"(?<=which )(?:"+_ADJECTIVE+r") (?=(?:term|concept|principle|process|phenomenon|mechanism|strategy|method|approach|model|theory|practice|effect|structure|system|technique|type|form|stage|property|relationship|component|category|function|explanation|classification|policy|framework|factor|feature|device)\b)","",q)
        cq=re.sub(r"(?<=which of the following )(?:"+_ADJECTIVE+r") (?=(?:term|concept|principle|process|phenomenon|mechanism|strategy|method|approach|model|theory|practice|effect|structure|system|technique|type|form|stage|property|relationship|component|category|function|explanation|classification|policy|framework|factor|feature|device)\b)","",cq)
        cq=re.sub(r"^(which(?: of the following)?) device\b",r"\1 technique",cq)
        x=self.concepts.infer(cq,choices)
        if x is not None:return x
        # A relation answer is allowed only when a complete, affirmative
        # query matches. There is no substring classification of entities.
        if re.search(r"\b(?:not|never|except|least|false|incorrect)\b",q):return None
        for pattern,relation in FORWARD:
            m=pattern.fullmatch(q)
            if m:
                s=self.resolve(m[1]); vals=self.values(s,relation)
                if vals:
                    return self._select(choices,vals,"relation",f"{s} --{relation}--> "+", ".join(vals))
        for pattern,relation in INVERSE:
            m=pattern.fullmatch(q)
            if m:
                obj=self.resolve(m[1]); vals=tuple(e.name for e in self.entities if obj in self.values(e.name,relation))
                if vals:return self._select(choices,vals,"inverse",f"{relation}={obj}; positive nodes: "+", ".join(vals))
        # Ordering requires that every alternative possess a known point year.
        # Bare periods and intervals without a point are not guessed.
        m=re.fullmatch(r"which(?: of the following)? (?:event|document|treaty|declaration) (?:occurred|happened|was adopted|was signed|was published) (first|earliest|last|latest)",q)
        if m:
            dates=[self._year(c) for c in choices]
            if None in dates:return None
            target=(min if m[1] in ("first","earliest") else max)(dates)
            indexes=[i for i,d in enumerate(dates) if d==target]
            if len(indexes)==1:
                trace="calendar order: "+", ".join(f"{self.resolve(c)}={d}" for c,d in sorted(zip(choices,dates),key=lambda x:(x[1],self.resolve(x[0]))))
                return indexes[0],self.domain+"_chronology",trace,str(target)
        return None

def concept_rows(table):
    """Human-authored domain vocabulary: name, aliases, parent, features, relations."""
    rows=[]
    for line in table.strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):continue
        fields=line.split("~")
        if len(fields)!=5:raise ValueError("invalid concept declaration "+line)
        rows.append(concept(*(f.strip() for f in fields)))
    return tuple(rows)

def entity_rows(table):
    """Typed knowledge records: name, aliases, key=value relations."""
    rows=[]
    for line in table.strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):continue
        fields=line.split("~")
        if len(fields)!=3:raise ValueError("invalid entity declaration "+line)
        relations=dict(f.strip().split("=",1) for f in fields[2].split(";") if f.strip())
        rows.append(entity(fields[0].strip(),fields[1].strip(),**relations))
    return tuple(rows)
