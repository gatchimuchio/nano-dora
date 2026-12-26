# SPDX-License-Identifier: Apache-2.0
"""Abstract simultaneous reaction extent bookkeeping for an arbitrary stoichiometric matrix."""
from mmlu_r32q_support import *
def ext(n,S,x):
    scalar_grid(S)
    if len(S)!=len(n) or len(S[0])!=len(x):raise ValueError("reaction dimensions")
    nonnegative(*n);nonnegative(*x)
    final=tuple(a+dot(r,x) for a,r in zip(n,S));nonnegative(*final);positive(sum(final))
    return final,sum(final),tuple(v/sum(final) for v in final),sum(final)-sum(n),tuple(a-b for a,b in zip(final,n))
MODELS=(model(r"abstract multi-reaction stoichiometric accounting with species rows reaction columns and nonnegative extents",{"n":vec("initial species amounts"),"S":mat("stoichiometric coefficient matrix"),"x":vec("reaction extents")},"reaction_extent","Add stoichiometric changes S times extent to initial species amounts.",ext,(
("final species amounts vector","vector",False),("total final amount","number",False),("final mole fraction vector","vector",False),("net change of total amount","number",False),("species amount changes vector","vector",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
