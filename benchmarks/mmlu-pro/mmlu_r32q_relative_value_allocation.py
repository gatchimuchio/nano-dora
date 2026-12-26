# SPDX-License-Identifier: Apache-2.0
"""Independent specified relative standalone value allocation rule."""
from mmlu_r32q_support import *
def alloc(total,s,c):
    nonnegative(total,*s,*c);positive(sum(s));matching(s,c)
    a=tuple(total*x/sum(s) for x in s);m=tuple(x-y for x,y in zip(a,c))
    return a,tuple(x/sum(s) for x in s),m,sum(m),sum(s)-total
MODELS=(model(r"bundle contract with explicit allocation of total consideration in proportion to standalone prices",{"total":scalar("total consideration"),"s":vec("standalone price vector"),"c":vec("direct cost vector")},"relative_allocation","Allocated consideration equals standalone weight times total; margins deduct direct costs.",alloc,(
("allocated consideration vector","vector",False),("allocation share vector","vector",False),("allocated gross margin vector","vector",False),("total gross margin","number",False),("total discount from standalone prices","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
