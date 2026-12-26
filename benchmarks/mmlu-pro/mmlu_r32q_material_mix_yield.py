# SPDX-License-Identifier: Apache-2.0
"""Standard material cost mix and yield variance decomposition."""
from mmlu_r32q_support import *
def mix(q,p,a,c):
    matching(q,p,a,c);nonnegative(*q,*p,*a,*c);positive(sum(q),sum(a))
    revised=tuple(sum(a)*x/sum(q) for x in q)
    mixv=dot(tuple(x-y for x,y in zip(a,revised)),p)
    yieldv=dot(tuple(x-y for x,y in zip(revised,q)),p)
    pricev=dot(a,tuple(x-y for x,y in zip(c,p)))
    rec=mixv+yieldv+pricev
    return mixv,yieldv,pricev,mixv+yieldv,rec
MODELS=(model(r"standard costing material variance with standard quantities allowed for actual output and positive numbers denoting unfavorable costs",{"q":vec("standard allowed quantities"),"p":vec("standard prices"),"a":vec("actual quantities"),"c":vec("actual prices")},"material_mix_yield","Revised mix scales standard quantities to observed total input; price effects use actual quantities.",mix,(
("material mix variance","number",False),("material yield variance","number",False),("material price variance","number",False),("total material quantity variance","number",False),("total material cost variance","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
