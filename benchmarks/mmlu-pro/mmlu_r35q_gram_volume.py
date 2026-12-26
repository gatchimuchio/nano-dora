# SPDX-License-Identifier: Apache-2.0
"""Area of the spanning parallelogram from the exact Gram determinant."""
from mmlu_r35q_support import *
def calc(u,v):
    matching(u,v);a=dot(u,u);b=dot(u,v);c=dot(v,v);d=a*c-b*b;positive(d)
    return ((a,b),(b,c)),d,sqrt(d),b/a
MODELS=(model('gram determinant for two linearly independent vectors in euclidean space',{'u':vec('first vector'),'v':vec('second vector')},'gram_volume','Area of the spanning parallelogram from the exact Gram determinant.',calc,
(('gram matrix', 'matrix', False), ('squared parallelogram area', 'number', False), ('parallelogram area', 'number', True), ('scalar projection coefficient onto first vector', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
