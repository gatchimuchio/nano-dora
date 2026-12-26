# SPDX-License-Identifier: Apache-2.0
"""Ideal Airy crust compensation and elevation balance."""
from mmlu_r32q_support import *
def airy(h,c,m,t):
    nonnegative(h);positive(c,m,t)
    if c>=m:raise ValueError("mantle denser than crust")
    root=c*h/(m-c)
    return root,t+h+root,root+h,(m-c)*root,c*h
MODELS=(model(r"ideal local airy isostasy for uniform crust over denser mantle with no flexural effects in consistent units",{"h":scalar("surface elevation above reference"),"c":scalar("crust density"),"m":scalar("mantle density"),"t":scalar("reference crustal thickness")},"airy_isostasy","Excess surface mass balances displaced dense mantle in root at compensation depth.",airy,(
("extra crustal root thickness below reference moho","number",False),("crustal thickness from elevated surface","number",False),("increase of total crust thickness","number",False),("displaced mantle excess mass per area","number",False),("surface elevation mass per area","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
