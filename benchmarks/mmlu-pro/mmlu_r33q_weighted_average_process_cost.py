# SPDX-License-Identifier: Apache-2.0
"""Weighted-average equivalent units and material/conversion cost reconciliation."""
from mmlu_r33q_support import *
def calc(b,s,t,e,m,x,mc,cc):
    b,s,t,e=ints((b,s,t,e));probability(m,x);nonnegative(mc,cc)
    if b+s!=t+e:raise ValueError("physical flow")
    em=t+e*m;ec=t+e*x;positive(em,ec);u=mc/em;v=cc/ec
    return em,ec,(u,v),t*(u+v),e*(m*u+x*v),u+v
MODELS=(model('weighted average process cost allocation with separately stated cumulative costs and ending completion degrees',{"b":scalar("beginning work in process units"),"s":scalar("units started"),"t":scalar("units transferred out"),"e":scalar("ending work in process units"),"m":rate("ending materials completion"),"x":rate("ending conversion completion"),"mc":scalar("total materials cost to account for"),"cc":scalar("total conversion cost to account for")},'weighted_average_process_cost','Weighted-average equivalent units and material/conversion cost reconciliation.',calc,
(('materials equivalent units', 'number', False), ('conversion equivalent units', 'number', False), ('materials and conversion cost per equivalent unit vector', 'vector', False), ('transferred out cost', 'number', False), ('ending work in process cost', 'number', False), ('cost per completed unit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
