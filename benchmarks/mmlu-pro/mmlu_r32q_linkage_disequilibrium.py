# SPDX-License-Identifier: Apache-2.0
"""Two-locus haplotype frequencies and linkage disequilibrium measures."""
from mmlu_r32q_support import *
def ld(h):
    if len(h)!=4:raise ValueError("haplotype count")
    nonnegative(*h);positive(sum(h));a,b,c,d=(x/sum(h) for x in h)
    p=a+b;q=a+c
    if not 0<p<1 or not 0<q<1:raise ValueError("polymorphic loci")
    D=a-p*q
    limit=min(p*(1-q),(1-p)*q) if D>=0 else min(p*q,(1-p)*(1-q))
    return p,q,D,D/limit,D*D/(p*(1-p)*q*(1-q))
MODELS=(model(r"two biallelic loci with observed haplotypes ordered ab capital-capital capital-lower lower-capital lower-lower",{"h":vec("haplotype counts")},"ld_measures","Marginal allele frequencies determine expected independent joint; normalize deviation for D prime and squared correlation.",ld,(
("frequency of first capital allele","rate",False),("frequency of second capital allele","rate",False),("signed linkage disequilibrium d","number",False),("signed normalized d prime","number",False),("squared allelic correlation","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
