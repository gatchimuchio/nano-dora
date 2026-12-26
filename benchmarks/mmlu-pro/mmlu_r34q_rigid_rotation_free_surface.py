# SPDX-License-Identifier: Apache-2.0
"""Balance gravity and centripetal pressure gradient while conserving volume."""
from mmlu_r34q_support import *
def calc(r,h,g,w,x):
    positive(r,h,g);nonnegative(w)
    if not 0<=x<=r:raise ValueError("radial position")
    d=w*w*r*r/(2*g);c=h-d/2
    if c<=0:raise ValueError("dry center")
    return c,c+d,d,c+w*w*x*x/(2*g),w*w*r
MODELS=(model('ideal steadily rotating liquid in cylindrical vessel with parabolic free surface and no overflow or dry center',{'r':scalar('cylindrical vessel radius'),'h':scalar('volume equivalent mean liquid depth'),'g':scalar('gravitational acceleration'),'w':scalar('rotation angular speed'),'x':scalar('evaluation radial distance')},'rigid_rotation_free_surface','Balance gravity and centripetal pressure gradient while conserving volume.',calc,
(('center free surface depth', 'number', False), ('rim free surface depth', 'number', False), ('rim minus center depth', 'number', False), ('free surface depth at specified radius', 'number', False), ('rim centripetal acceleration', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
