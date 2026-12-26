# SPDX-License-Identifier: Apache-2.0
"""Hemizygous XY marker rate equals allele probability; independent X copies determine XX genotype distribution."""
from mmlu_r35q_support import *
def calc(q,f):
    probability(q,f);p=1-q
    return q,q*q,2*p*q,p*p,f*q*q+(1-f)*q
MODELS=(model('abstract randomly mating equal allele frequency sex linked xy organism with recessive marker phenotype',{'q':rate('recessive marker allele probability'),'f':rate('fraction of population with two x chromosomes')},'x_linked_hypothetical_allele','Hemizygous XY marker rate equals allele probability; independent X copies determine XX genotype distribution.',calc,
(('recessive marker phenotype rate among xy', 'rate', False), ('homozygous recessive marker rate among xx', 'rate', False), ('heterozygous marker genotype rate among xx', 'rate', False), ('homozygous dominant marker rate among xx', 'rate', False), ('overall recessive marker phenotype rate', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
