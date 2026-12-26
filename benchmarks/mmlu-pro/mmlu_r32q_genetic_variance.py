# SPDX-License-Identifier: Apache-2.0
"""Abstract quantitative genetics variance component reasoning."""
from mmlu_r32q_support import *
def herit(a,d,i,e,s):
    nonnegative(a,d,i,e);g=a+d+i;p=g+e;positive(p)
    return p,g/p,a/p,s*a/p,a
MODELS=(model(r"ideal additive independent quantitative trait variance components with breeder equation for a hypothetical population",{"a":scalar("additive genetic variance"),"d":scalar("dominance variance"),"i":scalar("epistatic variance"),"e":scalar("environmental variance"),"s":scalar("selection differential")},"heritability","Broad and narrow heritability from variance components; hypothetical response via narrow heritability.",herit,(
("phenotypic variance","number",False),("broad-sense heritability","rate",False),("narrow-sense heritability","rate",False),("predicted response to selection","number",False),("additive variance","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
