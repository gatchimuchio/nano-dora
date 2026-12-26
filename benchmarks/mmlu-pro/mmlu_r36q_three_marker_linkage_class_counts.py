# SPDX-License-Identifier: Apache-2.0
"""Compute interval recombinant fractions and coefficient of coincidence from eight explicit class totals."""
from mmlu_r36q_support import *
def calc(N,A,B,D):
    if any(len(v)!=2 for v in (N,A,B,D)):raise ValueError("reciprocal class pairs")
    counts=tuple(sum(ints(v,0,1000000)) for v in (N,A,B,D));a,b,c,d=counts;n=sum(counts)
    positive(n);r=F(b+d,n);s=F(c+d,n);positive(r,s)
    if r>F(1,2) or s>F(1,2):raise ValueError("interval fraction")
    e=n*r*s;q=F(d,n)/(r*s)
    return r,s,F(b+c,n),e,q,1-q
MODELS=(model('hypothetical three marker testcross with explicitly classified noncrossovers single interval crossovers and double crossovers',{'N':vec('noncrossover class pair counts'),'A':vec('first interval single crossover pair counts'),'B':vec('second interval single crossover pair counts'),'D':vec('double crossover class pair counts')},'three_marker_linkage_class_counts','Compute interval recombinant fractions and coefficient of coincidence from eight explicit class totals.',calc,
(('first interval recombinant fraction', 'rate', False), ('second interval recombinant fraction', 'rate', False), ('outside marker recombinant fraction', 'rate', False), ('expected independent double crossover count', 'number', False), ('coefficient of coincidence', 'number', False), ('interference coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
