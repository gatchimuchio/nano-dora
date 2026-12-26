# SPDX-License-Identifier: Apache-2.0
"""Price index numbers and contribution decomposition of growth."""
from mmlu_r30q_support import *

def index(p0,p1,q0,q1,kind):
    if len({len(x) for x in (p0,p1,q0,q1)})!=1 or min(p0+p1)<=0 or min(q0+q1)<0:raise ValueError("matched valid price and quantity baskets")
    agg=lambda p,q:sum(x*y for x,y in zip(p,q))
    a,b,c,d=agg(p1,q0),agg(p0,q0),agg(p1,q1),agg(p0,q1)
    positive(b,d)
    l=a/b;p=c/d
    if kind=="fisher":return 100*math.sqrt(float(l*p))
    return 100*(l if kind=="laspeyres" else p)

def growth(y,k,l,a):
    probability(a)
    return y-a*k-(1-a)*l

def currency(n,d,f,kind):
    positive(n,d,f)
    # domestic currency per unit of foreign currency
    return f/n if kind=="ratio" else f-n

MODELS=(
 Model(r"price index with base and current prices and quantities on a base-100 scale",{"p0":vec("base prices"),"p1":vec("current prices"),"q0":vec("base quantities"),"q1":vec("current quantities")},{
 r"laspeyres price index":out("laspeyres_price","base-quantity basket current expenditure / base expenditure times 100",lambda **v:index(**v,kind="laspeyres")),
 r"paasche price index":out("paasche_price","current-quantity basket current expenditure / base expenditure times 100",lambda **v:index(**v,kind="paasche")),
 r"fisher(?: ideal)? price index":out("fisher_price","geometric mean of Laspeyres and Paasche price indices",lambda **v:index(**v,kind="fisher"),approx=True)}),
 Model(r"cobb-douglas growth accounting with constant returns and small growth rates",{"y":rate("output growth rate"),"k":rate("capital growth rate"),"l":rate("labor growth rate|labour growth rate"),"a":rate("capital income share")},{
 r"(?:total factor productivity|tfp) growth(?: rate)?":out("solow_residual","subtract factor-share weighted growth rates from output growth",growth,kind="rate")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
