# SPDX-License-Identifier: Apache-2.0
"""Shapley value sums weighted marginal contributions over each player-absent coalition."""
from mmlu_r34q_support import *
def calc(n,v):
    n=integer(n,1,10)
    if len(v)!=(1<<n) or v[0]!=0:raise ValueError("normalized complete game")
    sh=[]
    for i in range(n):
        x=F(0)
        for S in range(1<<n):
            if S&(1<<i):continue
            k=S.bit_count();p=F(math.factorial(k)*math.factorial(n-1-k),math.factorial(n))
            x+=p*(v[S|(1<<i)]-v[S])
        sh.append(x)
    single=tuple(v[1<<i] for i in range(n))
    grand=tuple(v[-1]-v[((1<<n)-1)^(1<<i)] for i in range(n))
    return tuple(sh),sum(sh),v[-1]-sum(single),grand,single
MODELS=(model('finite transferable utility cooperative game with coalition worth vector in binary mask order starting from empty coalition',{'n':scalar('number of players'),'v':vec('coalition worths in bitmask order')},'cooperative_shapley_value','Shapley value sums weighted marginal contributions over each player-absent coalition.',calc,
(('shapley payoff vector', 'vector', False), ('total shapley payoff', 'number', False), ('grand coalition surplus over singleton worths', 'number', False), ('grand coalition removal marginal worth vector', 'vector', False), ('singleton worth vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
