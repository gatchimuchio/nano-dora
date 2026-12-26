# SPDX-License-Identifier: Apache-2.0
"""Calculate per-stage pressure ratio and specific compression work relative to a single stage."""
from mmlu_r36q_support import *
def calc(p,g,cp,T):
    if p<=1 or g<=1:raise ValueError("compressor ratio")
    positive(cp,T);r=sqrt(p);e=(g-1)/g;z=float(r)**float(e);w=cp*T*(z-1)
    s=cp*T*(float(p)**float(e)-1)
    return r,T*z,w,2*w,s,s-2*w
MODELS=(model('two ideal gas equal pressure ratio isentropic compressor stages with perfect intercooling to original temperature',{'p':scalar('overall discharge to inlet pressure ratio'),'g':scalar('heat capacity ratio'),'cp':scalar('constant pressure specific heat'),'T':scalar('initial and intercooler outlet absolute temperature')},'perfect_intercooled_two_stage_compression','Calculate per-stage pressure ratio and specific compression work relative to a single stage.',calc,
(('equal stage pressure ratio', 'number', False), ('stage discharge absolute temperature', 'number', True), ('single stage work in intercooled compressor', 'number', True), ('total intercooled compression work', 'number', True), ('single stage overall compression work', 'number', True), ('specific work saving', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
