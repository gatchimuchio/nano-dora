# SPDX-License-Identifier: Apache-2.0
"""Ecological species richness, diversity and overlap."""
from mmlu_r30q_support import *
def diversity(n,kind):
    n=tuple(integer(x,0,10**12) for x in n);positive(sum(n))
    p=[F(x,sum(n)) for x in n if x]
    if kind=="richness":return len(p)
    if kind=="gini":return 1-sum(x*x for x in p)
    if kind=="reciprocal":return 1/sum(x*x for x in p)
    h=-sum(float(x)*math.log(float(x)) for x in p)
    if kind=="shannon":return h
    if len(p)<2:raise ValueError("undefined evenness")
    return h/math.log(len(p))
def overlap(a,b,j,kind):
    a,b,j=integer(a),integer(b),integer(j)
    if j>min(a,b) or a+b==0:raise ValueError("invalid overlap")
    return F(j,a+b-j) if kind=="jaccard" else F(2*j,a+b)
MODELS=(
 Model(r"ecological community abundance survey",{"n":vec("species counts|species abundances")},{
 target:out("eco_"+k,"evaluate richness or declared diversity index from positive abundance proportions",lambda k=k,**v:diversity(**v,kind=k),approx=k in ("shannon","evenness"))
 for target,k in ((r"species richness","richness"),(r"gini-simpson diversity using relative abundance","gini"),(r"inverse simpson diversity using relative abundance","reciprocal"),(r"shannon diversity using natural logarithms","shannon"),(r"pielou evenness using natural logarithms","evenness"))}),
 Model(r"two ecological species presence inventories",{"a":scalar("species in first inventory"),"b":scalar("species in second inventory"),"j":scalar("species shared by both inventories|shared species")},{
 r"jaccard similarity":out("eco_jaccard","intersection richness divided by union richness",lambda **v:overlap(**v,kind="jaccard")),
 r"sorensen-dice similarity":out("eco_sorensen","twice shared richness divided by total richness",lambda **v:overlap(**v,kind="dice"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
