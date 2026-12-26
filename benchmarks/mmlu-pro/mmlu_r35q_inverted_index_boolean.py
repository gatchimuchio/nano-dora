# SPDX-License-Identifier: Apache-2.0
"""Compute AND, OR, XOR document cardinalities and exact Jaccard similarity."""
from mmlu_r35q_support import *
def calc(A,a,b):
    scalar_grid(A);n=len(A[0]);a=integer(a,1,n)-1;b=integer(b,1,n)-1
    if a==b or any(x not in (0,1) for r in A for x in r):raise ValueError("distinct binary terms")
    X={i for i,r in enumerate(A) if r[a]};Y={i for i,r in enumerate(A) if r[b]};U=X|Y;I=X&Y
    if not U:raise ValueError("nonempty union")
    return len(X),len(Y),len(I),len(U),len(X^Y),F(len(I),len(U))
MODELS=(model('finite document term incidence matrix with two query term postings',{'A':mat('document term binary incidence matrix'),'a':scalar('first term column one based'),'b':scalar('second term column one based')},'inverted_index_boolean','Compute AND, OR, XOR document cardinalities and exact Jaccard similarity.',calc,
(('first term posting count', 'number', False), ('second term posting count', 'number', False), ('and query result count', 'number', False), ('or query result count', 'number', False), ('exclusive or query result count', 'number', False), ('posting set jaccard index', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
