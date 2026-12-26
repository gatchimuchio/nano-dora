# SPDX-License-Identifier: Apache-2.0
"""exact equally-weighted nonnegative income distribution statistics."""
from mmlu_r31q_support import *
def concentration(incomes):
    nonnegative(*incomes);positive(sum(incomes))
    xs=sorted(incomes);n=len(xs)
    return sum((2*i-n-1)*x for i,x in enumerate(xs,1))/(n*sum(xs))
def bottom(incomes,k):
    nonnegative(*incomes);positive(sum(incomes));integer(k,0,len(incomes))
    return sum(sorted(incomes)[:int(k)])/sum(incomes)
MODELS=(
Model(r"income distribution of equally weighted households with nonnegative incomes",{"incomes":vec("household incomes in common currency units")},{
r"gini coefficient":out("income_gini","sorted weighted differences divided by n times total income.",concentration,"rate"),
r"mean household income":out("income_mean","total income divided by household count.",lambda incomes:sum(incomes)/len(incomes))}),
Model(r"lorenz curve for equally weighted households with nonnegative incomes",{"incomes":vec("household incomes in common currency units"),"k":scalar("number of poorest households")},{
r"cumulative income share of specified bottom households":out("lorenz_point","bottom k income sum divided by total income.",bottom,"rate")}))
def infer(question,choices):return infer_models(question,choices,MODELS)
