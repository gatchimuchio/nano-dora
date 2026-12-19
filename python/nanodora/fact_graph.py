# SPDX-License-Identifier: Apache-2.0
"""Bounded, source-backed relation algebra for plain-language observations.

A graph contains only propositions parsed from the current request's supplied
or retrieved records. It contains neither benchmark items nor encyclopedic
facts. It never returns a candidate label; callers ask whether a proposition
is supported, contradicted or still unobserved.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
import re
import unicodedata

_SCOPE = re.compile(r"\b(?:if|unless|when|while|may|might|could|would|should|"
                    r"usually|sometimes|formerly|previously|allegedly|"
                    r"according to|suppose|not necessarily|example|hypothetical|"
                    r"either|whether|except|only|not all|some|currently|at least|at most|typically|often|generally|possibly|probably|approximately)\b", re.I)
_WORDS = re.compile(r"[\w][\w -]{0,79}", re.UNICODE)
_CLAIM = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:is|are)\s+(?P<p>not\s+)?(?P<o>.+)",re.I)
_UNIVERSAL = re.compile(r"(?P<q>all|every|no)\s+(?P<s>[\w -]{1,80})\s+(?:is|are)\s+(?P<o>[\w -]{1,80})",re.I)
_LOCATION = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:is|are)\s+(?P<p>not\s+)?(?:located in|inside|contained in)\s+(?P<o>[\w -]{1,80})",re.I)
_COMPARE = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:is|are)\s+(?P<p>not\s+)?(?P<op>greater than|less than|equal to)\s+(?P<o>[\w -]{1,80})",re.I)
_DEF = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:is|are)\s+(?P<p>not\s+)?(?:called|known as)\s+(?P<o>[\w -]{1,80})",re.I)


def _norm(text):
    text = unicodedata.normalize("NFKC",text).strip().casefold()
    text = re.sub(r"^(?:the|a|an)\s+", "", text)
    return " ".join(text.split())


def _class(text):
    # Only productive regular plurals. Do not approximate arbitrary names.
    text = _norm(text)
    words=text.split()
    if words and len(words[-1])>4 and words[-1].endswith("s") and not words[-1].endswith(("ss","us","is","ics")):
        words[-1]=words[-1][:-1]
    return " ".join(words)


def _atom(text):
    return bool(_WORDS.fullmatch(text) and not re.search(r"\b(?:and|or|not|that|which|who|of|from|by|to|with|has|have|is|are|but|however|then|therefore)\b",text,re.I))


@dataclass(frozen=True, order=True)
class Fact:
    subject: str
    relation: str
    object: str
    positive: bool
    source: str
    span: str


def _sentences(text):
    # Keep complete sentences and never turn a conditional subclause or quoted
    # fragment into an unconditional fact. No headings or bare snippets.
    for m in re.finditer(r"[^!?\n]+?(?:[.!?](?=\s|$)|(?=\n|$))",text):
        sentence=m[0].strip()
        if sentence and not sentence.endswith("?"):
            yield sentence.rstrip(".")


def parse_facts(source, text):
    if any(c in text for c in ('“', '”', '"')):
        # Quotation scope is not reconstructed by this finite grammar.
        return
    from .enumeration_memory import parse_enumeration
    yield from parse_enumeration(source,text)
    for sentence in _sentences(text):
        if len(sentence)>250 or _SCOPE.search(sentence) or any(c in sentence for c in ('"', '“', '”', ';', ':', '(', ')')):
            continue
        m=_UNIVERSAL.fullmatch(sentence)
        if m:
            a,b=_class(m["s"]),_class(m["o"])
            if _atom(a) and _atom(b):
                yield Fact(a,"subclass",b,m["q"].lower()!="no",source,sentence)
            continue
        for parser,relation in ((_LOCATION,"inside"),(_COMPARE,"comparison"),(_DEF,"name")):
            if (m:=parser.fullmatch(sentence)):
                a,b=_norm(m["s"]),_norm(m["o"])
                if not (_atom(a) and _atom(b)):
                    break
                if relation=="comparison":
                    relation=m["op"].lower()
                    if relation=="less than":
                        a,b=b,a
                        relation="greater than"
                yield Fact(a,relation,b,not bool(m["p"]),source,sentence)
                break
        else:
            m=_CLAIM.fullmatch(sentence)
            if m and re.match(r"(?:a|an)\s+",m["o"],re.I):
                a,b=_norm(m["s"]),_class(m["o"])
                # Individual membership only; the class relation must have an
                # explicit universal quantifier and is parsed above.
                if _atom(a) and _atom(b):
                    yield Fact(a,"member",b,not bool(m["p"]),source,sentence)


@dataclass(frozen=True)
class Proposition:
    subject: str
    relation: str
    object: str
    positive: bool=True


@dataclass(frozen=True)
class Proof:
    supported: tuple[Fact,...]=()
    contradicted: tuple[Fact,...]=()


class FactGraph:
    def __init__(self, facts):
        self.facts=tuple(sorted(set(facts)))
        self.out=defaultdict(list)
        self.index=defaultdict(list)
        for f in self.facts:
            self.out[f.subject,f.relation].append(f)
            self.index[f.subject,f.relation,f.object,f.positive].append(f)

    def prove(self, p, *, depth=6, nodes=256):
        """Only explicitly licensed composition; no generic relation chaining."""
        a,r,b=p.subject,p.relation,p.object
        direct=lambda sign: tuple(self.index.get((a,r,b,sign),())[:1])
        yes,no=direct(True),direct(False)
        if r=="equal to":
            yes=yes or tuple(self.index.get((b,r,a,True),())[:1])
            no=no or tuple(self.index.get((b,r,a,False),())[:1])
        if r not in {"member","subclass","inside","greater than"}:
            return Proof(yes,no) if p.positive else Proof(no,yes)
        # Strict class/containment/comparison closure. Negative universal
        # edges may refute membership but are never traversed; negation of a
        # relation is not transitive. Equalities are not assumed to be aliases.
        search=deque([(a,())])
        visited={a}
        while search and len(visited)<=nodes:
            current,path=search.popleft()
            if len(path)>=depth:
                continue
            rel="subclass" if r=="member" and path else r
            for f in self.out.get((current,rel),()):
                if f.object==b:
                    if f.positive:
                        yes=yes or (*path,f)
                    elif not path or rel=="subclass" and r in {"member","subclass"}:
                        no=no or (*path,f)
                elif f.positive and f.object not in visited:
                    # Contradicted positive steps must not license further
                    # derivations even if the terminal proposition is unique.
                    if self.index.get((f.subject,f.relation,f.object,False)):
                        continue
                    visited.add(f.object)
                    search.append((f.object,(*path,f)))
        if r=="greater than":
            if a==b:
                return Proof()
            search=deque([(b,())])
            visited={b}
            while search and len(visited)<=nodes:
                current,path=search.popleft()
                if len(path)>=depth:
                    continue
                for f in self.out.get((current,r),()):
                    if not f.positive:
                        continue
                    if f.object==a:
                        no=no or (*path,f)
                    elif f.object not in visited:
                        visited.add(f.object)
                        search.append((f.object,(*path,f)))
        return Proof(yes,no) if p.positive else Proof(no,yes)


def proposition(question, candidate):
    """Bind an explicit requested hole; never manufacture a missing premise."""
    q=question.strip().rstrip("?").strip()
    if _SCOPE.search(q) or re.search(r"\b(?:not|never|least|false|incorrect|except)\b",q,re.I):
        return None
    patterns=(
        (r"which [\w -]+? (?:is|are) (?:a|an) ([\w -]+)", "member", True,False),
        (r"which [\w -]+? (?:is|are) (?:located in|inside|contained in) ([\w -]+)", "inside",True,False),
        (r"where (?:is|are) ([\w -]+?) (?:located|contained)", "inside",False,False),
        (r"what (?:is|are) ([\w -]+?) (?:called|known as)", "name",False,False),
        (r"which [\w -]+? (?:is|are) greater than ([\w -]+)", "greater than",True,False),
        (r"which [\w -]+? (?:is|are) less than ([\w -]+)", "greater than",False,False),
    )
    for pattern,relation,left,_ in patterns:
        m=re.fullmatch(pattern,q,re.I)
        if m and _atom(_norm(m[1])) and _atom(_norm(candidate)):
            known = _class(m[1]) if relation=="member" else _norm(m[1])
            a,b=(_norm(candidate),known) if left else (known,_norm(candidate))
            return Proposition(a,relation,b)
    # A yes/no declaration is a proposition with explicit polarity, not a
    # search for the words "True" and "False" in the original source.
    answer=re.fullmatch(r"(true|false|yes|no)(?::.*)?",candidate.strip(),re.I|re.S)
    if not answer:
        return None
    m=re.fullmatch(r"(?:is|are) ([\w -]+?) (?:a|an) ([\w -]+)",q,re.I)
    relation="member"
    if not m:
        m=re.fullmatch(r"(?:is|are) ([\w -]+?) (?:located in|inside|contained in) ([\w -]+)",q,re.I)
        relation="inside"
    if m and _atom(_norm(m[1])) and _atom(_norm(m[2])):
        return Proposition(_norm(m[1]),relation,_class(m[2]) if relation=="member" else _norm(m[2]),answer[1].casefold() in ("true","yes"))
    return None


def graph_query(hypotheses):
    if len(hypotheses)<2 or len(set(hypotheses))!=len(hypotheses):
        return None
    relations={p.relation for p in hypotheses}
    if len(relations)!=1 or not all(p.positive for p in hypotheses):return None
    rel=next(iter(relations))
    label={"member":"classification","subclass":"classification","inside":"location","greater than":"comparison","name":"name"}.get(rel)
    if not label:return None
    for endpoint in ("object","subject"):
        values={getattr(p,endpoint) for p in hypotheses}
        if len(values)==1:
            return next(iter(values))+" "+label
    return None
