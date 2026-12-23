# SPDX-License-Identifier: Apache-2.0
"""Source-bound semantic clauses, distinct from lexical retrieval.

The language inventory describes predicates, not knowledge of the world.
Bind the unknown endpoint of a question to a hypothesis; evaluate that
hypothesis against original, complete clauses kept in working memory.
Quotation, modality, negation, quantification and temporal scope are not
silently dropped. Unsupported constructions are unknown.
"""
from collections import defaultdict
from dataclasses import dataclass
import re
import unicodedata

from minidora.言語基底_英語 import 英語関係族, 英語基本形
from minidora.言語基底_英日意味強化 import 英語明示述語関係抽出

# Grammar-only inventory. Shared MINIDORA relation families are reused.
_LEMMAS=set().union(*英語関係族().values()) | set(
    "absorb accept acquire affect allow apply attach attract become build "
    "buy carry change collect conduct connect control convert create define "
    "deliver describe destroy detect develop differ distribute divide drive "
    "emit enable enter establish expand explain export express form gain "
    "grow identify import improve induce influence inhibit insert install "
    "introduce isolate join keep kill limit lose maintain measure modify move "
    "multiply occupy occur open operate organize oxidize pass perform permit "
    "place possess predict preserve process promote provide publish purchase "
    "react receive recognize record regulate release remove replace represent "
    "require resist respond restore retain rotate select separate share "
    "show solve store support synthesize take transmit transport treat "
    "understand undergo verify write".split())
_IRREGULAR={"had":"have","has":"have","did":"do","does":"do","is":"be","are":"be",
            "was":"be","were":"be","built":"build","bought":"buy","grew":"grow",
            "kept":"keep","lost":"lose","took":"take","written":"write","wrote":"write",
            "shown":"show","drove":"drive","driven":"drive","became":"become",
            "understood":"understand","underwent":"undergo","undergone":"undergo"}
_FORMS={}
for v in sorted(_LEMMAS|{"have"}):
    _FORMS[v]=v
    _FORMS[v+"s"]=v
    _FORMS[v+"ed"]=v
    if v.endswith("e"):
        _FORMS[v+"d"]=v
    if v.endswith("y") and len(v)>2 and v[-2] not in "aeiou":
        _FORMS[v[:-1]+"ies"]=v;_FORMS[v[:-1]+"ied"]=v
    if v.endswith(("ch","sh","x","s","o")):
        _FORMS[v+"es"]=v
_FORMS.update(_IRREGULAR)
# An open predicate alone does not establish grammatical boundaries.
_BLOCK=re.compile(r"\b(?:if|unless|when|while|assuming|suppose|imagine|hypothetical|fictional|"
                  r"example|according to|allegedly|formerly|previously|currently|"
                  r"may|might|could|would|should|must|will|cannot|can|usually|sometimes|"
                  r"typically|generally|often|rarely|approximately|possibly|probably|"
                  r"only|except|at least|at most|either|neither|never|not necessarily|"
                  r"rather than|instead of|despite|although|even though|because|reported|described as|considered|claimed|believed|estimated|predicted|observed that|"
                  r"before|after|since|until|during|whereas)\b",re.I)
_UNBOUND=re.compile(r"^(?:it|they|he|she|these|those|this|that|we|you|there|which|who|what|from|to|in|on|with|of|for|by|as|using|a|an|the)$|^(?:it|they|he|she|these|those|this|that|we|you|there|which|who|what|from|to|in|on|with|of|for|by|as|using)\b",re.I)
# Polarity and quantity are meaningful; reject ambiguous scope.
_BOUNDARY=re.compile(r"\b(?:and|or|nor|not|no|all|every|each|some|any|many|few|most|"
                     r"which|who|whom|whose|that|but|then|therefore|however|why|everyone|nothing|something|everything|anyone|nobody|someone)\b",re.I)
_COPULA=re.compile(r"^(.+?)\s+(is|are|was|were)\s+(not\s+)?(.+)$",re.I)
_AUX=re.compile(r"^(.+?)\s+(does|do|did)\s+(not\s+)?(.+)$",re.I)
_PASSIVE=re.compile(r"^([\w-]+(?:\s+[\w-]+)?)\s+by\s+(.+)$",re.I)
_QUOTE=re.compile(r'["“”«»]')
_REVERSE=re.compile(r"\b(?:false|incorrect|untrue|not correct|not true|except|least)\b",re.I)
_DECLARE=re.compile(r"^(?:which|what)(?: of the following)?(?: (?:statement|statements|claim|claims|option|options))? (?:is|are) (?:true|correct|false|incorrect|supported)(?: (?:about|regarding) (.+))?\??$",re.I)
_A_DESC=re.compile(r"^(?:which|what)(?: of the following)?(?: (?:statement|statements|option|options|description))? (?:best )?(?:describes|defines|characterizes|represents) (.+)\??$",re.I)
_SUBJECT_WH=re.compile(r"^(?:who|what|which(?: of the following)?(?: [\w-]+)?)\s+(.+)$",re.I)
_OBJECT_WH=re.compile(r"^(?:whom|what|which(?: [\w-]+)?)\s+(does|do|did)\s+(.+)$",re.I)
_IDENT_WH=re.compile(r"^(?:what|which(?: of the following)?)\s+(is|are|was|were)\s+(.+)$",re.I)


def _norm(text):
    value=" ".join(unicodedata.normalize("NFKC",text).strip().rstrip(".?").split())
    # Article and ordinary possessive typographic differences are grammar,
    # not a license to collapse modifiers, times or entity identities.
    value=re.sub(r"^(?:a|an|the)\s+","",value,flags=re.I)
    # Retain all-caps identities / single-letter symbols; ordinary casefold.
    return " ".join(w if re.fullmatch(r"[A-Z][A-Z0-9-]*",w) else w.casefold() for w in value.split())


def _noun(text):
    text=text.strip()
    if not 1<=len(text)<=150 or _UNBOUND.search(text) or _BOUNDARY.search(text) or _BLOCK.search(text):
        return None
    if not re.fullmatch(r"[\w'’ -]+",text,re.UNICODE):
        return None
    if re.search(r"\b(?:is|are|was|were|has|have|had|does|do|did|been|being)\b",text,re.I):
        return None
    tokens=text.split()
    if not re.fullmatch(r"[A-Z][A-Z0-9-]*",tokens[-1]) and tokens[-1].casefold() in {"of","to","in","on","by","for","the","a","an","with","from","and","or","as","at","into","also"}:
        return None
    if re.search(r"\b(?:this|these|those|it|they|he|she|its|their|his|her|our|your|also|even|likely|thought|believe|believes|ability|inability)\b",text,re.I):
        return None
    return _norm(text)


@dataclass(frozen=True,order=True)
class Clause:
    subject:str
    predicate:str
    object:str
    tense:str
    positive:bool=True

    def complement(self):
        return Clause(self.subject,self.predicate,self.object,self.tense,not self.positive)


@dataclass(frozen=True,order=True)
class Witness:
    clause:Clause
    source:str
    span:str


def _make(subject,verb,obj,tense,positive=True):
    a,b=_noun(subject),_noun(obj)
    if not a or not b:
        return None
    return Clause(a,verb,b,tense,positive)


def _verb(word):
    low=word.casefold()
    if low in _FORMS:
        return _FORMS[low]
    known=英語基本形(low)
    if known in _LEMMAS:
        return known
    return None


def _past(word):
    return word.casefold() in {"had","did","was","were","built","bought","grew","kept","lost","took","written","wrote","shown","drove","driven","became","understood","underwent","undergone"} or word.casefold().endswith("ed")


def parse_clause(text):
    raw=text.strip().rstrip(".")
    if not 1<=len(raw)<=350 or _BLOCK.search(raw) or _QUOTE.search(raw):
        return None
    if re.search(r"\b(?:has|have|had)\s+been\b|\b(?:is|are|was|were)\s+being\b",raw,re.I):
        return None
    # Full-clause grammar first: parsing copula via the generic open-verb
    # detector would incorrectly take 'The' or 'An' as a subject.
    if m:=_COPULA.fullmatch(raw):
        s,v,neg,o=m.groups()
        tense="past" if v.lower() in ("was","were") else "present"
        passive=_PASSIVE.fullmatch(o)
        if passive:
            verb=_verb(passive[1])
            if verb is not None and (passive[1].endswith("ed") or passive[1] in _IRREGULAR):
                return _make(passive[2],verb,s,tense,not neg)
        return _make(s,"be",o,tense,not neg)
    if m:=_AUX.fullmatch(raw):
        s,aux,neg,pred=m.groups()
        rest=pred.split(maxsplit=1)
        if len(rest)!=2 or not (v:=_verb(rest[0])):
            return None
        return _make(s,v,rest[1],"past" if aux.lower()=="did" else "present",not neg)
    words=raw.split()
    possibilities=[]
    for i in range(1,len(words)-1):
        if (v:=_verb(words[i])) is not None and v not in {"be","do"}:
            if i>0 and not re.fullmatch(r"[A-Z][A-Z0-9-]*",words[i-1]) and words[i-1].casefold() in {"to","of","from","for","with","by","in","on","the","a","an"}:
                continue
            c=_make(" ".join(words[:i]),v," ".join(words[i+1:]),"past" if _past(words[i]) else "present")
            if c:
                possibilities.append(c)
    # Ambiguity of noun/verb homographs is material, not a reason to score.
    if len(possibilities)==1:
        c=possibilities[0]
        obj=c.object.split()
        if c.predicate=="have" and obj and (_verb(obj[0]) or obj[0].endswith("ed") or obj[0].endswith("ing")):
            return None
        # Verify generic finite verb on the shared language projection when
        # it has generated a clean subject and object. Known false splits
        # involving prep tails or bare fragments have already been rejected.
        if c.predicate!="have" and not any(
            _norm(p.始点)==c.subject and _norm(p.終点)==c.object and p.検索述語==c.predicate
            and p.極性=="肯定" for p in 英語明示述語関係抽出(raw)
        ):
            return None
        return c
    if possibilities:
        return None
    # A shared-core open predicate is not itself proof of a grammatical
    # boundary. Unknown lexemes are left unresolved.
    return None


def parse_text(source,text):
    # Per-source scope and balanced quotation boundaries. A conditional or
    # quoted clause is not turned into a free-standing positive assertion.
    if len(text)>120000 or _QUOTE.search(text) or re.search(r"\b(?:fictional|hypothetical|suppose|imagine|example scenario)\b",text,re.I):
        return ()
    out=[]
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+",text.strip()):
        if not raw or raw.endswith(("?","!")) or re.search(r"\b[A-Za-z]\.$",raw):
            continue
        if c:=parse_clause(raw):
            out.append(Witness(c,source,raw.strip()))
            continue
        if _BLOCK.search(raw) or re.search(r"\b(?:or|nor|not|never)\b",raw,re.I):
            continue
        parts=re.split(r"\s+and\s+",raw.strip().rstrip("."),flags=re.I)
        if 2<=len(parts)<=5:
            clauses=[parse_clause(p) for p in parts]
            # Full clauses with repeated explicit subjects only. A shared
            # subject is reconstructed in the narrow single-token form when
            # the remaining clauses start in known finite verb position.
            if clauses[0] and not all(clauses):
                first=parts[0].split()
                if len(first)>2 and _verb(first[1]):
                    for i in range(1,len(parts)):
                        if not clauses[i] and len(parts[i].split())>=2 and _verb(parts[i].split()[0]):
                            clauses[i]=parse_clause(first[0]+" "+parts[i])
            if all(clauses) and all(c.subject==clauses[0].subject for c in clauses):
                out.extend(Witness(c,source,raw.strip()) for c in clauses)
    return tuple(out)


def _question_clause(question,candidate):
    q=question.strip().rstrip("?")
    if _BLOCK.search(q) or not _noun(candidate):
        return None
    # Object wh-question: known subject + explicit endpoint verb.
    if m:=_OBJECT_WH.fullmatch(q):
        aux,tail=m.groups()
        parts=tail.rsplit(" ",1)
        if len(parts)==2 and (v:=_verb(parts[-1])):
            return _make(parts[0],v,candidate,"past" if aux.lower()=="did" else "present")
        return None
    if m:=_IDENT_WH.fullmatch(q):
        aux,tail=m.groups()
        tense="past" if aux.lower() in {"was","were"} else "present"
        if p:=_PASSIVE.fullmatch(tail):
            v=_verb(p[1])
            if v and (p[1].endswith("ed") or p[1] in _IRREGULAR):
                return _make(p[2],v,candidate,tense)
        # A definite nominal description has a requested value. Treat it as
        # the subject of a copular definition, not a transitive class.
        return _make(tail,"be",candidate,tense)
    if m:=_SUBJECT_WH.fullmatch(q):
        fully_bound=re.sub(r"^(?:who|what|which(?: of the following)?)\s+","",q,flags=re.I)
        # "Which mechanism increases ..." vs "Which increases ...".
        proposals=[p for tail in dict.fromkeys((fully_bound,m[1]))
                   if (p:=parse_clause(candidate+" "+tail)) and p.subject==_noun(candidate)]
        return proposals[0] if len(set(proposals))==1 else None
    return None


def _negative_question_clause(question,candidate):
    """Bind one explicit negative finite clause, in subject or object form.

    Nothing about an unobserved relation is inferred from negative wording.
    The proof stage must find the explicit complement of a positive fact.
    """
    if _BLOCK.search(question) or _QUOTE.search(question) or not _noun(candidate):
        return None
    if len(re.findall(r"\bnot\b",question,re.I))!=1:
        return None
    # Object hole: "Which material does the device not detect?"
    if m:=re.fullmatch(r"(?:what|whom|which(?: [\w-]+)?)\s+(does|do|did)\s+(.+?)\s+not\s+([\w-]+)",question,re.I):
        v=_verb(m[3])
        if not v or v in {"do","be"}:
            return None
        return _make(m[2],v,candidate,"past" if m[1].lower()=="did" else "present",False)
    # Subject hole: "Which device does not detect the material?"
    if m:=re.fullmatch(r"(?:who|what|which(?: of (?:the following|these))?(?: [\w-]+){0,6})\s+(is|are|was|were|does|do|did)\s+not\s+(.+)",question,re.I):
        # A copular nominal relation (e.g. "not a function of") must
        # bind its typed role, not be interpreted as a generic descriptor.
        # Direct classification/containment is handled by FactGraph.
        if m[1].lower() in {"is","are","was","were"}:
            passive=_PASSIVE.fullmatch(m[2])
            if not passive or not _verb(passive[1]) or not (
                    passive[1].endswith("ed") or passive[1] in _IRREGULAR):
                return None
        phrase=candidate+" "+m[1]+" not "+m[2]
        p=parse_clause(phrase)
        if p and not p.positive and _noun(candidate) in {p.subject,p.object}:
            return p
    return None


def hypotheses(question,choices):
    q=question.strip().rstrip("?")
    if len(q)>350 or re.search(r"[.!?;\n]",q):
        return ()
    from .predicate_memory import nominal_question
    if nominal:=nominal_question(q,choices):
        return nominal
    if m:=_DECLARE.fullmatch(q):
        reverse=bool(_REVERSE.search(q))
        ps=tuple(parse_clause(c) for c in choices)
        if not all(ps):
            return ()
        if m[1]:
            topic=_noun(m[1])
            if not topic or any(p.subject!=topic and p.object!=topic for p in ps):
                return ()
        return tuple(p.complement() if reverse else p for p in ps)
    if re.search(r"\b(?:never|except|least|false|incorrect)\b",q,re.I):
        return ()
    if re.search(r"\bnot\b",q,re.I):
        ps=tuple(_negative_question_clause(q,c) for c in choices)
        return ps if all(ps) and len(set(ps))==len(ps) else ()
    if m:=_A_DESC.fullmatch(q):
        if not _noun(m[1]):
            return ()
        ps=tuple(_make(m[1],"be",c,"present") for c in choices)
    else:
        ps=tuple(_question_clause(q,c) for c in choices)
    return ps if all(ps) else ()


def semantic_query(ps):
    """Candidate-neutral anchors; never a solved answer or full question."""
    if len(ps)<2 or len(set(ps))!=len(ps):
        return None
    if len({(p.subject,p.predicate,p.tense) for p in ps})==1:
        return " ".join((ps[0].subject,ps[0].predicate.removeprefix("nominal:")))
    if len({(p.object,p.predicate,p.tense) for p in ps})==1:
        return " ".join((ps[0].predicate,ps[0].object))
    return None


class 意味関係記憶作用:
    名称="参照関係寄与:意味関係記憶"
    def __init__(self,question,choices,records,session):
        self.question=question
        self.choices=tuple(choices)
        self.hypotheses=hypotheses(question,choices)
        self.records={r.識別子:r for r in records}
        self.session=session
        self.index=defaultdict(list)
        self.seen=set()
        self.auxiliary={}
        self.graph_cache={}

    @property
    def applicable(self):
        return bool(self.hypotheses)

    def 評価群(self,context,candidates):
        from .reasoning_memory import unscoped
        from minidora.模型 import 関係寄与
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.records)
        if self.session:
            refs.update(self.session.records_by_id)
        for key,r in refs.items():
            if key not in self.seen:
                self.seen.add(key)
                if unscoped(r):
                    ws = self.session.memory.semantic(key) if self.session and key in self.session.memory.records else parse_text(key,r.内容)
                    for w in ws:
                        self.index[w.clause].append(w)
                    from .predicate_memory import parse_auxiliary
                    from .fact_graph import parse_facts
                    nominal,rules=(self.session.memory.predicate_auxiliary(key)
                                   if self.session and key in self.session.memory.records else parse_auxiliary(key,r.内容))
                    facts=(self.session.memory.facts[key] if self.session and key in self.session.memory.facts
                           else tuple(parse_facts(key,r.内容)))
                    self.auxiliary[key]=(nominal,rules,facts)
                    for w in nominal:
                        self.index[w.clause].append(w)
                    self.graph_cache.clear()
        # All original records are audited, including those outside a narrowed
        # active view; the actual supporting witness must remain active.
        from .predicate_memory import PredicateGraph
        def graph(scope=None):
            key=None if scope is None else frozenset(scope)
            if key not in self.graph_cache:
                rows=[v for k,v in self.auxiliary.items() if key is None or k in key]
                self.graph_cache[key]=PredicateGraph(
                    (w for ws in self.index.values() for w in ws if key is None or w.source in key),
                    (r for _,rules,_ in rows for r in rules),
                    (f for _,_,fs in rows for f in fs))
            return self.graph_cache[key]
        def evidence(p,scope=None):
            result=list(graph(scope).prove(p).supported)
            # "What is the capital of X?" permits explicit definite
            # identification in either direction, not an indefinite type.
            m=_IDENT_WH.fullmatch(self.question.strip().rstrip("?"))
            if p.predicate=="be" and m and m[2].lower().startswith("the "):
                result.extend(w for w in self.index[Clause(p.object,"be",p.subject,p.tense,p.positive)]
                              if scope is None or w.source in scope)
            return result
        pairs=[(evidence(p),evidence(p.complement())) for p in self.hypotheses]
        if any(y and n for y,n in pairs) or sum(bool(y) for y,n in pairs)!=1:
            return {}
        found={}
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        for cid,c in candidates:
            if not c.証拠利用可 or c.表層 not in self.choices:
                continue
            p=self.hypotheses[self.choices.index(c.表層)]
            witnesses=tuple(f"{w.source}: {w.span}" for w in evidence(p,active))
            if witnesses:
                found[cid]=関係寄与(self.名称,1,witnesses)
        return found
