# SPDX-License-Identifier: Apache-2.0
"""Ideal steady continuous-conduction buck converter with triangular inductor ripple."""
from mmlu_r33q_support import *
def calc(v,d,r,l,f):
    positive(v,d,r,l,f,1-d);o=v*d;i=o/r;ripple=(v-o)*d/(l*f)
    if i<=ripple/2:raise ValueError("continuous triangular ripple assumption")
    return o,i,ripple,i-ripple/2,i+ripple/2,d*i
MODELS=(model('ideal buck dc converter in steady continuous conduction mode',{"v":scalar("input voltage in volts"),"d":rate("duty ratio"),"r":scalar("load resistance in ohms"),"l":scalar("inductance in henries"),"f":scalar("switching frequency in hertz")},'buck_converter_ccm','Ideal steady continuous-conduction buck converter with triangular inductor ripple.',calc,
(('average output voltage in volts', 'number', False), ('average inductor current in amperes', 'number', False), ('peak to peak inductor current ripple in amperes', 'number', False), ('minimum inductor current in amperes', 'number', False), ('maximum inductor current in amperes', 'number', False), ('average input current in amperes', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
