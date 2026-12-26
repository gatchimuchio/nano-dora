# SPDX-License-Identifier: Apache-2.0
"""Economic production quantity, stochastic stock policy, and single-period inventory."""
from math import sqrt,ceil
from statistics import NormalDist
import re
from mmlu_record_model import parse,require,positive,nonnegative,rates,output
from mmlu_model_support import clean,seq,SEQ,result
FIELDS={
 "demand":(("annual demand","annual demand units"),"number"),
 "production":(("annual production rate","production rate per year"),"number"),
 "setup":(("setup cost","setup cost per run"),"cash"),
 "holding":(("annual holding cost per unit","holding cost per unit per year"),"cash"),
 "buy":(("unit purchase cost","purchase cost per unit"),"cash"),
 "sale":(("unit selling price","selling price per unit"),"cash"),
 "salvage":(("unit salvage value","salvage value per unit"),"cash"),
 "mean":(("mean demand during lead time","mean lead-time demand","mean seasonal demand"),"number"),
 "sd":(("standard deviation of demand during lead time","lead-time demand standard deviation","seasonal demand standard deviation"),"number"),
 "service":(("cycle service level","target cycle service level"),"rate"),
 "order_point":(("reorder point","reorder level"),"number"),
 "backorder":(("stockout penalty per unit","shortage penalty per unit"),"cash")
}
def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if p:
            d,t=p;g=lambda *k:require(d,*k)
            def emit(tag,trace,v,kind="number"):return output("inventory",tag,trace,v,choices,kind,units=("units","items"))
            if t in ("economic production quantity","epq","maximum inventory under economic production quantity","average inventory under economic production quantity","annual setup cost under economic production quantity","annual holding cost under economic production quantity"):
                dem,prod,s,h=g("demand","production","setup","holding");positive(dem,prod,s,h,prod-dem)
                fraction=1-dem/prod;qty=sqrt(2*dem*s/(h*fraction));mx=qty*fraction
                v=qty if t in ("economic production quantity","epq") else mx if t.startswith("maximum") else mx/2 if t.startswith("average") else dem*s/qty if "setup" in t else h*mx/2
                return emit("epq","production runs accumulate inventory at production minus demand rate; optimize setup + holding",v,"cash" if "cost" in t else "number")
            if t in ("normal lead-time safety stock","normal lead-time reorder point","normal lead-time cycle service level"):
                if t.endswith("service level"):
                    m,s,r=g("mean","sd","order_point");positive(s);nonnegative(m,r);v=NormalDist(float(m),float(s)).cdf(float(r));return emit("service","P(D during lead time ≤ reorder point)",v,"rate")
                if "safety" in t:
                    s,c=g("sd","service");m=0
                else:m,s,c=g("mean","sd","service");nonnegative(m)
                positive(s)
                if not .5<=c<1:return None
                v=m+s*NormalDist().inv_cdf(float(c))
                return emit("safety_stock","normal quantile times lead-time demand SD, plus stated mean for reorder point",v)
            if t in ("newsvendor critical ratio","optimal newsvendor order quantity for continuous normal demand"):
                keys=["buy","sale","salvage"]+(["backorder"] if "backorder" in d else [])+(["mean","sd"] if "quantity" in t else [])
                g(*keys);c,p,s=(d[k] for k in ("buy","sale","salvage"));nonnegative(c,p,s,d.get("backorder",0))
                if not s<c<p:return None
                u=p-c+d.get("backorder",0);o=c-s;ratio=u/(u+o)
                if "quantity" not in t:return emit("newsvendor_ratio","underage cost / (underage + overage costs)",ratio,"rate")
                m,s=d["mean"],d["sd"];nonnegative(m);positive(s);v=m+s*NormalDist().inv_cdf(float(ratio))
                if v<0:return None
                return emit("newsvendor_normal","choose the continuous demand fractile cost ratio",v)
        q=clean(question)
        m=re.fullmatch(rf"discrete newsvendor model:\s*demand outcomes\s*=\s*({SEQ});\s*probabilities\s*=\s*({SEQ});\s*critical ratio\s*=\s*(\d+(?:\.\d+)?(?:/\d+)?|\.\d+)\s*[.;]\s*(?:find|what is|calculate) (?:the )?optimal integer order quantity",q)
        if m:
            from mmlu_model_support import number
            x,p=seq(m[1]),seq(m[2]);r=number(m[3])
            if len(x)!=len(p) or len(set(x))!=len(x) or min(x)<0 or any(a.denominator!=1 for a in x) or min(p)<=0 or sum(p)!=1 or not 0<r<1:return None
            total=0
            for v,pr in sorted(zip(x,p)):
                total+=pr
                if total==r:return None # optimal interval may be nonunique
                if total>r:return result("inventory_newsvendor_discrete","first demand outcome whose cumulative probability strictly exceeds the critical cost ratio",v,choices)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
