# SPDX-License-Identifier: Apache-2.0
"""Hypothetical finance multiple definitions with explicit capital claim adjustments."""
from mmlu_r33q_support import *
def calc(e,d,p,n,c,b,i,s):
    nonnegative(e,d,p,n,c);positive(b,i,s);v=e+d+p+n-c;positive(v)
    return v,d-c,v/b,e/i,b/s
MODELS=(model('hypothetical enterprise valuation bridge with market equity debt preferred minority and excess cash adjustments',{"e":scalar("equity market capitalization"),"d":scalar("market debt"),"p":scalar("preferred equity"),"n":scalar("noncontrolling interest"),"c":scalar("excess cash"),"b":scalar("ebitda"),"i":scalar("net income attributable to common equity"),"s":scalar("sales revenue")},'enterprise_value_bridge','Hypothetical finance multiple definitions with explicit capital claim adjustments.',calc,
(('enterprise value', 'number', False), ('net debt', 'number', False), ('enterprise value to ebitda multiple', 'number', False), ('price earnings multiple', 'number', False), ('ebitda margin', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
