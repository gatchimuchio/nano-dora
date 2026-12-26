# SPDX-License-Identifier: Apache-2.0
"""Use exact without replacement combinatorics for mass, tails, mean and variance."""
from mmlu_r37q_support import *
def calc(N,K,d,k):
    N=integer(N,2,1000);K=integer(K,0,N);d=integer(d,0,N);k=integer(k,max(0,d-(N-K)),min(d,K));den=math.comb(N,d)
    p=lambda j:F(binom(K,j)*binom(N-K,d-j),den)
    mu=F(d*K,N);var=d*F(K,N)*(1-F(K,N))*F(N-d,N-1)
    return p(k),sum(p(j) for j in range(k,min(d,K)+1)),mu,var
MODELS=(model('finite population hypergeometric distribution with binary marked status',{'N':scalar('population size'),'K':scalar('marked population count'),'d':scalar('draw size'),'k':scalar('requested marked draw count')},'hypergeometric_distribution_full','Use exact without replacement combinatorics for mass, tails, mean and variance.',calc,(('exact marked draw probability', 'rate', False), ('at least requested marked probability', 'rate', False), ('marked draw expectation', 'number', False), ('marked draw variance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
