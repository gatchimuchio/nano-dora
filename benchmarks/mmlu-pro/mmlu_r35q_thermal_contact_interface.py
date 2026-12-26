# SPDX-License-Identifier: Apache-2.0
"""Series material and interface resistance partitions flux and interface temperature discontinuity."""
from mmlu_r35q_support import *
def calc(a,k,b,m,R,T,U):
    positive(a,k,b,m,T,U);nonnegative(R);A=a/k;B=b/m;q=(T-U)/(A+B+R);t=T-q*A;u=U+q*B
    return A+B+R,q,t,u,t-u
MODELS=(model('steady conductive plane wall pair with supplied areal contact thermal resistance',{'a':scalar('first slab thickness metres'),'k':scalar('first slab conductivity watts per metre kelvin'),'b':scalar('second slab thickness metres'),'m':scalar('second slab conductivity watts per metre kelvin'),'R':scalar('areal contact resistance square metre kelvins per watt'),'T':scalar('hot external surface kelvin'),'U':scalar('cold external surface kelvin')},'thermal_contact_interface','Series material and interface resistance partitions flux and interface temperature discontinuity.',calc,
(('total areal thermal resistance', 'number', False), ('heat flux hot to cold watts per square metre', 'number', False), ('hot side interface temperature kelvin', 'number', False), ('cold side interface temperature kelvin', 'number', False), ('contact discontinuity kelvins', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
