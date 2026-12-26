# SPDX-License-Identifier: Apache-2.0
"""Use independent but distinct gamete sources to calculate unphased cross-pool genotype probabilities."""
from mmlu_r37q_support import *
def calc(p,q):
    if len(p)!=3 or len(q)!=3:raise ValueError("three alleles")
    total_prob(p);total_prob(q);hom=tuple(a*b for a,b in zip(p,q));het=tuple(p[i]*q[j]+p[j]*q[i] for i,j in ((0,1),(0,2),(1,2)))
    return hom,het,sum(hom),sum(het)
MODELS=(model('random union of gametes with distinct three allele frequency vectors in two parental pools',{'p':vec('first parental pool allele frequency vector'),'q':vec('second parental pool allele frequency vector')},'asymmetric_parental_gamete_genotypes','Use independent but distinct gamete sources to calculate unphased cross-pool genotype probabilities.',calc,(('homozygote probability vector in allele order', 'vector', False), ('heterozygote probability vector in pairs zero one zero two one two', 'vector', False), ('total homozygosity', 'rate', False), ('total heterozygosity', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
