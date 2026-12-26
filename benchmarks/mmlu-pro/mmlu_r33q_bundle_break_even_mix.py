# SPDX-License-Identifier: Apache-2.0
"""Fixed integer product sales mix, unit margins and break-even bundle ceiling."""
from mmlu_r33q_support import *
def calc(q,p,v,f):
    matching(q,p,v);q=ints(q,1,10**6);nonnegative(*p,*v,f)
    m=dot(q,tuple(a-b for a,b in zip(p,v)));positive(m);n=math.ceil(f/m);s=dot(q,p)
    return m,n,tuple(n*k for k in q),sum(q)*n,n*s
MODELS=(model('fixed whole bundle sales mix for multiproduct cost volume profit break even',{"q":vec("unit quantities per bundle"),"p":vec("selling prices per unit"),"v":vec("variable costs per unit"),"f":scalar("total fixed costs")},'bundle_break_even_mix','Fixed integer product sales mix, unit margins and break-even bundle ceiling.',calc,
(('contribution margin per bundle', 'number', False), ('minimum whole bundles for break even', 'number', False), ('units by product at break even', 'vector', False), ('total individual units at break even', 'number', False), ('total revenue at whole bundle break even', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
