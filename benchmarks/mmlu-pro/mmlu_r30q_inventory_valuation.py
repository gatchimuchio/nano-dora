# SPDX-License-Identifier: Apache-2.0
"""Perpetual/periodic inventory cost-flow layers."""
from mmlu_r30q_support import *

def cost(units,prices,sales,method,kind):
    if len(units)!=len(prices) or not units or min(prices)<0:raise ValueError("cost layers")
    units=tuple(integer(x) for x in units);s=integer(sales)
    if not 0<=s<=sum(units) or sum(units)==0:raise ValueError("invalid sales")
    total=sum(x*y for x,y in zip(units,prices))
    if method=="average":out=total/sum(units)*s
    else:
        order=list(zip(units,prices))
        if method=="lifo":order.reverse()
        out=F(0)
        for n,p in order:
            a=min(n,s);out+=a*p;s-=a
    return out if kind=="cogs" else total-out

MODELS=tuple(Model(r"periodic inventory (?:cost flow )?using "+m,{"units":vec("units acquired in chronological layers|layer quantities"),"prices":vec("unit costs in corresponding layers|layer unit costs"),"sales":scalar("units sold")},{
 r"cost of goods sold|cogs":out("inventory_"+m+"_cogs","exact inventory layer allocation under selected cost-flow rule",lambda method=m,**v:cost(**v,method=method,kind="cogs"),kind="cash"),
 r"ending inventory (?:cost|value)":out("inventory_"+m+"_ending","total available inventory value minus allocated cost of sales",lambda method=m,**v:cost(**v,method=method,kind="ending"),kind="cash")
 }) for m in ("fifo","lifo","average"))
def infer(question,choices):return infer_models(question,choices,MODELS)
