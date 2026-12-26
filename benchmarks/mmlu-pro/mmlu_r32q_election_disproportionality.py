# SPDX-License-Identifier: Apache-2.0
"""Vote-seat proportionality indices and largest over/underrepresentation."""
from mmlu_r32q_support import *
def election(v,s):
    matching(v,s);nonnegative(*v,*s);positive(sum(v),sum(s))
    V=tuple(x/sum(v) for x in v);S=tuple(x/sum(s) for x in s);d=tuple(x-y for x,y in zip(S,V))
    return sqrt(sum(x*x for x in d)/2),sum(abs(x) for x in d)/2,d,max(d),min(d)
MODELS=(model(r"aggregate election results for proportionality analysis of party vote and seat shares",{"v":vec("vote counts"),"s":vec("seat counts")},"electoral_disproportionality","Gallagher squared and Loosemore-Hanby absolute deviation indices.",election,(
("gallagher disproportionality index as share","rate",True),("loosemore-hanby disproportionality index as share","rate",False),("seat share minus vote share vector","vector",False),("largest seat overrepresentation share","rate",False),("most negative seat representation share","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
