# SPDX-License-Identifier: Apache-2.0
"""Lower-triangular Cholesky factor of a two-dimensional positive-definite symmetric matrix."""
from mmlu_r34q_support import *
def calc(a):
    sym_matrix(a)
    if len(a)!=2 or a[0][0]<=0:raise ValueError("2x2 SPD")
    schur=a[1][1]-a[0][1]**2/a[0][0];positive(schur)
    x=sqrt(a[0][0]);y=a[0][1]/x;z=sqrt(schur);d=determinant(a)
    return x,y,z,sqrt(d),d
MODELS=(model('two by two symmetric positive definite matrix for lower triangular cholesky factorization',{'a':mat('symmetric matrix')},'cholesky_two','Lower-triangular Cholesky factor of a two-dimensional positive-definite symmetric matrix.',calc,
(('first diagonal factor', 'number', True), ('lower off diagonal factor', 'number', True), ('second diagonal factor', 'number', True), ('determinant of lower factor', 'number', True), ('determinant of original matrix', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
