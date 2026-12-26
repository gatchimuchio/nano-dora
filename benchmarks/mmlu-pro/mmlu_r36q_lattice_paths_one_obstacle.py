# SPDX-License-Identifier: Apache-2.0
"""Count all monotone paths and subtract those through explicitly forbidden vertex."""
from mmlu_r36q_support import *
def calc(m,n,i,j):
    m=integer(m,2,200);n=integer(n,2,200);i=integer(i,1,m-1);j=integer(j,1,n-1)
    a=math.comb(m+n,m);b=math.comb(i+j,i)*math.comb(m+n-i-j,m-i)
    return a,b,a-b,F(b,a)
MODELS=(model('monotone unit right and up lattice paths from origin with one forbidden vertex strictly interior',{'m':scalar('target horizontal coordinate'),'n':scalar('target vertical coordinate'),'i':scalar('forbidden horizontal coordinate'),'j':scalar('forbidden vertical coordinate')},'lattice_paths_one_obstacle','Count all monotone paths and subtract those through explicitly forbidden vertex.',calc,
(('all monotone path count', 'number', False), ('path count through forbidden vertex', 'number', False), ('permitted path count', 'number', False), ('uniform unrestricted path obstacle probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
