# SPDX-License-Identifier: Apache-2.0
"""Hypothetical one-locus population genotype frequency with inbreeding parameter."""
from mmlu_r33q_support import *
def calc(p,f):
    probability(p,f);q=1-p;h=2*p*q;d=f*p*q
    return p*p+d,h-2*d,q*q+d,h,2*d
MODELS=(model('hypothetical diploid biallelic population genotype frequencies under inbreeding coefficient model',{"p":rate("frequency of allele a"),"f":rate("inbreeding coefficient")},'genotype_inbreeding','Hypothetical one-locus population genotype frequency with inbreeding parameter.',calc,
(('frequency of homozygote aa', 'number', False), ('frequency of heterozygote', 'number', False), ('frequency of other homozygote', 'number', False), ('random mating expected heterozygote frequency', 'number', False), ('absolute reduction of heterozygosity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
