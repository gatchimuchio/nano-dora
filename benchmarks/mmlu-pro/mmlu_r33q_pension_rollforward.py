# SPDX-License-Identifier: Apache-2.0
"""Simplified accounting rollforward of obligation and plan assets without settlements."""
from mmlu_r33q_support import *
def calc(o,s,r,b,l,a,v,c):
    nonnegative(o,s,r,b,a,c);positive(o);interest=o*r
    end=o+s+interest+l-b;assets=a+v+c-b;positive(end);nonnegative(assets)
    return interest,end,assets,end-assets,assets/end
MODELS=(model('hypothetical defined benefit plan rollforward with service cost interest actuarial loss return contributions and benefit payments only',{"o":scalar("opening pension obligation"),"s":scalar("current service cost"),"r":rate("obligation interest rate"),"b":scalar("benefits paid"),"l":scalar("signed actuarial loss on obligation"),"a":scalar("opening fair value of plan assets"),"v":scalar("signed actual return on assets"),"c":scalar("employer contribution")},'pension_rollforward','Simplified accounting rollforward of obligation and plan assets without settlements.',calc,
(('interest on opening obligation', 'number', False), ('closing pension obligation', 'number', False), ('closing assets fair value', 'number', False), ('closing net pension liability', 'number', False), ('closing funded ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
