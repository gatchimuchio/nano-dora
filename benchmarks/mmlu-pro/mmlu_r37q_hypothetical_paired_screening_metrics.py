# SPDX-License-Identifier: Apache-2.0
"""Calculate sensitivities, disagreement and union sensitivity for an abstract paired cohort."""
from mmlu_r37q_support import *
def calc(A):
    scalar_grid(A)
    if len(A)!=2 or len(A[0])!=4:raise ValueError("two rows four categories")
    A=tuple(ints(row,0,10**7) for row in A);p,q=A;P=sum(p);N=sum(q);positive(P,N)
    return F(p[0]+p[1],P),F(p[0]+p[2],P),F(p[0]+p[1]+p[2],P),F(q[1]+q[2]+p[1]+p[2],P+N)
MODELS=(model('hypothetical two binary screening assessments paired against a fixed reference label using complete abstract group counts',{'A':mat('matrix of reference positive rows and both first only second only neither columns')},'hypothetical_paired_screening_metrics','Calculate sensitivities, disagreement and union sensitivity for an abstract paired cohort.',calc,(('first assessment sensitivity', 'rate', False), ('second assessment sensitivity', 'rate', False), ('either positive assessment sensitivity', 'rate', False), ('overall paired discordance fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
