# SPDX-License-Identifier: Apache-2.0
"""Bond duration/convexity from explicitly timed fixed cash flows."""
from mmlu_r30q_support import *

def duration(c,y,f,kind):
    f=integer(f,1,365)
    if min(c)<0 or sum(c)<=0 or not -1<y<10 or 1+y/f<=0 or len(c)>100:raise ValueError("valid fixed cashflows")
    d=1+y/f
    pv=[v/d**n for n,v in enumerate(c,1)];p=sum(pv)
    macaulay=sum(F(n,f)*v for n,v in enumerate(pv,1))/p
    if kind=="price":return p
    if kind=="macaulay":return macaulay
    if kind=="modified":return macaulay/d
    return sum(F(n*(n+1),f*f)*v for n,v in enumerate(pv,1))/(p*d*d)

def horizon(p,y,d,dy):
    positive(p);nonnegative(d)
    if y<=-1 or y+dy<=-1:raise ValueError("invalid yields")
    return p*(1-d*dy)

MODELS=(
 Model(r"fixed cash flow bond with nominal annual yield compounded per coupon period",{"c":vec("cash flows at successive coupon dates|coupon-date cash flows"),"y":rate("nominal annual yield|annual yield"),"f":scalar("coupon periods per year|compounding periods per year")},{
 r"bond price":out("bond_stream_price","discount each fixed flow by nominal yield divided by periods per year",lambda **v:duration(**v,kind="price"),kind="cash",approx=True),
 r"macaulay duration(?: in years)?":out("bond_macaulay_duration","PV-weighted mean payment time in years",lambda **v:duration(**v,kind="macaulay"),units=("years",),approx=True),
 r"modified duration(?: in years)?":out("bond_modified_duration","Macaulay duration divided by 1+yield/periods",lambda **v:duration(**v,kind="modified"),units=("years",),approx=True),
 r"annual yield convexity":out("bond_cashflow_convexity","second normalized price derivative with respect to nominal annual yield",lambda **v:duration(**v,kind="convexity"),approx=True)}),
 Model(r"first-order bond price sensitivity approximation",{"p":cash("initial bond price"),"y":rate("initial annual yield"),"d":scalar("modified duration"),"dy":rate("annual yield change")},{
 r"approximated new bond price":out("duration_price_approx","P_new=P_old*(1-modified duration*yield change)",horizon,kind="cash",approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
