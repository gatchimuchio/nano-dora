# SPDX-License-Identifier: Apache-2.0
"""Linear upward labor supply and constant marginal revenue product in textbook monopsony."""
from mmlu_r33q_support import *
def calc(a,b,v):
    nonnegative(a);positive(b,v-a);x=(v-a)/(2*b);w=a+b*x;y=(v-a)/b
    return x,w,w*x,(v-w)*x,y,(y-x)*(v-w)/2
MODELS=(model('single wage monopsony with upward linear inverse labor supply and constant marginal revenue product',{"a":scalar("inverse labor supply intercept"),"b":scalar("inverse labor supply slope"),"v":scalar("constant marginal revenue product")},'linear_monopsony','Linear upward labor supply and constant marginal revenue product in textbook monopsony.',calc,
(('monopsony employment', 'number', False), ('monopsony wage', 'number', False), ('monopsony total labor expense', 'number', False), ('monopsony surplus net of labor expense', 'number', False), ('competitive employment', 'number', False), ('deadweight loss relative to competitive allocation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
