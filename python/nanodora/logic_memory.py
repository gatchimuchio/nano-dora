# SPDX-License-Identifier: Apache-2.0
"""Finite ground propositional inference on explicit premises and rules.

Statements are exact normalized atoms, not bags of words. A rule's whole
antecedent must be established and uncontradicted. Positive and negative
literals are separate; absence does not imply negation. A proof stores every
original premise and rule. No general contraposition or hypothetical scope
erasure. Supports explicit ground English clauses and AND/OR antecedents.
"""
from collections import defaultdict
from dataclasses import dataclass
import re
import unicodedata

_ATOM=re.compile(r"(?P<s>[\w][\w -]{0,65}?)\s+(?P<v>is|are|has|have|can|does)\s+(?P<n>not\s+)?(?P<o>[\w][\w -]{0,65})",re.I)
_BAD=re.compile(r"\b(?:if|unless|when|while|may|might|would|could|should|sometimes|usually|possibly|probably|approximately|all|every|some|no|and|or|only|except|that|which|who|then|not|never|because|despite|although|either|formerly|previously|currently|allegedly|hypothetically|suppose|imagine|example|fictional|according|unless)\b",re.I)
_IF=re.compile(r"^if\s+(.+?)(?:,\s*(?:then\s+)?|\s+then\s+)(.+)$",re.I)
_ASK=re.compile(r"^(?:which (?:of the following )?(?:statements?|conclusions?|claims?) (?:is (?:true|supported|correct)|follows(?: from (?:the )?(?:premises|facts))?)|what (?:follows|can be concluded)(?: from (?:the )?(?:premises|facts))?)\??$",re.I)


@dataclass(frozen=True,order=True)
class Literal:
    subject:str
    predicate:str
    object:str
    positive:bool=True

    def complement(self):
        return Literal(self.subject,self.predicate,self.object,not self.positive)


@dataclass(frozen=True,order=True)
class Evidence:
    source:str
    span:str


@dataclass(frozen=True)
class Rule:
    premises:tuple[Literal,...]
    consequence:Literal
    evidence:Evidence


def _norm(s):
    return " ".join(unicodedata.normalize("NFKC",s).casefold().strip().split())


def literal(text):
    m=_ATOM.fullmatch(_norm(text).rstrip("."))
    if not m or _BAD.search(m["s"]) or _BAD.search(m["o"]):
        return None
    subject=m["s"]
    if subject in {"it","he","she","they","this","that","we","you","i","there"}:
        return None
    verb={"are":"is","have":"has"}.get(m["v"],m["v"])
    return Literal(subject,verb,m["o"],not m["n"])


def parse_sentence(source,sentence):
    s=sentence.strip().rstrip(".")
    if not s or len(s)>350:
        return None
    evidence=Evidence(source,s)
    if (m:=_IF.fullmatch(s)):
        # Fully grounded rules; do not silently parse mixed precedence,
        # unbound pronouns or disjunctive consequents.
        antecedent=m[1]
        if re.search(r"\band\b",antecedent,re.I) and re.search(r"\bor\b",antecedent,re.I):
            return None
        disjunction=bool(re.search(r"\bor\b",antecedent,re.I))
        parts=re.split(r"\s+(?:and|or)\s+",antecedent,flags=re.I)
        premises=tuple(literal(x) for x in parts)
        consequence=literal(m[2])
        if not consequence or not all(premises) or len(premises)>6:
            return None
        alternatives=tuple((p,) for p in premises) if disjunction else (premises,)
        return (),tuple(Rule(p,consequence,evidence) for p in alternatives)
    p=literal(s)
    return (((p,evidence),),()) if p else None


def parse_text(source,text):
    # No inference from quoted claims or hypothetical/framing text. Complete
    # original sentences are required to preserve premise scope.
    if any(c in text for c in ('"', '“','”',';',':','(',')')) or len(text)>32000 or re.search(r"\b(?:hypothetical|suppose|imagine|example|fictional|according to)\b",text,re.I):
        return (),()
    facts=[]
    rules=[]
    for s in re.split(r"(?<=[.!?])\s+|[\n\r]+",text.strip()):
        if not s or s.endswith(("?","!")):
            continue
        p=parse_sentence(source,s)
        if p is not None and p[0] is not None and p[1] is not None:
            facts.extend(p[0])
            rules.extend(p[1])
    return tuple(facts),tuple(rules)


def request(question,candidates):
    parts=re.split(r"(?<=[.!?])\s+|[\n\r]+",question.strip())
    if not parts or not _ASK.fullmatch(parts[-1].strip()):
        return None
    conclusions=tuple(literal(c) for c in candidates)
    if not all(conclusions):
        return None
    facts=[]
    rules=[]
    # Question premises are allowed only when ALL preceding sentences have a
    # complete explicit interpretation. No picking convenient fragments.
    for s in parts[:-1]:
        s=re.sub(r"^(?:given|assume)\s+","",s,flags=re.I)
        parsed=parse_sentence("question",s)
        if parsed is None or parsed[1] is None:
            return None
        facts.extend(parsed[0])
        rules.extend(parsed[1])
    return conclusions,tuple(facts),tuple(rules)


class LogicMemory:
    def __init__(self,facts,rules):
        self.facts=tuple(facts)
        self.rules=tuple(rules)

    def close(self):
        # Build monotonic potential closure with all premises. Then audit every
        # proof against all derived contradictions. A conflicted premise
        # cannot be used merely because it was derived before its complement.
        proofs=defaultdict(list)
        for p,e in self.facts:
            if p is not None:
                proofs[p].append((frozenset((e,)),frozenset((p,))))
        if len(proofs)>128 or len(self.rules)>64:
            return {}
        for _ in range(16):
            added=False
            for rule in self.rules:
                if not all(proofs.get(p) for p in rule.premises):
                    continue
                # Keep alternative derivations rather than letting an early
                # contradictory proof hide an independent later proof.
                from itertools import product
                from itertools import islice
                for chain in islice(product(*(proofs[p][:8] for p in rule.premises)),64):
                    dependencies=frozenset(p for _,deps in chain for p in deps)
                    if rule.consequence in dependencies:
                        continue
                    evidence=frozenset((rule.evidence,))|frozenset(e for es,_ in chain for e in es)
                    record=evidence,dependencies|{rule.consequence}
                    pool=proofs[rule.consequence]
                    if record not in pool and len(pool)<8:
                        pool.append(record)
                        added=True
            if not added:
                break
        else:
            return {}
        conflicts={p for p in proofs if p.complement() in proofs}
        return {p:tuple(sorted(evidence)) for p,alternatives in proofs.items()
                if (evidence:=next((e for e,deps in alternatives if not deps&conflicts),None))}


class 論理記憶作用:
    名称="参照関係寄与:論理記憶"
    def __init__(self,question,candidates,supplied,session):
        self.question=question
        self.request=request(question,candidates)
        from . import classical_logic_memory
        self.classical_request=classical_logic_memory.request(question,candidates)
        self.classical_choices=tuple(candidates)
        self.classical_cache={}
        self.classical_results={}
        self.supplied={r.識別子:r for r in supplied}
        self.session=session
        self.cache={}
        self.closures={}

    @property
    def applicable(self):
        return self.request is not None or self.classical_request is not None

    def 評価群(self,context,candidates):
        from .reasoning_memory import unscoped
        from minidora.模型 import 関係寄与
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.supplied)
        if self.session:
            refs.update(self.session.records_by_id)
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        signature=tuple(refs)
        if signature!=getattr(self,"signature",None):
            self.classical_results.clear()
        if self.request is None:
            self.signature=signature
            return self._classical(refs,active,candidates)
        hypotheses,facts,rules=self.request
        if signature!=getattr(self,"signature",None):
            self.signature=signature
            self.closures.clear()
        for rid,r in refs.items():
            if rid not in self.cache:
                self.cache[rid]=parse_text(rid,r.内容) if unscoped(r) else ((),())
        def close(scope):
            if scope not in self.closures:
                fs,rs=list(facts),list(rules)
                for rid in scope:
                    a,b=self.cache[rid]
                    fs.extend(a);rs.extend(b)
                self.closures[scope]=LogicMemory(fs,rs).close()
            return self.closures[scope]
        complete=close(tuple(refs))
        count=sum(p in complete for p in hypotheses)
        if count==0:
            return self._classical(refs,active,candidates)
        if count!=1:
            return {}
        current=close(tuple(rid for rid in refs if rid in active))
        out={}
        for cid,c in candidates:
            p=literal(c.表層)
            if p in complete and p in current and c.証拠利用可:
                out[cid]=関係寄与(self.名称,1,tuple(f"{e.source}: {e.span}" for e in current[p]))
        return out


    def _classical(self,refs,active,candidates):
        from . import classical_logic_memory as cl
        from .reasoning_memory import unscoped
        from minidora.模型 import 関係寄与
        req=self.classical_request
        if req is None:
            return {}
        for rid,r in refs.items():
            if rid not in self.classical_cache:
                self.classical_cache[rid]=(cl.parse_text(rid,r.内容) or ()) if unscoped(r) else ()
        def conclude(scope):
            if scope not in self.classical_results:
                rows=tuple(p for rid in scope for p in self.classical_cache[rid])
                self.classical_results[scope]=cl.select(req,rows)
            return self.classical_results[scope]
        full=conclude(tuple(refs))
        if not full:
            return {}
        local=conclude(tuple(rid for rid in refs if rid in active))
        if not local or local[0]!=full[0]:
            return {}
        i,witnesses=local
        trace=("classical entailment: premise satisfiable; negated conclusion unsatisfiable",
               *(f"{w.source}: {w.span}" for w in witnesses))
        return {cid:関係寄与(self.名称,1,trace) for cid,c in candidates
                if c.証拠利用可 and c.表層==self.classical_choices[i]}
