# SPDX-License-Identifier: Apache-2.0
"""Gray radiation resistance includes surface emissivities and unit view factor; blackbody power density observations absorb temperature law."""
from mmlu_r35q_support import *
def calc(A,a,b,H,C):
    positive(A,a,b,H,C);probability(a,b)
    if H<C:raise ValueError("hot cold order")
    r=1/a+1/b-1;q=(H-C)/r;Jh=H-q*(1/a-1);Jc=C+q*(1/b-1)
    return r,q,A*q,Jh,Jc
MODELS=(model('radiative exchange between infinite parallel opaque diffuse gray plates with equal area',{'A':scalar('plate area square metres'),'a':rate('hot plate gray emissivity'),'b':rate('cold plate gray emissivity'),'H':scalar('hot blackbody emission watts per square metre'),'C':scalar('cold blackbody emission watts per square metre')},'diffuse_gray_parallel_plates','Gray radiation resistance includes surface emissivities and unit view factor; blackbody power density observations absorb temperature law.',calc,
(('dimensionless combined radiative resistance', 'number', False), ('net heat flux watts per square metre', 'number', False), ('net heat transfer watts', 'number', False), ('hot surface radiosity watts per square metre', 'number', False), ('cold surface radiosity watts per square metre', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
