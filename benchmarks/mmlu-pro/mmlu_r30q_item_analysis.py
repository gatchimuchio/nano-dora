# SPDX-License-Identifier: Apache-2.0
"""Educational item difficulty, discrimination and IRT."""
from mmlu_r30q_support import *
def difficulty(k,n):
    k=integer(k);n=integer(n,1)
    if k>n:raise ValueError("invalid respondents")
    return F(k,n)
def discr(ku,nu,kl,nl):return difficulty(ku,nu)-difficulty(kl,nl)
def logistic(a,b,t,c):
    positive(a);probability(c)
    if c==1:raise ValueError("degenerate model")
    z=float(a*(t-b));w=math.exp(-abs(z))
    return float(c)+float(1-c)*(1/(1+w) if z>=0 else w/(1+w))
MODELS=(
 Model(r"dichotomously scored test item|dichotomous test item",{"k":scalar("number answering correctly|correct responses"),"n":scalar("number of respondents|total responses")},{
 r"(?:classical )?(?:item )?difficulty index":out("classical_item_difficulty","correct responses divided by total responses (classical p index)",difficulty,kind="rate")}),
 Model(r"upper-lower group dichotomous item analysis",{"ku":scalar("upper group correct responses"),"nu":scalar("upper group size"),"kl":scalar("lower group correct responses"),"nl":scalar("lower group size")},{
 r"item discrimination index":out("upper_lower_item_discrimination","upper correct response proportion minus lower correct response proportion",discr,kind="rate")}),
 Model(r"three-parameter logistic irt model with scaling constant one",{"a":scalar("discrimination parameter"),"b":scalar("difficulty parameter"),"t":scalar("person ability"),"c":rate("guessing parameter")},{
 r"probability of a correct response":out("irt_3pl_probability","c+(1-c)/(1+exp(-a*(theta-b)))",logistic,kind="rate",approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
