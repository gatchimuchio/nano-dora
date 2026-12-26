# SPDX-License-Identifier: Apache-2.0
"""Compute genotype homozygosity and expected heterozygosity, effective allele count and unordered genotype frequencies."""
from mmlu_r36q_support import *
def calc(p):
    total_prob(p)
    if len(p)<3:raise ValueError("multiallele")
    q=dot(p,p);h=1-q
    return q,h,1/q,tuple(x*x for x in p),tuple(2*p[i]*p[j] for i in range(len(p)) for j in range(i+1,len(p)))
MODELS=(model('random mating diploid population with explicit multiallele frequencies at one neutral autosomal locus',{'p':vec('normalized allele frequency vector')},'multiallelic_random_mating_diversity','Compute genotype homozygosity and expected heterozygosity, effective allele count and unordered genotype frequencies.',calc,
(('expected homozygosity', 'rate', False), ('expected heterozygosity', 'rate', False), ('effective allele number', 'number', False), ('homozygote genotype fraction vector', 'vector', False), ('unordered heterozygote fraction vector lexicographic', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
