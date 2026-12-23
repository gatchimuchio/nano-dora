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
_TYPE = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:is|are)\s+(?:a|an)\s+(?:type|kind|category|subclass|subset)\s+of\s+(?P<o>[\w -]{1,80})",re.I)
_MEMBER_OF = re.compile(r"(?P<s>[\w][\w -]{0,79})\s+(?:belongs|belong)\s+to\s+(?:the\s+)?(?:class|category)\s+of\s+(?P<o>[\w -]{1,80})",re.I)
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
    if any(c in text for c in ('“', '”', '"')) or re.search(r"\b(?:fictional|hypothetical|suppose|imagine)\b",text,re.I):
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
                positive=m["q"].lower()!="no"
                yield Fact(a,"subclass",b,positive,source,sentence)
                if not positive:
                    # "No A is B" states disjointness, not merely that
                    # inclusion has failed. Class disjointness is symmetric.
                    yield Fact(a,"disjoint",b,True,source,sentence)
                    yield Fact(b,"disjoint",a,True,source,sentence)
            continue
        if m:=_TYPE.fullmatch(sentence):
            a,b=_class(m["s"]),_class(m["o"])
            if _atom(a) and _atom(b):
                yield Fact(a,"subclass",b,True,source,sentence)
            continue
        if m:=_MEMBER_OF.fullmatch(sentence):
            a,b=_norm(m["s"]),_class(m["o"])
            if _atom(a) and _atom(b):
                yield Fact(a,"member",b,True,source,sentence)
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
        self._has_disjoint=any(f.relation=="disjoint" for f in self.facts)
        for f in self.facts:
            self.out[f.subject,f.relation].append(f)
            self.index[f.subject,f.relation,f.object,f.positive].append(f)

    def _class_ancestors(self, start, relation, depth, nodes):
        """Bounded inclusion paths; a contradictory edge is not a premise."""
        paths={start: ()} if relation=="subclass" else {}
        pending=deque([(start,(),relation)])
        visited={(start,relation)}
        while pending and len(visited)<=nodes:
            current,path,edge=pending.popleft()
            if len(path)>=depth:
                continue
            for f in self.out.get((current,edge),()):
                if not f.positive or self.index.get((f.subject,edge,f.object,False)):
                    continue
                key=(f.object,"subclass")
                if key in visited:
                    continue
                visited.add(key)
                next_path=(*path,f)
                paths[f.object]=next_path
                pending.append((f.object,next_path,"subclass"))
                if len(visited)>nodes:
                    break
        return paths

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
        if r=="member" and not no and self._has_disjoint:
            # A member of A cannot also belong to B (or any
            # subclass of B) when independent evidence establishes that A
            # and B are disjoint. Lack of inclusion is never disjointness.
            left=self._class_ancestors(a,r,depth,nodes)
            right=self._class_ancestors(b,"subclass",depth,nodes)
            for cls,path in left.items():
                for f in self.out.get((cls,"disjoint"),()):
                    if f.positive and f.object in right and not self.index.get((cls,"disjoint",f.object,False)):
                        if f.object in left and not yes:
                            # The observed memberships themselves conflict.
                            # Do not export that conflict as a new refutation
                            # of an otherwise unobserved narrower class.
                            continue
                        no=(*path,f,*right[f.object])
                        break
                if no:
                    break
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
                    if self.index.get((f.subject,r,f.object,False)):
                        continue
                    if f.object==a:
                        no=no or (*path,f)
                    elif f.object not in visited:
                        visited.add(f.object)
                        search.append((f.object,(*path,f)))
        return Proof(yes,no) if p.positive else Proof(no,yes)


def proposition(question, candidate):
    """Bind an explicit requested hole, preserving grammatical polarity."""
    q=question.strip().rstrip("?").strip()
    if _SCOPE.search(q) or re.search(r"\b(?:never|least|false|incorrect|except)\b",q,re.I):
        return None
    negative_count=len(re.findall(r"\bnot\b",q,re.I))
    # Only a single, syntactically bound negation is licensed. In
    # particular, do not turn an exception, missing premise or ranking into
    # a negative assertion. Candidate phrases remain unchanged entities.
    if negative_count>1:
        return None
    patterns=(
        (r"which [\w -]+? (?:is|are) (not\s+)?(?:a|an) (?:type|kind|category|subclass|subset) of ([\w -]+)", "subclass",True),
        (r"which [\w -]+? (?:is|are) (not\s+)?(?:a|an) ([\w -]+)", "member",True),
        (r"which [\w -]+? (?:is|are) (not\s+)?(?:located in|inside|contained in) ([\w -]+)", "inside",True),
        (r"which [\w -]+? (?:is|are) (not\s+)?greater than ([\w -]+)", "greater than",True),
        (r"which [\w -]+? (?:is|are) (not\s+)?less than ([\w -]+)", "greater than",False),
    )
    for pattern,relation,left in patterns:
        m=re.fullmatch(pattern,q,re.I)
        if not m:
            continue
        if negative_count!=bool(m[1]) or not _atom(_norm(m[2])) or not _atom(_norm(candidate)):
            return None
        if relation=="subclass" and m[1]:
            # Non-inclusion and disjointness are different class claims.
            return None
        known = _class(m[2]) if relation in {"member","subclass"} else _norm(m[2])
        value = _class(candidate) if relation=="subclass" else _norm(candidate)
        a,b=(value,known) if left else (known,value)
        return Proposition(a,relation,b,not bool(m[1]))
    # Location/name wh questions have no implicit polarity reversal.
    if not negative_count:
        for pattern,relation in (
            (r"where (?:is|are) ([\w -]+?) (?:located|contained)", "inside"),
            (r"what (?:is|are) ([\w -]+?) (?:called|known as)", "name"),
        ):
            m=re.fullmatch(pattern,q,re.I)
            if m and _atom(_norm(m[1])) and _atom(_norm(candidate)):
                return Proposition(_norm(m[1]),relation,_norm(candidate))
    # Yes/no is the truth value of the expressed proposition, even when
    # a request asks the explicitly negative version of that proposition.
    answer=re.fullmatch(r"(true|false|yes|no)(?::.*)?",candidate.strip(),re.I|re.S)
    if not answer:
        return None
    for pattern,relation in (
        (r"(?:is|are) ([\w -]+?) (not\s+)?(?:a|an) ([\w -]+)", "member"),
        (r"(?:is|are) ([\w -]+?) (not\s+)?(?:located in|inside|contained in) ([\w -]+)", "inside"),
    ):
        m=re.fullmatch(pattern,q,re.I)
        if not m:
            continue
        if negative_count!=bool(m[2]) or not _atom(_norm(m[1])) or not _atom(_norm(m[3])):
            return None
        a=_class(m[1]) if relation=="subclass" else _norm(m[1])
        b=_class(m[3]) if relation in {"member","subclass"} else _norm(m[3])
        truth=answer[1].casefold() in ("true","yes")
        return Proposition(a,relation,b,truth != bool(m[2]))
    return None


def graph_query(hypotheses):
    if len(hypotheses)<2 or len(set(hypotheses))!=len(hypotheses):
        return None
    relations={p.relation for p in hypotheses}
    if len(relations)!=1 or len({p.positive for p in hypotheses})!=1:return None
    rel=next(iter(relations))
    label={"member":"classification","subclass":"classification","inside":"location","greater than":"comparison","name":"name"}.get(rel)
    if not label:return None
    for endpoint in ("object","subject"):
        values={getattr(p,endpoint) for p in hypotheses}
        if len(values)==1:
            return next(iter(values))+" "+label
    return None
