# SPDX-License-Identifier: Apache-2.0
"""Map distances use their distinct logarithmic mapping assumptions; both require recombination fraction below one half."""
from mmlu_r35q_support import *
def calc(r,N):
    probability(r);N=integer(N,1,10000000)
    if r>=F(1,2):raise ValueError("unsaturated linkage")
    h=-50*math.log(float(1-2*r));k=25*math.log(float((1+2*r)/(1-2*r)))
    return N*r,N*(1-r),h,k,h-k
MODELS=(model('theoretical two point genetic mapping from supplied recombination fraction under haldane and kosambi functions',{'r':rate('observed recombinant gamete fraction'),'N':scalar('total gametes observed')},'haldane_kosambi_map','Map distances use their distinct logarithmic mapping assumptions; both require recombination fraction below one half.',calc,
(('expected recombinant gamete count', 'number', False), ('expected parental gamete count', 'number', False), ('haldane map distance centimorgans', 'number', True), ('kosambi map distance centimorgans', 'number', True), ('haldane minus kosambi distance centimorgans', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
