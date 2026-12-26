# SPDX-License-Identifier: Apache-2.0
"""Relative pair worth determines choice probability; weighted matchup counts give expected wins."""
from mmlu_r35q_support import *
def calc(w,a,n):
    matching(w,n);positive(*w);n=ints(n,0,100000);a=integer(a,1,len(w))-1
    if n[a]!=0 or sum(n)<=0:raise ValueError("no self contests and nonempty schedule")
    p=[F(0) if i==a else w[a]/(w[a]+x) for i,x in enumerate(w)];z=dot(p,n)
    return p,z,sum(n)-z,z/sum(n)
MODELS=(model('abstract probabilistic paired comparisons with independent positive bradley terry worth scores',{'w':vec('positive alternative worth scores vector'),'a':scalar('focal alternative one based index'),'n':vec('focal match counts against each alternative vector')},'bradley_terry_pair_choice','Relative pair worth determines choice probability; weighted matchup counts give expected wins.',calc,
(('focal win probability by alternative vector with self zero', 'vector', False), ('expected focal wins', 'number', False), ('expected focal losses', 'number', False), ('expected focal win fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
