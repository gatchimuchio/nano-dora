# SPDX-License-Identifier: Apache-2.0
"""One-way fixed-effects ANOVA from group sufficient statistics."""
from mmlu_r32q_support import *
def anova(n,m,s):
    matching(n,m,s);n=ints(n,2,1000000);nonnegative(*s)
    g=len(n);N=sum(n)
    if g<2:raise ValueError("multiple groups")
    grand=dot(n,m)/N
    between=sum(a*(b-grand)**2 for a,b in zip(n,m))
    within=sum((a-1)*c for a,c in zip(n,s))
    positive(within)
    return grand,between,within,between/(g-1)/(within/(N-g)),between/(between+within)
MODELS=(model(r"one-way fixed-effects anova from group sizes means and unbiased sample variances",{"n":vec("group sizes"),"m":vec("group means"),"s":vec("group sample variances")},"anova_summary","Partition total squared deviations into within-group and between-group terms.",anova,(
("grand mean","number",False),("between-group sum of squares","number",False),("within-group sum of squares","number",False),("f statistic","number",False),("eta squared","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
