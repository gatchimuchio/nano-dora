# SPDX-License-Identifier: Apache-2.0
"""Number of reachable markings."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"how many markings are reachable",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    return result("r37_petri_marking_count","unique reachable markings",len(dist),choices)
