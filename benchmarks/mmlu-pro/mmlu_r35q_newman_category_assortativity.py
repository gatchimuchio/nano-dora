# SPDX-License-Identifier: Apache-2.0
"""Trace of category mixing minus chance agreement normalized by its attainable maximum yields assortativity."""
from mmlu_r35q_support import *
def calc(M):
    sym_matrix(M);total_prob([x for r in M for x in r]);p=[sum(r) for r in M];t=sum(M[i][i] for i in range(len(M)));b=dot(p,p)
    if b>=1:raise ValueError("nondegenerate edge categories")
    return p,t,b,t-b,(t-b)/(1-b)
MODELS=(model('undirected abstract network with symmetric normalized edge end categorical mixing matrix',{'M':mat('symmetric edge end category mixing fraction matrix')},'newman_category_assortativity','Trace of category mixing minus chance agreement normalized by its attainable maximum yields assortativity.',calc,
(('edge end category fraction vector', 'vector', False), ('same category edge fraction', 'rate', False), ('chance same category edge fraction', 'rate', False), ('excess same category edge fraction', 'number', False), ('newman categorical assortativity coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
