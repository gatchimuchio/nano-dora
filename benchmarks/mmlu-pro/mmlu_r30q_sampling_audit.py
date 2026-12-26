# SPDX-License-Identifier: Apache-2.0
"""Survey sampling, finite-population correction and diagnostic rates."""
from mmlu_r30q_support import *

def ht(y,p):
    if len(y)!=len(p) or not all(0<x<=1 for x in p):raise ValueError("valid inclusion probabilities")
    return sum(a/b for a,b in zip(y,p))

def fpc(n,N,s):
    n,N=integer(n,1),integer(N,1)
    nonnegative(s)
    if not n<=N or N==1:raise ValueError("invalid sampling fraction")
    return math.sqrt(float(s*s/n*F(N-n,N-1)))

def kappa(t):
    if len(t)!=len(t[0]) or any(x.denominator!=1 or x<0 for row in t for x in row):raise ValueError("square nonnegative contingency")
    n=sum(sum(row) for row in t)
    positive(n)
    po=sum(t[i][i] for i in range(len(t)))/n
    pe=sum(sum(t[i])*sum(row[i] for row in t) for i in range(len(t)))/n**2
    if pe==1:raise ValueError("undefined kappa")
    return (po-pe)/(1-pe)

MODELS=(
 Model(r"horvitz-thompson survey estimation",{"y":vec("observed values|sampled values"),"p":vec("unit inclusion probabilities|inclusion probabilities")},{
 r"estimated population total":out("horvitz_thompson","sum of sampled values weighted by reciprocal inclusion probabilities",ht)}),
 Model(r"simple random sample without replacement using population standard deviation",{"n":scalar("sample size"),"N":scalar("population size"),"s":scalar("population standard deviation")},{
 r"standard error of (?:the )?mean":out("finite_population_se","SD/sqrt(n) times sqrt((N-n)/(N-1))",fpc,approx=True)}),
 Model(r"two-rater classification agreement model|cohen's kappa model",{"t":mat("agreement counts|rater contingency table")},{
 r"cohen's kappa|kappa":out("cohen_kappa","chance-adjusted agreement using observed diagonal and marginal expected agreement",kappa,approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
