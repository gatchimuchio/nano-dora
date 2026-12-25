# SPDX-License-Identifier: Apache-2.0
"""Source-bound definitions, with explicit endpoint roles.

Definition names and typed descriptions are independent observations. The
parser accepts a limited relation grammar; it does not rate lexical overlap or
treat a candidate naming an entity as evidence. No domain facts are embedded.
"""
from dataclasses import dataclass
from collections import defaultdict
import re
import unicodedata
from minidora.模型 import 関係寄与

_SCOPE=re.compile(r"\b(?:not|except|incorrect|false|least|unless|only|never|usually|typically|"
                  r"may|might|would|could|sometimes|approximately|or|either|neither|"
                  r"hypothetical|example|formerly|previously|poorly|rather than)\b",re.I)
_NAMES=r"(?:term|name|concept|principle|process|phenomenon|mechanism|strategy|effect)"
_DEF=r"(?:defined as|known as|called|referred to as|termed|named)"
_TERM=r"[\w][\w '’/-]{0,100}"
_CHANGE=r"(?:change|changes|changed|changing|conversion|convert|converts|converted|converting|transformation|transform|transforms|transformed|transforming|transition|transitions|turns|turning)"
_TRANS=r"(?:transfer|transfers|transferred|transferring|transport|transports|transported|transporting|movement|moves|moving)"
_GENERIC=r"(?:the |a |an )?(?:process (?:of |by which |in which )?|act of |phenomenon (?:of |in which )?)?"
_WORDS=re.compile(r"[\w]+(?:[-'][\w]+)*",re.UNICODE)

def _norm(s):
    return " ".join(unicodedata.normalize("NFKC",s).casefold().replace("’","'").strip().strip(".?:").split())

def _term(s):
    v=re.sub(r"^(?:the|a|an) ","",_norm(s))
    if not re.fullmatch(_TERM,v) or _SCOPE.search(v) or re.search(r"\b(?:is|are|were|was|and|which|who|that|if|unless)\b",v):
        return None
    return v

def _endpoint(s):
    s=re.sub(r"^(?:the|a|an) ","",_norm(s))
    # Grammatical adjectival state forms; not scientific facts.
    s=re.sub(r"\bgaseous state\b","gas",s)
    s=re.sub(r"\b(gas|liquid|solid) state\b",r"\1",s)
    if s=="gaseous":s="gas"
    if not re.fullmatch(r"[\w][\w -]{0,95}",s) or _SCOPE.search(s) or re.search(r"\b(?:and|with|by|from|into|to|when|while|upon|that|which|who|is|are|be|its|it|their|they|if|after|before|during|directly|indirectly|without|via|as|in|on)\b",s):
        return None
    return s

def _quantity_endpoint(text):
    # A measurement definition must bind a complete named quantity. Do not
    # interpret a nested formula, quantifier or comparative phrase as one.
    value=_endpoint(text)
    if value is None or re.search(r"\b(?:plus|minus|divided|multiplied|per|ratio|quotient|"
            r"product|sum|difference|subtracting|adding|dividing|multiplying|"
            r"minimum|maximum|between|greater|less|each|all|any|every)\b",value):
        return None
    return value


@dataclass(frozen=True,order=True)
class Description:
    relation:str
    fields:tuple[str,...]

def _quantity_description(text):
    """Normalize only explicitly named arithmetic relationships.

    The source and requested description must establish identical operands
    and operations. No domain constant or definition name is stored.
    """
    prefix=r"(?:the |a |an )?"
    for pattern,relation,reverse,commutative in (
        (r"ratio of (.+?) to (.+)","ratio",False,False),
        (r"quotient (?:obtained )?by dividing (.+?) by (.+)","ratio",False,False),
        (r"(.+?) per unit (.+)","ratio",False,False),
        (r"sum of (.+?) and (.+)","sum",False,True),
        (r"sum (?:obtained )?by adding (.+?) (?:and|to) (.+)","sum",False,True),
        (r"product of (.+?) and (.+)","product",False,True),
        (r"product (?:obtained )?by multiplying (.+?) by (.+)","product",False,True),
        (r"difference (?:obtained )?by subtracting (.+?) from (.+)","difference",True,False),
    ):
        m=re.fullmatch(prefix+pattern,text)
        if not m:
            continue
        a,b=map(_quantity_endpoint,m.groups())
        if not a or not b:
            return None
        pair=(b,a) if reverse else (a,b)
        # Only mathematical sums and products are commutative. Preserve
        # numerator/denominator and minuend/subtrahend order without fail.
        return Description(relation,tuple(sorted(pair)) if commutative else pair)
    return None


def describe(text):
    s=_norm(text)
    if not 1<=len(s)<=350 or _SCOPE.search(s) or re.search(r"[?!;:\n]|[\"“”]",s):
        return None
    if m:=re.fullmatch(_GENERIC+_CHANGE+r" (?:of )?(?:from )?(.+?) (?:into|to) (.+)",s):
        a,b=map(_endpoint,m.groups())
        if a and b and a!=b:return Description("change",(a,b))
    if m:=re.fullmatch(_GENERIC+r"(.+?) "+_CHANGE+r" (?:into|to) (.+)",s):
        a,b=map(_endpoint,m.groups())
        if a and b and a!=b:return Description("change",(a,b))
    if m:=re.fullmatch(_GENERIC+_TRANS+r" (?:of )?(.+?) from (.+?) to (.+)",s):
        a,b,c=map(_endpoint,m.groups())
        if all((a,b,c)) and b!=c:return Description("transfer",(a,b,c))
    if quantity:=_quantity_description(s):
        return quantity
    from .compositional_definition import compositional_description
    if composition:=compositional_description(s,_endpoint,_quantity_endpoint):
        return Description(*composition)
    from .concept_description import describe_concept
    if concept:=describe_concept(s):
        return Description(*concept)
    # Preserve the complete ordered definition; articles may be normalized
    # only at its beginning. No noun-subset, stemming, or token score.
    if re.fullmatch(r"[\w '(),/-]+",s) and len(s.split())>=4 and not re.search(r"\b(?:if|while|when|since|because|according to|this|these|those|it|they|its|their)\b",s):
        exact=re.sub(r"^(?:the|a|an) ","",s)
        return Description("definition",(exact,))
    return None

@dataclass(frozen=True,order=True)
class Definition:
    term:str
    description:Description
    source:str
    span:str
    positive:bool=True

def parse_definitions(source,text):
    if not isinstance(text,str) or len(text)>120000 or re.search(r'["“”]|\b(?:fictional|hypothetical|suppose|imagine)\b',text,re.I):
        return ()
    out=[]
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+",text):
        raw=raw.strip()
        if not raw or raw.endswith(("?","!")):continue
        s=raw.rstrip(".")
        # Explicit alternate names, not inferred acronym expansions. In a
        # compound glossary label only the actual named relation is retained.
        # Both spellings and the originating span must be present.
        pairs=[]
        alias=re.fullmatch(r"("+_TERM+r")\s+(?:is|are)\s+(not\s+)?(?:also known as|also called|also referred to as|an alternative name for)\s+("+_TERM+r")",s,re.I)
        labelled=re.fullmatch(r"("+_TERM+r")\s*\(\s*(?:also known as|also called|also referred to as)\s+("+_TERM+r")\s*\)\s*(?::|is|are)\s*(.+)",s,re.I)
        if alias:
            left,right=_term(alias[1]),_term(alias[3])
            if left and right and left!=right:
                out.append(Definition(left,Description("concept:alias",(right,)),source,raw,not bool(alias[2])))
        if labelled:
            left,right=_term(labelled[1]),_term(labelled[2])
            if left and right and left!=right:
                out.append(Definition(left,Description("concept:alias",(right,)),source,raw,True))
                pairs.append((labelled[1],labelled[3],True))
        if m:=re.fullmatch(r"("+_TERM+r")\s*:\s*(.+)",s):
            pairs.append((m[1],m[2],True))
        if m:=re.fullmatch(r"("+_TERM+r")\s+(?:is|are)\s+(not\s+)?(?:defined as\s+)?(.+)",s,re.I):
            typed=describe(m[3])
            if re.search(r"\b(?:is|are)\s+(?:not\s+)?defined as\b",s,re.I) or (typed is not None and (
                    typed.relation in {"change","transfer","ratio","sum","product","difference",
                                       "derivative","rate_of_change","finite_difference_ratio",
                                       "absolute_difference","reciprocal","square","square_root"}
                    or typed.relation.startswith(("event:","concept:")))):
                pairs.append((m[1],m[3],not bool(m[2])))
        if m:=re.fullmatch(r"(.+?)\s+(?:is|are)\s+(not\s+)?"+_DEF+r"\s+("+_TERM+r")",s,re.I):
            pairs.append((m[3],m[1],not bool(m[2])))
        if m:=re.fullmatch(r"("+_TERM+r")\s+(?:refers to|means)\s+(.+)",s,re.I):
            pairs.append((m[1],m[2],True))
        for name,desc,positive in pairs:
            t,d=_term(name),describe(desc)
            if t and d:
                out.append(Definition(t,d,source,raw,positive))
    return tuple(sorted(set(out)))

@dataclass(frozen=True)
class DefinitionRequest:
    mode:str
    term:str|None
    description:Description|None
    query:str

def request(question,choices):
    s=question.strip().strip(".?: ")
    if len(s)>380 or not s or _SCOPE.search(s) or re.search(r"\b(?:if|unless|assuming|suppose|imagine)\b",s):return None
    for p in (
        rf"(?:what|which) (?:is|are) (?:the )?{_NAMES} (?:for|used to describe|given to) (.+)",
        rf"(?:what|which(?: of the following)?) {_NAMES}s? (?:is used to describe|are used to describe|refers? to|describes?) (.+)",
        rf"(?:the )?{_NAMES} (?:that|which) (?:describes|refers to|means) (.+?) (?:is|are)(?:\s+_+)?",
        rf"(.+?) (?:is|are) (?:called|termed|named) what",
        rf"(?:which of the following|which {_NAMES}) (?:is|are) defined as (.+)",
        rf"(?:what do (?:we|you) call|which {_NAMES} is used for) (.+)",
        rf"(?:the )?{_NAMES} for (.+?) (?:is|are)(?:\s+_+)?",
        rf"(?:which of the following|what) {_NAMES} (?:best )?(?:means|describes|refers to) (.+)",
        rf"(?:what is|which of the following is) (.+?) called",
        rf"(?:when )?(.+?)(?:, (?:the |this )?{_NAMES})? (?:is|are) {_DEF}(?:\s+_+)?",
        rf"(?:the )?{_NAMES} (?:that|which) (?:means|describes|refers to) (.+)"
    ):
        if m:=re.fullmatch(p,s,re.I):
            desc=m[1]
            # A leading 'when' is allowed solely for a complete change
            # event, never for a conditional assertion in sourced prose.
            d=describe(desc)
            if not d or not all(_term(c) for c in choices) or len(set(map(_term,choices)))!=len(choices):return None
            if d.relation=="change":
                # Retrieval expansion only: preserve explicit endpoint order.
                # Adjectival variants aid the source index, not proof.
                a,b=(("gaseous state" if x=="gas" else x+" state" if x in {"liquid","solid"} else x) for x in d.fields)
                q=f"change from {a} to {b}"
            elif d.relation=="transfer":
                q=f"transfer {d.fields[0]} from {d.fields[1]} to {d.fields[2]}"
            elif d.relation=="ratio":
                q=f"ratio of {d.fields[0]} to {d.fields[1]}"
            elif d.relation in {"sum","product"}:
                q=f"{d.relation} of {d.fields[0]} and {d.fields[1]}"
            elif d.relation=="difference":
                q=f"difference obtained by subtracting {d.fields[1]} from {d.fields[0]}"
            elif d.relation.startswith("event:"):
                _,kind,verb=d.relation.split(":",2)
                q=" ".join((verb,kind.replace("-"," "),*(x.split("=",1)[1] for x in d.fields)))+" definition"
            elif d.relation.startswith("concept:"):
                from .concept_description import concept_query
                q=concept_query(d.fields)
            elif d.relation in {"derivative","rate_of_change","finite_difference_ratio","absolute_difference","reciprocal","square","square_root"}:
                q=d.relation.replace("_"," ")+" "+" ".join(d.fields)+" definition"
            else:
                q=" ".join(d.fields)+" definition"
            return DefinitionRequest("name",None,d,q)
    for p in (
        r"(?:what (?:is|are) (?:meant by |the meaning of |the definition of )|define |which of the following best defines )(.+)",
        r"(?:what does) (.+?) mean",
        r"(?:which (?:of the following|description|statement) best (?:describes|characterizes)) (.+)",
        r"(.+?) (?:is|are) defined as",
        r"(.+?) (?:refers to|means)",
        r"what (?:is|are) (.+)"
    ):
        if m:=re.fullmatch(p,s,re.I):
            t=_term(m[1])
            ds=tuple(describe(c) for c in choices)
            if t and all(ds) and len(set(ds))==len(ds) and (
                    not (p.startswith("what (?:is|are)") or "describes|characterizes" in p)
                    or all(d.relation!="definition" for d in ds)):
                return DefinitionRequest("description",t,None,t+" definition")
    return None

class DefinitionGraph:
    def __init__(self,definitions):
        self.data=defaultdict(list)
        self.aliases=defaultdict(list)
        for d in definitions:
            if d.description.relation=="concept:alias":
                a,b=d.term,d.description.fields[0]
                self.aliases[a,b].append(d)
                self.aliases[b,a].append(d)
            else:
                self.data[d.term,d.description].append(d)

    def _routes(self,term,description):
        # Direct observations retain exact behavior. A single unambiguous
        # explicitly witnessed alternate name can additionally transfer a
        # complete definition; a polysemous or contradicted alias cannot.
        paths=[(d,) for d in self.data.get((term,description),())]
        peers={b for a,b in self.aliases if a==term}
        if len(peers)!=1:
            return tuple(paths)
        alias=next(iter(peers))
        if {b for a,b in self.aliases if a==alias}!={term}:
            return tuple(paths)
        witnesses=self.aliases[term,alias]
        if any(not d.positive for d in witnesses):
            return tuple(paths)
        paths.extend((d,w) for d in self.data.get((alias,description),()) for w in witnesses if w.positive)
        return tuple(dict.fromkeys(paths))

    def evidence(self,r,choices,active=None):
        witnessed={}
        for c in choices:
            term,description=(_term(c),r.description) if r.mode=="name" else (r.term,describe(c))
            paths=self._routes(term,description)
            yes=[path for path in paths if path[0].positive]
            no=[path for path in paths if not path[0].positive]
            if yes and no:return {}
            if yes:witnessed[c]=yes
        if len(witnessed)!=1:return {}
        c,paths=next(iter(witnessed.items()))
        # Every observation needed by a proof pathway must be active. A
        # retrieved alias and its definition cannot be separated.
        eligible=(p for p in paths if active is None or all(d.source in active for d in p))
        return {c:tuple(dict.fromkeys(d for p in eligible for d in p))}


class 定義関係記憶作用:
    名称="参照関係寄与:定義関係記憶"
    def __init__(self,question,choices,records,session,memory):
        self.question=question
        self.choices=tuple(choices)
        self.request=request(question,choices)
        self.records={r.識別子:r for r in records}
        self.session=session
        self.memory=memory
    @property
    def applicable(self):return self.request is not None
    def 評価群(self,context,candidates):
        if not self.applicable or context.現在.表層!=self.question:return {}
        refs=dict(self.records)
        if self.session:refs.update(self.session.records_by_id)
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        graph=DefinitionGraph(d for key in refs for d in self.memory.definitions(key))
        observations=graph.evidence(self.request,self.choices,active)
        return {cid:関係寄与(self.名称,1,tuple(f"{w.source}: {w.span}" for w in observations[c.表層]))
                for cid,c in candidates if c.証拠利用可 and observations.get(c.表層)}
