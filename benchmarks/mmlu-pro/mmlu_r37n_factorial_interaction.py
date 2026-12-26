# SPDX-License-Identifier: Apache-2.0
"""Standard factorial interaction effect."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the factorial interaction effect of ([a-z][a-z0-9_, ]*)",t)
    if not m:return None
    if len(m[1].split(","))<2:return None
    v=contrast(f,c,m[1])/F(len(c),2)
    return result("r37_factorial_interaction","Standard factorial interaction effect",v,choices)
