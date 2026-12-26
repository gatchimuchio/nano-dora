# SPDX-License-Identifier: Apache-2.0
"""Compute paired population moment agreement and Lin concordance with mean adjustment."""
from mmlu_r37q_support import *
def calc(x,y):
    matching(x,y);a,b=mean(x),mean(y);vx=cov(x,x,0);vy=cov(y,y,0);c=cov(x,y,0);den=vx+vy+(a-b)**2
    positive(vx,vy,den)
    return c,2*c/den,mean(tuple((u-v)**2 for u,v in zip(x,y))),a-b
MODELS=(model('continuous paired ratings with population covariance agreement metrics',{'x':vec('first rater ratings vector'),'y':vec('second rater ratings vector')},'paired_concordance_coefficients','Compute paired population moment agreement and Lin concordance with mean adjustment.',calc,(('population covariance', 'number', False), ('lins concordance correlation', 'number', False), ('mean squared disagreement', 'number', False), ('signed mean difference first minus second', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
