# SPDX-License-Identifier: Apache-2.0
"""Independent coordinates have mean squared displacement 2Dt; total displacement moment sums across dimensions."""
from mmlu_r35q_support import *
def calc(d,D,t):
    d=integer(d,1,3);positive(D,t);s=2*D*t;v=d*s
    return s,v,sqrt(v),F(1,d),v/(2*t)
MODELS=(model('free isotropic ordinary brownian diffusion starting at origin',{'d':scalar('number of spatial dimensions'),'D':scalar('constant diffusion coefficient square metres per second'),'t':scalar('elapsed seconds')},'isotropic_brownian_displacement','Independent coordinates have mean squared displacement 2Dt; total displacement moment sums across dimensions.',calc,
(('mean squared displacement in one coordinate', 'number', False), ('mean squared total displacement', 'number', False), ('root mean square total displacement', 'number', False), ('coordinate fraction of total mean squared displacement', 'rate', False), ('spatial dimension times diffusion coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
