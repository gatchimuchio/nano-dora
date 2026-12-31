# SPDX-License-Identifier: Apache-2.0
"""Proof-carrying ordinary-language access to the *entire* typed knowledge store.

No similarity scores, votes, dataset metadata, or candidate-specific lexicon.
A supported answer requires explicit directional facts, an explicit category
path, or complete disjoint defining features. A negative assertion is
contradicted only by positive evidence for the very same proposition.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import re
import unicodedata

from mmlu_r39x_composed import kb as previous_kb
from mmlu_model_support import clean
from mmlu_r30n_kb import term
from mmlu_r32n_kb import ROLES as OLD_ROLES, VERBS as OLD_VERBS
from mmlu_r30n_relation import PASSIVE as OLD_PASSIVE
from mmlu_semantic_features import _word
from mmlu_r30n_semantic_rewrite import rewrite as old_rewrite

# Fixed equivalences of terms/locutions; never broad topical word clusters.
_EQ = (
    ("behavior", "behaviour"), ("analyze", "analyse"),
    ("organization", "organisation"), ("optimization", "optimisation"),
    ("color", "colour"), ("labor", "labour"), ("center", "centre"),
    ("fiber", "fibre"), ("tumor", "tumour"), ("estrogen", "oestrogen"),
    ("sulfur", "sulphur"), ("aluminum", "aluminium"), ("gray", "grey"),
    ("signaling", "signalling"), ("modeling", "modelling"),
    ("program", "programme"), ("judgment", "judgement"),
    ("increases", "rises", "goes up"), ("decreases", "falls", "goes down"),
    ("the same time", "simultaneously"), ("each other", "one another"),
    ("in contrast to", "as opposed to"),
    ("equal to", "equivalent to"), ("per unit", "for each unit"),
    ("more than", "greater than"), ("less than", "lower than"),
    ("is made up of", "is composed of", "consists of"),
    ("is located in", "is found in", "is situated in"),
    ("is responsible for", "has the function of"),
    ("is necessary for", "is required for"), ("in response to", "in reaction to"),
    ("nerve cell", "neuron"), ("heart muscle", "cardiac muscle"),
    ("red blood cell", "erythrocyte"), ("white blood cell", "leukocyte"),
    ("blood platelet", "thrombocyte"), ("fat cell", "adipocyte"),
    ("bone-forming cell", "osteoblast"), ("bone-resorbing cell", "osteoclast"),
    ("cell division", "cellular division"), ("programmed cell death", "apoptosis"),
    ("cellular respiration", "cell respiration"), ("plasma membrane", "cell membrane"),
    ("ribonucleic acid", "rna"), ("deoxyribonucleic acid", "dna"),
    ("adenosine triphosphate", "atp"), ("carbon dioxide", "co2"),
    ("sodium chloride", "nacl"), ("hydrogen ion", "proton ion"),
    ("sodium ion", "na+ ion"), ("potassium ion", "k+ ion"),
    ("water-soluble", "hydrophilic"), # ONLY conventional adjective for water-soluble molecule; not surfaces
    ("electrical current", "electric current"),
    ("electrical resistance", "electric resistance"),
    ("direct current", "dc"), ("alternating current", "ac"),
    ("magnetic flux density", "magnetic induction"),
    ("linear momentum", "translational momentum"),
    ("center of gravity", "centre of gravity"), ("center of mass", "centre of mass"),
    ("mass per unit volume", "mass divided by volume"),
    ("market price", "price in market"), ("purchasing power", "buying power"),
    ("gross domestic product", "gdp"), ("gross national income", "gni"),
    ("consumer price index", "cpi"), ("capital expenditure", "capital spending"),
    ("fixed asset", "noncurrent tangible asset"),
    ("annual percentage rate", "apr"),
    ("first in first out", "fifo"), ("last in first out", "lifo"),
    ("return on investment", "roi"), ("lump sum", "single payment"),
    ("central processing unit", "cpu"), ("random access memory", "ram"),
    ("read only memory", "rom"), ("application programming interface", "api"),
    ("domain name system", "dns"), ("structured query language", "sql"),
    ("public key", "asymmetric public key"),
    ("one to one", "injective"), ("onto mapping", "surjective mapping"),
    ("bijection", "bijective map"), ("nonnegative", "greater than or equal to zero"),
    ("arithmetic mean", "arithmetic average"),
    ("sample mean", "sample arithmetic average"),
    ("standard deviation", "root mean square deviation from mean"),
    ("independent variable", "explanatory variable"),
    ("dependent variable", "response variable"),
    ("null hypothesis", "hypothesis of no specified effect"),
    ("false positive", "type i error"), ("false negative", "type ii error"),
    ("law of noncontradiction", "principle of noncontradiction"),
    ("law of excluded middle", "principle of excluded middle"),
    ("categorical imperative", "categorical command"),
    ("moral duty", "ethical duty"), ("civil law jurisdiction", "civil-law jurisdiction"),
    ("written contract", "contract in writing"), ("court of appeal", "appellate court"),
    ("trial court", "court of first instance"), ("legal person", "juridical person"),
    ("prior decision", "earlier decision"), ("before trial", "pretrial"),
    ("following birth", "postnatal"), ("before birth", "prenatal"),
    ("short-term memory", "short term memory"), ("long-term memory", "long term memory"),
    ("conditioned stimulus", "cs stimulus"), ("unconditioned stimulus", "us stimulus"),
    ("conditioned response", "cr response"), ("unconditioned response", "ur response"),
    ("greater likelihood", "higher probability"), ("lower likelihood", "smaller probability"),
)
# Exclude conventional but not logically equivalent general-language
# paraphrases (phenotype, scope and causality must survive normalization).
_EXCLUDE={"in contrast to","water-soluble","fixed asset","equal to","independent variable",
          "dependent variable","null hypothesis","false positive","false negative",
          "categorical imperative","civil law jurisdiction","prior decision","greater likelihood",
          "lower likelihood","hydrogen ion","public key","linear momentum","simultaneously",
          "programmed cell death","standard deviation","nonnegative"}
_EQ=tuple(g for g in _EQ if g[0] not in _EXCLUDE)
_EQMAP={x:g[0] for g in _EQ for x in g}
_EQPAT=re.compile(r"(?<!\w)(?:"+"|".join(map(re.escape,sorted(_EQMAP,key=len,reverse=True)))+r")(?!\w)")
_IRREGULAR={
    "built":"build","builds":"build","building":"build","written":"write","writes":"write","wrote":"write","writing":"write",
    "taught":"teach","teaches":"teach","teaching":"teach","spent":"spend","spends":"spend","spending":"spend",
    "gives":"give","gave":"give","given":"give","giving":"give","taken":"take","taking":"take","takes":"take","took":"take",
    "brought":"bring","brings":"bring","bringing":"bring","paid":"pay","pays":"pay","paying":"pay",
    "sold":"sell","sells":"sell","selling":"sell","bought":"buy","buys":"buy","buying":"buy",
    "found":"found","founded":"found","founding":"found","founds":"found", # found (establish) not find
    "rose":"rise","risen":"rise","rising":"rise","fell":"fall","fallen":"fall","falling":"fall",
    "led":"lead","leads":"lead","leading":"lead","held":"hold","holds":"hold","holding":"hold",
    "fixed":"fix","fixes":"fix","fixing":"fix","bound":"bind","binds":"bind","binding":"bind",
    "drove":"drive","driven":"drive","drives":"drive","driving":"drive",
    "arose":"arise","arisen":"arise","arises":"arise","arising":"arise",
}
for _v in (
    "detect","encode","decode","estimate","classify","compare","control","predict","apply","propagate","inhibit",
    "activate","stimulate","excite","retain","restrict","protect","extract","deliver","receive","process","transmit",
    "promote","distribute","interpret","recruit","synthesize","secrete","represent","facilitate","induce","expand",
    "contract","dissolve","alter","affect","derive","establish","separate","permit","allow","exercise","trigger",
    "preserve","replenish","allocate","reproduce","accumulate","eliminate","exclude","execute","validate","verify",
    "register","reflect","exhibit","require","demonstrate","differ","recognize","recognise","justify","qualify",
    "distinguish","constitute","attribute","associate","improve","minimize","maximize","organize","administer",
    "displace","approximate","stabilize","destabilize","oscillate","propel","integrate","compress","rotate","deform",
):
    _IRREGULAR.setdefault(_v,_v)
    _IRREGULAR.setdefault(_v+("es" if _v.endswith(("s","sh","ch","x","z")) else "s"),_v)
    if _v.endswith("e"):
        _IRREGULAR.setdefault(_v+"d",_v);_IRREGULAR.setdefault(_v[:-1]+"ing",_v)
    elif _v.endswith("y") and _v[-2] not in "aeiou":
        _IRREGULAR.setdefault(_v[:-1]+"ied",_v);_IRREGULAR.setdefault(_v[:-1]+"ies",_v);_IRREGULAR.setdefault(_v+"ing",_v)
    elif _v in ("control","permit","transmit"):
        _IRREGULAR.setdefault(_v+_v[-1]+"ed",_v);_IRREGULAR.setdefault(_v+_v[-1]+"ing",_v)
    else:
        _IRREGULAR.setdefault(_v+"ed",_v);_IRREGULAR.setdefault(_v+"ing",_v)
_IRREGULAR.pop("found",None)
_IRREGULAR.pop("founded",None)
_IRREGULAR.pop("founding",None)
_IRREGULAR.pop("founds",None)

def _plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD",clean(s)) if not unicodedata.combining(c)).replace("’","'").replace("–","-").replace("—","-")

def _identity(s):
    """Orthographic equivalence only; keep numbers and semantic punctuation."""
    s=re.sub(r"^(?:a|an|the)\s+","",_plain(s)).strip(" :;,.\"'")
    s=re.sub(r"(?<=[a-z])-(?=[a-z])"," ",s)
    return tuple(re.findall(r"(?<![\w.])[-+]?\d+(?:\.\d+)?|[a-z0-9]+|[-+<>=/%]",s))

def _tokens(s):
    s=old_rewrite(re.sub(r"(?<=[a-z])-(?=[a-z])"," ",_plain(s)))
    s=_EQPAT.sub(lambda m:_EQMAP[m[0]],s)
    raw=re.findall(r"(?<![\w.])[-+]?\d+(?:\.\d+)?|[a-z0-9]+(?:'[a-z]+)?|[-+<>=/%]",s)
    # Articles and existential auxiliary syntax only; preserve negation,
    # ordering, direction, possession, modality, conditions and number.
    return tuple(_IRREGULAR.get(w,_word(w)) for w in raw if w not in {"a","an","the"})

_BAD=re.compile(r"\b(?:not|never|no|none|neither|nor|except|false|incorrect|unlikely|without|unless|cannot|can't|doesn't|don't|didn't|isn't|aren't|wasn't|weren't|hypothetical|hypothetically)\b")
_RISK=re.compile(r"\b(?:rather than|whereas|however|in contrast|on the other hand|another subject|another group|instead|but not|would have|could have|might have|if instead)\b")
_NOM={"production":"produce","generation":"generate","synthesis":"synthesize","secretion":"secrete","transmission":"transmit",
      "transport":"transport","transfer":"transfer","absorption":"absorb","release":"release","storage":"store",
      "regulation":"regulate","inhibition":"inhibit","activation":"activate","stimulation":"stimulate",
      "movement":"move","reduction":"reduce","formation":"form","removal":"remove","separation":"separate",
      "measurement":"measure","estimation":"estimate","calculation":"calculate","classification":"classify",
      "communication":"communicate","detection":"detect","selection":"select","protection":"protect",
      "prevention":"prevent","maintenance":"maintain","allocation":"allocate","distribution":"distribute",
      "comparison":"compare","evaluation":"evaluate","conversion":"convert","elimination":"eliminate",
      "stabilization":"stabilize","identification":"identify","coordination":"coordinate","assessment":"assess",
      "organization":"organize","integration":"integrate","control":"control","interpretation":"interpret",
      "prediction":"predict","reproduction":"reproduce","replication":"replicate","modification":"modify"}

def _action_key(s):
    q=term(s)
    q=re.sub(r"^(?:to |in order to |the act of |the process of )","",q)
    m=re.fullmatch(r"([a-z]+) of (.+)",q)
    if m and m[1] in _NOM:q=_NOM[m[1]]+" "+m[2]
    return _tokens(q)

_ACTION_ROLES={"function","effect","characteristic","cause","target"}
def _value_key(role,s):
    return _action_key(s) if role in _ACTION_ROLES else _tokens(s)

# All accepted roles are typed, including asymmetric origin/location/source.
ROLES={**OLD_ROLES,
       "main purpose":"function","primary purpose":"function","most important function":"function",
       "main task":"function","chief function":"function","what it does":"function",
       "primary effect":"effect","result":"effect","outcome":"effect","consequence":"effect",
       "principal characteristic":"characteristic","defining characteristic":"characteristic",
       "key characteristic":"characteristic","feature":"characteristic","property":"characteristic",
       "chief feature":"characteristic","primary characteristic":"characteristic",
       "principal component":"component","primary component":"component","constituent":"component",
       "source of production":"origin","site of production":"origin","site of synthesis":"origin",
       "produced substance":"product","main product":"product","final product":"product",
       "primary substrate":"input","substrate":"input","main substrate":"input","measurement unit":"unit",
       "unit of measure":"unit","scientific field":"domain","subject area":"domain","discipline":"domain",
       "administrative center":"seat","administrative centre":"seat","official capital":"capital",
       "associated language":"language","original language":"language","original author":"creator",
       "author of":"creator","composer of":"creator","publication year":"year","year of publication":"year",
       "date of publication":"year","start date":"start_year","end date":"end_year",
       "original source":"source","opposite term":"opposite","antonym":"opposite",
       "parent":"category","classification":"category","category":"category","class":"category",
       "country code":"code","official code":"code","iso code":"code","code":"code"}
VERBS={**OLD_VERBS,
       "has the primary function of":"function","is employed to":"function","is intended to":"function",
       "functions to":"function","has a role in":"function","performs the role of":"function",
       "performs":"function","functions as":"characteristic","has the characteristic of":"characteristic",
       "has the property of":"characteristic","is characterized by":"characteristic",
       "is distinguished by":"characteristic","has a defining feature of":"characteristic",
       "brings about":"effect","gives rise to":"effect","has the effect of":"effect",
       "results from":"cause","is due to":"cause","can be traced to":"cause",
       "originates at":"origin","originates in":"origin","begins in":"origin",
       "is manufactured in":"origin","is synthesized in":"origin",
       "is produced in":"origin","is secreted in":"origin","is generated in":"origin",
       "has as its product":"product","has as a product":"product","has as its input":"input",
       "has as a component":"component","includes":"component","is part of":"part of",
       "is classified as":"category","belongs to":"category","is a member of":"category",
       "is an instance of":"category","is a subtype of":"category",
       "is a kind of":"category","is a type of":"category","has category":"category",
       "was created by":"creator","was invented by":"creator","was sculpted by":"creator",
       "was illustrated by":"creator","was constructed by":"creator",
       "was published in":"year","was released in":"year","was completed in":"year",
       "began in":"start_year","ended in":"end_year","has the code":"code",
       "has its capital in":"capital","has its seat in":"seat","is measured using units of":"unit",
       "is the opposite of":"opposite"}
PASSIVE={**OLD_PASSIVE,"created":"creator","invented":"creator","sculpted":"creator"}
ACTIVE={"write":"creator","compose":"creator","paint":"creator","author":"creator","create":"creator",
        "design":"creator","sculpt":"creator","invent":"creator"}
# Only unambiguous relationship verbs enter the grammar. In particular
# "has", "is about", "related to" and "is associated with" do not.
R="|".join(map(re.escape,sorted(ROLES,key=len,reverse=True)))
V="|".join(map(re.escape,sorted(VERBS,key=len,reverse=True)))
P="|".join(map(re.escape,sorted(PASSIVE,key=len,reverse=True)))
_WH=r"(?:who|what|which(?: one)?(?: of (?:the following|these))?)"
_KIND=r"(?:(?:[a-z-]+ ){0,3}(?:term|concept|principle|theory|process|structure|mechanism|phenomenon|statement|description|method|technique|strategy|event|person|country|city|entity|object|organ|system|protein|enzyme|hormone|cell|device|material|substance|compound|element|work|book|policy|law|factor|model|form|property|characteristic|feature|approach|institution|function|type|example|writer|author|composer|artist|unit|role|product|component|stage))"

class NaturalKnowledge:
    def __init__(self, base=None, supplemental=()):
        self.base=base or previous_kb()
        self.nodes=set(self.base.nodes)-self.base.ambiguous
        self.names=defaultdict(set)
        self.facts=defaultdict(set)
        self.parents=defaultdict(set)
        self.features=defaultdict(list)
        for alias,ns in self.base.aliases.items():
            # Preserve ambiguity; never silently prefer exact known identity.
            self.names[_identity(alias)].update(ns)
        for n in self.nodes:
            self.names[_identity(n)].add(n)
            for d,c in self.base.concepts.get(n,()):
                self.features[n].append((d,c.criteria))
        for (n,r),vs in self.base.facts.items():
            if n in self.nodes:self.facts[n,r].update(vs)
        for n,ps in self.base.parents.items():
            if n in self.nodes:self.parents[n].update(ps)
        # The independent supplemental graph may strengthen an existing sense,
        # never invent a merged identity based solely on topical overlap.
        for d,c in supplemental:
            existing={n for a in (c.name,*c.aliases) if (n:=self.known(a))}
            if len(existing)>1:continue
            old=next(iter(existing),None)
            n=old or term(c.name)
            if not old and self.names.get(_identity(c.name)):continue
            self.nodes.add(n)
            for a in (c.name,*c.aliases):
                key=_identity(a)
                if self.names.get(key,set())-{n}:continue
                self.names[key].add(n)
            self.features[n].append((d,c.criteria))
            for r,v in c.relations:self.facts[n,r].add(v)
            self.parents[n].update(c.parents)
        self.inverse=defaultdict(set)
        for (n,r),vs in self.facts.items():
            if r in {"year","start_year","end_year"} and len({self.value_key(r,v) for v in vs})>1:continue
            for v in vs:self.inverse[r,self.value_key(r,v)].add(n)
        # Use the rarest observed token in at least one full declared feature
        # as a lossless candidate filter. It does not rank or prove answers.
        counts=Counter()
        raw=[]
        for n,records in self.features.items():
            for d,groups in records:
                patterns=tuple(tuple(dict.fromkeys((tuple(_tokens(p)),p) for p in group if _tokens(p))) for group in groups)
                if len(patterns)<2 or any(not g for g in patterns):continue
                raw.append((n,d,patterns))
                counts.update({t for group in patterns for pat,_ in group for t in pat})
        idx=defaultdict(list)
        self.records=tuple(raw)
        for i,(n,d,patterns) in enumerate(raw):
            group=min(patterns,key=lambda g:sum(min(counts[t] for t in pat) for pat,_ in g))
            for pat,_ in group:
                idx[min(pat,key=lambda t:(counts[t],t))].append(i)
        self.feature_index={t:tuple(set(ids)) for t,ids in idx.items()}
        self.by_subject=defaultdict(list)
        for i,(n,d,patterns) in enumerate(raw):self.by_subject[n].append(i)

    def known(self,s):
        ns=self.names.get(_identity(s),())
        n=next(iter(ns)) if len(ns)==1 else None
        return n if n in self.nodes and n not in self.base.ambiguous else None

    def value_key(self,r,s):
        n=self.known(s)
        if n:return ("known",n)
        # Unknown non-identical orthographic aliases remain uninterpreted.
        return ("raw",_value_key(r,s))

    def equal(self,r,a,b):
        ka,kb=self.value_key(r,a),self.value_key(r,b)
        return bool(ka[1]) and ka==kb

    def values(self,n,r):
        n=self.known(n)
        if not n:return ()
        if r=="category":return tuple(sorted(self.parents.get(n,())))
        vs=tuple(sorted(self.facts.get((n,r),())))
        if r in {"year","start_year","end_year"} and len({self.value_key(r,v) for v in vs})>1:return ()
        return vs

    def path(self,n,t):
        a=self.known(n)
        if not a:return ()
        target=self.known(t) or term(t)
        seen={a};queue=[(a,)]
        for route in queue:
            for p in sorted(self.parents.get(route[-1],())):
                p=self.known(p) or term(p)
                if p==target and p!=a:return (*route,p)
                if p not in seen:
                    seen.add(p);queue.append((*route,p))
        return ()

    def holds(self,n,r,o):
        if r=="category":return self.path(n,o)
        vs=self.values(n,r)
        return tuple(v for v in vs if self.equal(r,o,v))

    def subjects(self,r,o):
        if r=="category":return tuple(sorted(n for n in self.nodes if self.path(n,o)))
        return tuple(sorted(self.inverse.get((r,self.value_key(r,o)),())))

    @staticmethod
    def _witness(tokens,patterns):
        # Every feature group must match as an ordered grammatical window.
        # Disjoint windows and all unconsumed polarity markers are checked.
        if not tokens or len(tokens)>320:return ()
        token_set=set(tokens);matches=[]
        for group in patterns:
            hits=[]
            for pat,p in group:
                if not set(pat)<=token_set:continue
                m=len(pat)
                hits.extend((i,i+m,p) for i in range(len(tokens)-m+1) if tokens[i:i+m]==pat)
            if not hits or len(hits)>64:return ()
            matches.append(hits)
        # Exact non-overlap search; don't let overlapping phrase reuse make a
        # fact conjunction appear to have two independent observations.
        budget=[2048]
        def visit(i,used,trace):
            budget[0]-=1
            if budget[0]<0:return ()
            if i==len(matches):
                if any(_BAD.fullmatch(v) and j not in used for j,v in enumerate(tokens)):return ()
                return trace
            for a,b,p in matches[i]:
                pos=set(range(a,b))
                if not used&pos:
                    if rows:=visit(i+1,used|pos,(*trace,p)):return rows
            return ()
        matches.sort(key=len)
        return visit(0,set(),())

    def diagnose(self,text,subject=None):
        if not isinstance(text,str) or len(text)>1800 or _RISK.search(text):return ()
        tokens=_tokens(text)
        if not tokens or len(tokens)>320:return ()
        ids=self.by_subject.get(subject,()) if subject else {i for t in set(tokens) for i in self.feature_index.get(t,())}
        hits=[]
        for i in sorted(ids):
            n,d,patterns=self.records[i]
            if obs:=self._witness(tokens,patterns):hits.append((n,d,obs))
        return tuple(hits)

    def pick(self,choices,values,role="identity"):
        hits=[i for i,c in enumerate(choices) if any(self.equal(role,c,v) for v in values)]
        return hits[0] if len(hits)==1 else None

@lru_cache(maxsize=1)
def knowledge():
    from mmlu_r40k_supplement import RECORDS
    return NaturalKnowledge(supplemental=RECORDS)

def _normalize_question(q):
    # Never drop condition delimiters or operand punctuation.
    return _plain(q).strip(" :?")

def _pack(i,rule,witness,choices):
    return None if i is None else (i,"r40_natural_"+rule,repr(witness),term(choices[i]))

def _forward(g,q,choices):
    # Role request with explicit named subject. No guessed subject boundary.
    forms=(
        rf"{_WH}(?: {_KIND})? (?:is|are|was|were) (?:the |a |an )?({R}) (?:of|for|performed by) (.+)",
        rf"{_WH} (?:best |most accurately |most correctly )?(?:describes|explains|identifies|states) (?:the )?({R}) (?:of|for) (.+)",
        rf"(?:the )?({R}) (?:of|for) (.+?) (?:is|are|was|were)(?: (?:which of the following|what|to|___))?",
        rf"{_WH} (?:is|are|was|were) (.+?)'s ({R})",
    )
    for i,form in enumerate(forms):
        m=re.fullmatch(form,q)
        if m:
            role,s=(m[2],m[1]) if i==3 else (m[1],m[2]);r=ROLES[role];n=g.known(s)
            if n:
                vs=g.values(n,r)
                return _pack(g.pick(choices,vs,r),"forward",(n,r,vs),choices)
    # Common wh-verb questions: retain directionality.
    ask=(
        (r"what (?:does|do|did) (.+?) (?:do|accomplish|perform)","function"),
        (r"what (?:is|are|was|were) (.+?) used (?:for|to do)","function"),
        (r"what (?:does|do|did) (.+?) (?:produce|generate|yield|secrete|synthesize)","product"),
        (r"what (?:does|do|did) (.+?) (?:require|use|consume)","input"),
        (r"what (?:does|do|did) (.+?) (?:cause|result in|lead to)","effect"),
        (r"what (?:does|do|did) (.+?) (?:target|act on)","target"),
        (r"what (?:does|do) (.+?) (?:contain|consist of|include)","component"),
        (r"where (?:is|are|was|were) (.+?) (?:located|found|situated)","location"),
        (r"where (?:does|do|did) (.+?) (?:occur|take place|exist)","location"),
        (r"where (?:does|do|did) (.+?) (?:originate|come from)","origin"),
        (r"who (?:wrote|composed|authored|painted|designed|sculpted|created|invented) (.+)","creator"),
        (r"who (?:is|was) (?:the )?(?:author|writer|composer|creator|artist|designer) (?:of|behind) (.+)","creator"),
        (r"when (?:was|were) (.+?) (?:published|released|created|completed)","year"),
        (r"when (?:did|does) (.+?) (?:begin|start)","start_year"),
        (r"when (?:did|does) (.+?) (?:end|finish)","end_year"),
        (r"in (?:what|which) year (?:was|were) (.+?) (?:published|created|released|completed)","year"),
        (r"in (?:what|which) (?:language|tongue) (?:was|were) (.+?) (?:written|composed)","language"),
        (r"(?:what|which city) (?:is|was) (?:the )?capital of (.+)","capital"),
    )
    for form,r in ask:
        m=re.fullmatch(form,q)
        if m and (n:=g.known(m[1])):
            vs=g.values(n,r)
            return _pack(g.pick(choices,vs,r),"wh_forward",(n,r,vs),choices)
    return None

def _inverse(g,q,choices):
    # Explicit predicates can be conjoined, but split only before a known
    # predicate and never treat a missing or unknown edge as false.
    m=re.fullmatch(rf"{_WH}(?: {_KIND})? ({V}) (.+)",q)
    if m:
        body=m[1]+" "+m[2]
        clauses=re.split(rf"\s*(?:;|,? and(?: also)?)\s+(?=(?:{V}) )",body)
        if len(clauses)>8:return None
        rows=[];sets=[]
        for cl in clauses:
            mm=re.fullmatch(rf"({V}) (.+)",cl)
            if not mm:return None
            r,o=VERBS[mm[1]],mm[2]
            vs=g.subjects(r,o)
            if not vs:return None
            sets.append(set(vs));rows.append((r,o,len(vs)))
        both=set.intersection(*sets)
        return _pack(g.pick(choices,both),"inverse_conjunction",(rows,tuple(sorted(both))),choices)
    # Passive question direction depends on whether relation value is an
    # author-like role or a material product/input.
    m=re.fullmatch(rf"(.+?) (?:is|are|was|were) ({P}) by {_WH}(?: {_KIND})?",q)
    if m:
        r=PASSIVE[m[2]]
        vs=g.values(m[1],r) if r=="creator" else g.subjects(r,m[1])
        return _pack(g.pick(choices,vs,r if r=="creator" else "identity"),"passive_value",(m[1],r,vs),choices)
    m=re.fullmatch(rf"{_WH}(?: {_KIND})? (?:is|are|was|were) ({P}) by (.+)",q)
    if m:
        r=PASSIVE[m[1]]
        vs=g.subjects(r,m[2]) if r=="creator" else g.values(m[2],r)
        return _pack(g.pick(choices,vs,"identity" if r=="creator" else r),"passive_subject",(m[2],r,vs),choices)
    return None

def _subject(g,s,bound):
    s=s.strip(" ,")
    if bound and re.fullmatch(r"(?:it|this (?:concept|term|process|theory|mechanism|method|structure|system|law|principle|phenomenon)|they)",s):
        return bound
    n=g.known(s)
    return n if n and (bound is None or n==bound) else None

# Positive/negative statement proof with explicit edge. The absence of an
# edge is not negative evidence. Unsupported modifiers are retained in value.
_NEG_FORMS={
 "produce":"product","generate":"product","yield":"product","synthesize":"product","secrete":"product",
 "use":"input","require":"input","consume":"input","contain":"component","include":"component",
 "cause":"effect","lead to":"effect","result in":"effect","result from":"cause",
 "occur in":"location","take place in":"location","originate in":"origin","originate from":"origin",
 "target":"target","act on":"target","serve to":"function","function to":"function","perform":"function",
 "bind to":"receptor","belong to":"category","have the property of":"characteristic"}
NV="|".join(map(re.escape,sorted(_NEG_FORMS,key=len,reverse=True)))
def _statement(g,text,bound=None,implicit=False):
    t=text.strip(" :;.")
    if not t or _RISK.search(t):return None
    # Query-scoped pronouns are allowed; subject switches are not.
    m=re.fullmatch(rf"(?:the )?({R}) of (.+?) (?:is|are|was|were) (not )?(.+)",t)
    if m:
        n=_subject(g,m[2],bound);r=ROLES[m[1]];neg=bool(m[3]);o=m[4]
        if n and (vs:=g.holds(n,r,o)):return not neg,(n,r,o,vs,neg)
        return None
    m=re.fullmatch(rf"(.+?) (?:does|do|did) (not )?({NV}) (.+)",t)
    if m:
        n=_subject(g,m[1],bound);r=_NEG_FORMS[m[3]];neg=bool(m[2]);o=m[4]
        if n and (vs:=g.holds(n,r,o)):return not neg,(n,r,o,vs,neg)
        return None
    m=re.fullmatch(rf"(.+?) ({V}) (.+)",t)
    if m:
        n=_subject(g,m[1],bound);r=VERBS[m[2]];o=m[3]
        if n and (vs:=g.holds(n,r,o)):return True,(n,r,o,vs,False)
    m=re.fullmatch(rf"(.+?) (?:is|are|was|were) (not )?({P}) by (.+)",t)
    if m:
        a=_subject(g,m[1],bound);r=PASSIVE[m[3]];neg=bool(m[2])
        n,o=(a,m[4]) if r=="creator" else (g.known(m[4]),m[1])
        if n and (a or bound is None) and (vs:=g.holds(n,r,o)):return not neg,(n,r,o,vs,neg)
    m=re.fullmatch(r"(.+?) (?:is|are|was|were) (not )?(?:an? |the )?(?:kind |type |form |category |subtype |member |instance |example )?of (.+)",t)
    if not m:m=re.fullmatch(r"(.+?) (?:is|are|was|were) (not )?(?:an? |the )?(.+)",t)
    if m:
        n=_subject(g,m[1],bound);o=m[3];neg=bool(m[2])
        if n:
            if g.known(o)==n:return not neg,(n,"identity",o)
            if p:=g.path(n,o):return not neg,(n,"category",p)
            if ws:=g.diagnose(o,n):return not neg,(n,"definition",ws)
    if bound and implicit:
        # Bare predicate choices are licensed only by a question that binds
        # the grammatical subject explicitly ("What is true about X?").
        m=re.fullmatch(rf"({V}) (.+)",t)
        if m:
            r,o=VERBS[m[1]],m[2]
            if vs:=g.holds(bound,r,o):return True,(bound,r,o,vs,False)
        # Explicit defining description of this known subject.
        if ws:=g.diagnose(t,bound):return True,(bound,"definition",ws)
    return None

def _claims(g,text,bound):
    # Independently complete claims separated by semicolons. A repeated
    # predicate after "and" may inherit the single, explicitly bound subject.
    t=_normalize_question(text)
    if len(t)>1800:return None
    parts=re.split(rf"\s*(?:;|,? and(?: also)?)\s+(?=(?:it |the (?:concept|process|term) |(?:{V}) ))",t)
    if len(parts)>8:return None
    rows=tuple(_statement(g,p,bound,implicit=True) for p in parts)
    if any(r is not None and r[0] is False for r in rows):return False,rows
    if rows and all(r is not None and r[0] is True for r in rows):return True,rows
    return None

def _truth(g,q,choices):
    m=re.fullmatch(rf"{_WH}(?: (?:statement|assertion|claim|description|fact))? (?:is|are) (true|false|correct|incorrect) (?:about|regarding|concerning|of) (.+)",q)
    pol=None;bound=None
    if m:pol=m[1] in {"true","correct"};bound=g.known(m[2])
    else:
        m=re.fullmatch(rf"{_WH}(?: (?:statement|assertion|claim|description|fact))? (?:about|regarding|concerning|of) (.+?) (?:is|are) (true|false|correct|incorrect)",q)
        if m:bound=g.known(m[1]);pol=m[2] in {"true","correct"}
        else:
            m=re.fullmatch(rf"(?:regarding|concerning|with respect to|in relation to) (.+?),\s*{_WH}(?: (?:statement|assertion|claim|description|fact))? (?:is|are) (true|false|correct|incorrect)",q)
            if m:bound=g.known(m[1]);pol=m[2] in {"true","correct"}
    # A scoped request with unknown subject cannot be converted to generic.
    if m and bound is None:return None
    if pol is None:
        m=re.fullmatch(rf"{_WH}(?: (?:statement|assertion|claim|description|fact))? (?:is|are) (?:the )?(true|false|correct|incorrect)(?: statement)?",q)
        if not m:return None
        pol=m[1] in {"true","correct"}
    rows=[(i,w) for i,c in enumerate(choices) if (w:=_claims(g,c,bound)) and w[0] is pol]
    if len(rows)!=1:return None
    i,w=rows[0]
    return _pack(i,"explicit_statement_truth",(bound,pol,w),choices)

def _pairs(g,q,choices):
    # Explicit relation labels in question define direction and allowed fact
    # kind. No heuristic guess for unlabeled arbitrary pair options.
    m=re.fullmatch(rf"{_WH}(?: (?:pair|pairing|combination|match))? (?:is|are) (?:correctly matched|correctly paired|the correct match|correct) (?:with respect to|for|in terms of) (.+?) (?:and|to|with) (?:its |their )?({R})",q)
    if not m:return None
    requested=m[1]
    # First noun defines the input slot, not a guessed entity identity.
    if not re.fullmatch(r"(?:term|concept|entity|subject|person|country|city|work|book|device|process|structure|mechanism|element|substance|institution|law|theory|organ|enzyme|event|artist|writer|author|item|name)",requested):return None
    r=ROLES[m[2]];hits=[]
    for i,x in enumerate(choices):
        parts=re.split(r"\s+(?:-|–|—|:|=>|→)\s+|:\s+",_plain(x))
        if len(parts)!=2:continue
        n=g.known(parts[0])
        if n and (ws:=g.holds(n,r,parts[1])):hits.append((i,n,r,parts[1],ws))
    return _pack(hits[0][0],"matched_pair",hits[0][1:],choices) if len(hits)==1 else None

def _definition(g,q,choices):
    m=re.fullmatch(rf"{_WH}(?: (?:statement|description|definition))? (?:best |most accurately |most closely )?(?:describes|defines|characterizes|explains|identifies|represents) (.+)",q)
    if not m:m=re.fullmatch(rf"{_WH}(?: {_KIND})? (?:is|are|would be) (?:the )?(?:best |most accurate )?(?:definition|description|meaning) (?:of|for) (.+)",q)
    if not m:m=re.fullmatch(r"(?:what (?:is|are)|what (?:does|do) (.+?) mean|define) (.+)",q)
    if not m:m=re.fullmatch(r"(?:what (?:does|do) )(.+?) mean",q)
    if not m:m=re.fullmatch(r"(.+?) (?:is|are) (?:best |most accurately )?(?:defined|described|characterized) as(?: which of the following)?",q)
    if m:
        n=g.known(next((x for x in m.groups() if x), ""))
        if n:
            rows=[(i,ws) for i,c in enumerate(choices) if (ws:=g.diagnose(c,n))]
            if len(rows)==1:return _pack(rows[0][0],"complete_definition",(n,rows[0][1]),choices)
    forms=(
        rf"{_WH}(?: {_KIND})? (?:best |most accurately |most closely )?(?:describes|explains|represents|refers to|is characterized by|is defined as|is used to describe|identifies) (.+)",
        r"what (?:is|would be) (?:the )?(?:name|word|term|concept|process|mechanism|theory|principle) (?:used )?(?:for|to describe|to identify|that describes|that refers to|by which) (.+)",
        rf"(.+?)[.;:]\s*{_WH}(?: {_KIND})? (?:best )?(?:describes|explains|fits|applies to|characterizes|represents) (?:this|the) (?:scenario|situation|example|case|description|phenomenon|process)",
        rf"(.+?)[.;:]\s*{_WH}(?: {_KIND})? (?:is (?:being )?(?:illustrated|described|demonstrated|used|applied|involved|shown)|applies|fits|is this)",
        r"(.+?)[.;:]\s*(?:this|the (?:scenario|situation|case|example)) (?:is (?:an? )?example of|illustrates|exemplifies|represents|is known as) (?:which|what)(?: of the following)?(?: [a-z -]{1,75})?",
        r"(.+?) (?:is|are) (?:called|known as|referred to as)(?: which of the following| what|\s*_+)?",
    )
    for form in forms:
        m=re.fullmatch(form,q)
        if m:
            ws=g.diagnose(m[1]);names={n for n,_,_ in ws}
            if len(names)==1:
                return _pack(g.pick(choices,names),"complete_diagnostic",ws,choices)
    return None

def infer(q,choices,*,store=None):
    """New ordinary-language proof reader, reached only after older readers."""
    if not isinstance(q,str) or len(q)>1800 or not 2<=len(choices)<=40:return None
    t=_normalize_question(q)
    if len(t)>1800 or not t or _RISK.search(t):return None
    g=store or knowledge()
    # Truth requests explicitly permit false/incorrect in the *query*.
    if proof:=_truth(g,t,choices):return proof
    if re.search(r"\b(?:except|least likely|incorrect|false|not true|not correct|which.*\bnot\b)\b",t):return None
    matches=[]
    for reader in (_forward,_inverse,_pairs,_definition):
        p=reader(g,t,choices)
        if p is not None:matches.append(p)
    return matches[0] if matches and len({p[0] for p in matches})==1 else None
