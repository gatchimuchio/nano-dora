# SPDX-License-Identifier: Apache-2.0
"""Exact multiword paraphrases preserving full feature conjunctions and explicit scope."""
import re
from dataclasses import replace
from functools import lru_cache
from mmlu_r34n_constraints import guarded
from mmlu_r30n_semantic_rewrite import rewrite as prior
from mmlu_semantic_features import witness,prepare
from mmlu_semantic_queries import project
from mmlu_r37n_kb import kb
from mmlu_r31n_vignette_frames import span
_EQ=(
 ("each participant pays","every participant pays"),
 ("submitted bid","bid submitted"),
 ("highest bidder obtains the item","highest bidder receives the item"),
 ("winner pays","winning bidder pays"),
 ("highest bid","largest bid"),
 ("second highest bid","second largest bid"),
 ("minimum acceptable payment","lowest acceptable payment"),
 ("sequentially","one after the other"),
 ("identical allocation rule","same allocation rule"),
 ("exclusive ownership","sole ownership"),
 ("owned object","object owned"),
 ("constant temperature","unchanged temperature"),
 ("constant pressure","unchanged pressure"),
 ("electrical potential difference","difference in electric potential"),
 ("electric current","electrical current"),
 ("net force","resultant force"),
 ("centre of mass","center of mass"),
 ("centre of gravity","center of gravity"),
 ("angular momentum","moment of momentum"),
 ("mass per unit volume","mass divided by volume"),
 ("hydrogen ion concentration","concentration of hydrogen ions"),
 ("single stranded RNA","single-stranded RNA"),
 ("double stranded DNA","double-stranded DNA"),
 ("double stranded RNA","double-stranded RNA"),
 ("binding site","site of binding"),
 ("gene expression","expression of a gene"),
 ("independent observations","observations independent of one another"),
 ("random assignment","assignment at random"),
 ("legal obligation","legally binding duty"),
 ("right of appeal","right to appeal"),
 ("burden of proof","onus of proof"),
 ("price ceiling","maximum legal price"),
 ("quantity demanded","amount demanded"),
 ("market clearing price","market-clearing price"),
 ("reaction time","response latency"),
 ("long term memory","long-term memory"),
 ("short term memory","short-term memory"),
 ("chronological order","time order"),
 ("language family","family of languages"),
 ('standard deviation squared', 'square of the standard deviation'),
 ('square root of variance', 'square root of the variance'),
 ('mutually exclusive events', 'disjoint events'),
 ('same outcome distribution', 'identical outcome distribution'),
 ('nonnegative values', 'values greater than or equal to zero'),
 ('strictly positive values', 'values greater than zero'),
 ('linearly independent vectors', 'vectors that are linearly independent'),
 ('necessary condition', 'condition that is necessary'),
 ('sufficient condition', 'condition that is sufficient'),
 ('one to one mapping', 'one-to-one mapping'),
 ('many to one mapping', 'many-to-one mapping'),
 ('strongly connected components', 'strongly-connected components'),
 ('directed acyclic graph', 'acyclic directed graph'),
 ('read only memory', 'read-only memory'),
 ('random access memory', 'random-access memory'),
 ('finite state machine', 'finite-state machine'),
 ('last in first out', 'last-in first-out'),
 ('first in first out', 'first-in first-out'),
 ('non volatile memory', 'nonvolatile memory'),
 ('steady state operation', 'steady-state operation'),
 ('point of application', 'application point'),
 ('cross sectional area', 'cross-sectional area'),
 ('mass flow rate', 'rate of mass flow'),
 ('coefficient of friction', 'friction coefficient'),
 ('electric potential energy', 'electrical potential energy'),
 ('thermal energy transfer', 'transfer of thermal energy'),
 ('reversible chemical reaction', 'chemical reaction that is reversible'),
 ('rate determining step', 'rate-determining step'),
 ('oxidation state', 'oxidation number'),
 ('intracellular fluid', 'fluid inside cells'),
 ('extracellular fluid', 'fluid outside cells'),
 ('chromosome pair', 'pair of chromosomes'),
 ('enzyme substrate complex', 'enzyme-substrate complex'),
 ('antigen antibody complex', 'antigen-antibody complex'),
 ('protein coding gene', 'protein-coding gene'),
 ('protein synthesis', 'synthesis of protein'),
 ('energy expenditure', 'expenditure of energy'),
 ('market share', 'share of the market'),
 ('per capita income', 'income per person'),
 ('private ownership', 'ownership by private parties'),
 ('subject matter jurisdiction', 'subject-matter jurisdiction'),
 ('working memory capacity', 'capacity of working memory'),
 ('observational learning', 'learning by observation'),
 ('self efficacy', 'self-efficacy'),
 ('cause and effect relationship', 'causal relationship'),
 ('empirical observation', 'observation based on experience'),
 ('chronological sequence', 'sequence in chronological order'),
)
_sub={v.lower():a[0].lower() for a in _EQ for v in a}
_pat=re.compile(r"(?<![\w-])(?:"+"|".join(map(re.escape,sorted(_sub,key=len,reverse=True)))+r")(?![\w-])")
def rewrite(s):return _pat.sub(lambda m:_sub[m[0]],prior(s))
@lru_cache(maxsize=24000)
def converted(c):return replace(c,criteria=tuple(tuple(dict.fromkeys(rewrite(x) for x in a)) for a in c.criteria))
@guarded
def infer(q,choices):
    req=project(q)
    if not req or not req.polarity or req.mode not in ("describe","diagnose"):return None
    g=kb();n=g.known(req.target)
    if req.mode=="describe" and n:
        rows=[]
        for i,c in enumerate(choices):
            w=[(d,obs) for d,r in g.concepts.get(n,()) if (obs:=witness(rewrite(c),converted(r)))]
            if w:rows.append((i,w))
        if len(rows)==1:return rows[0][0],"r37_paraphrase_definition",f"{n}; full variant-normalized feature set {rows[0][1]}",n
        return None
    if req.mode!="diagnose":return None
    src=span(req.target)
    if src is None:return None
    data=rewrite(src);prep=prepare(data)
    if prep is None:return None
    ns={g.known(c) for c in choices}-{None}
    domains={d for n in ns for d,_ in g.concepts.get(n,())}
    rows=[]
    for n,rs in g.concepts.items():
        if n in g.ambiguous:continue
        for d,c in rs:
            if d in domains and (w:=witness(data,converted(c),prepared=prep)):rows.append((n,d,w))
    ns={n for n,_,_ in rows}
    if len(ns)!=1:return None
    i=g.select(choices,ns)
    if i is not None:return i,"r37_paraphrase_diagnostic",repr(rows),next(iter(ns))
