# SPDX-License-Identifier: Apache-2.0
"""Use four corner values with bilinear basis; compute exact coordinate slopes."""
from mmlu_r35q_support import *
def calc(f,w,h,x,y):
    scalar_grid(f)
    if len(f)!=2 or len(f[0])!=2:raise ValueError("four corners")
    positive(w,h)
    if not(0<=x<=w and 0<=y<=h):raise ValueError("cell interior")
    a,b=f[0];c,d=f[1];s=x/w;t=y/h
    z=a*(1-s)*(1-t)+b*s*(1-t)+c*(1-s)*t+d*s*t
    dx=((b-a)*(1-t)+(d-c)*t)/w;dy=((c-a)*(1-s)+(d-b)*s)/h
    return z,dx,dy,(d-c-b+a)/(w*h)
MODELS=(model('bilinear interpolation inside axis aligned rectangular grid cell',{'f':mat('corner value matrix increasing y by row'),'w':scalar('horizontal cell width'),'h':scalar('vertical cell height'),'x':scalar('distance from left boundary'),'y':scalar('distance from bottom boundary')},'bilinear_grid_interpolation','Use four corner values with bilinear basis; compute exact coordinate slopes.',calc,
(('interpolated field value', 'number', False), ('horizontal partial derivative', 'number', False), ('vertical partial derivative', 'number', False), ('mixed partial derivative', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
