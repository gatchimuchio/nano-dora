# SPDX-License-Identifier: Apache-2.0
"""Idealized noninteracting solute reflection coefficients and aggregate osmotic pressure."""
from mmlu_r33q_support import *
def calc(c,i,s,r,k):
    matching(c,i,s);nonnegative(*c);positive(*i,r);probability(*s);k=integer(k,1,len(c))-1
    raw=tuple(x*y for x,y in zip(c,i));effective=tuple(x*y for x,y in zip(raw,s));positive(sum(raw))
    return sum(raw),sum(effective),r*sum(effective),sum(effective)/sum(raw),r*effective[k]
MODELS=(model('hypothetical ideal dilute membrane equilibrium with independent solute reflection coefficients',{"c":vec("solute concentration differences"),"i":vec("ideal van t hoff factors"),"s":vec("reflection coefficients"),"r":scalar("product of gas constant and absolute temperature"),"k":scalar("specified solute index")},'reflective_osmosis','Idealized noninteracting solute reflection coefficients and aggregate osmotic pressure.',calc,
(('ideal total osmolar concentration difference', 'number', False), ('effective osmolar concentration difference', 'number', False), ('effective osmotic pressure difference', 'number', False), ('effective to ideal osmolar ratio', 'number', False), ('osmotic pressure contribution of specified solute', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
