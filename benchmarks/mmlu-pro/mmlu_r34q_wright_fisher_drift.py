# SPDX-License-Identifier: Apache-2.0
"""Expected heterozygosity decays by one minus one over twice population size; allele-frequency variance follows the complementary factor."""
from mmlu_r34q_support import *
def calc(n,t,p):
    n=integer(n,1,10**7);t=integer(t,0,1000);probability(p)
    if (2*n*p).denominator!=1:raise ValueError("initial frequency must correspond to allele count")
    d=(1-F(1,2*n))**t
    return p,2*p*(1-p)*d,p*(1-p)*(1-d),d,1-d
MODELS=(model('neutral ideal diploid wright fisher drift without mutation from a fixed initial allele frequency',{'n':scalar('diploid population size'),'t':scalar('number of generations'),'p':rate('initial first allele frequency')},'wright_fisher_drift','Expected heterozygosity decays by one minus one over twice population size; allele-frequency variance follows the complementary factor.',calc,
(('expected first allele frequency', 'rate', False), ('expected heterozygosity after specified generations', 'rate', False), ('allele frequency variance after specified generations', 'number', False), ('remaining expected fraction of initial heterozygosity factor', 'rate', False), ('cumulative drift inbreeding coefficient', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
