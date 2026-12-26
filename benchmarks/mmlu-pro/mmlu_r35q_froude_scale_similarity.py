# SPDX-License-Identifier: Apache-2.0
"""Length ratio determines velocity, time, area and volumetric flow scaling under Froude similitude."""
from mmlu_r35q_support import *
def calc(l,v,Q,t):
    positive(l,v,Q,t);s=sqrt(l);return s,l*l,l*l*s,v*s,Q*l*l*s,t*s
MODELS=(model('geometrically similar open channel hydraulic models with same gravity and froude number',{'l':scalar('prototype to model linear length ratio'),'v':scalar('model fluid velocity metres per second'),'Q':scalar('model volume flow cubic metres per second'),'t':scalar('model elapsed seconds')},'froude_scale_similarity','Length ratio determines velocity, time, area and volumetric flow scaling under Froude similitude.',calc,
(('prototype to model velocity ratio', 'number', False), ('prototype to model cross section area ratio', 'number', False), ('prototype to model volume flow ratio', 'number', False), ('prototype fluid velocity metres per second', 'number', False), ('prototype volume flow cubic metres per second', 'number', False), ('prototype elapsed seconds', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
