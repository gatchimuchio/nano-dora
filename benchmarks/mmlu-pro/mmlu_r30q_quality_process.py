# SPDX-License-Identifier: Apache-2.0
"""Statistical process capability and productivity measurement."""
from mmlu_r30q_support import *
def cap(l,u,m,s,kind):
    positive(u-l,s);a=(u-m)/(3*s);b=(m-l)/(3*s)
    return {"cp":(u-l)/(6*s),"cpk":min(a,b),"upper":a,"lower":b}[kind]
def defects(d,u,o,kind):
    u=integer(u,1,10**12);o=integer(o,1,10**6);d=integer(d,0,10**12)
    if d>u*o:raise ValueError("too many defects")
    p=F(d,u*o);return p*10**6 if kind=="dpmo" else p
def learning(a,b,n,kind):
    positive(a,b);probability(b);n=integer(n,1,10**7)
    if b<=F(1,2):raise ValueError("nonpositive marginal work implied by cumulative curve")
    mean=lambda n:float(a)*float(n)**math.log2(float(b))
    return {"mean":lambda:mean(n),"total":lambda:n*mean(n),"unit":lambda:n*mean(n)-((n-1)*mean(n-1) if n>1 else 0)}[kind]()
MODELS=(
 Model(r"in-control normally distributed process capability model",{"l":scalar("lower specification limit|lsl"),"u":scalar("upper specification limit|usl"),"m":scalar("process mean"),"s":scalar("process standard deviation")},{
 target:out("process_"+k,"specification margin relative to process standard deviation",lambda k=k,**v:cap(**v,kind=k))
 for target,k in ((r"cp","cp"),(r"cpk","cpk"),(r"upper one-sided capability index","upper"),(r"lower one-sided capability index","lower"))}),
 Model(r"defect opportunities measurement|six sigma opportunity-count model",{"d":scalar("defects observed|defect count"),"u":scalar("units inspected|units"),"o":scalar("opportunities per unit")},{
 r"defects per million opportunities|dpmo":out("process_dpmo","one million times defect count divided by opportunities",lambda **v:defects(**v,kind="dpmo")),
 r"defects per opportunity":out("process_dpo","defect count divided by opportunities",lambda **v:defects(**v,kind="dpo"),kind="rate")}),
 Model(r"cumulative-average learning curve with constant doubling learning rate",{"a":scalar("first unit time"),"b":rate("doubling learning rate|learning rate"),"n":scalar("cumulative units")},{
 target:out("learning_curve_"+k,"cumulative-average time=a*n^log2(learning rate); derive total or marginal time",lambda k=k,**v:learning(**v,kind=k),approx=True)
 for target,k in ((r"cumulative average unit time","mean"),(r"total cumulative time","total"),(r"time for the final unit","unit"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
