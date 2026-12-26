# SPDX-License-Identifier: Apache-2.0
"""Dynamic program with adjacent transposition and unit insert/delete/substitute, no substring edited twice."""
from mmlu_r37q_support import *
def calc(a,b):
    if len(a)>100 or len(b)>100:raise ValueError("sequence budget")
    d=[list(range(len(b)+1))]+[[i]+[0]*len(b) for i in range(1,len(a)+1)]
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!=b[j-1]))
            if i>1 and j>1 and a[i-1]==b[j-2] and a[i-2]==b[j-1]:d[i][j]=min(d[i][j],d[i-2][j-2]+1)
    return d[-1][-1],len(a),len(b),tuple(d[-1])
MODELS=(model('optimal string alignment edit distance on two finite symbol sequences',{'a':vec('source symbol vector'),'b':vec('destination symbol vector')},'edit_distance_transposition_osa','Dynamic program with adjacent transposition and unit insert/delete/substitute, no substring edited twice.',calc,(('optimal string alignment distance', 'number', False), ('source length', 'number', False), ('destination length', 'number', False), ('last dynamic programming row', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
