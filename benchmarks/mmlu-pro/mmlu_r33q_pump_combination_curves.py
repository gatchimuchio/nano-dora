# SPDX-License-Identifier: Apache-2.0
"""Operating points of identical quadratic head pumps in series or parallel."""
from mmlu_r33q_support import *
def calc(h,k,s,c):
    positive(h,k,c);nonnegative(s);positive(h-s)
    parallel=(h-s)/(k/4+c);series=(2*h-s)/(2*k+c);single=(h-s)/(k+c)
    return sqrt(parallel),s+c*parallel,sqrt(series),s+c*series,sqrt(single)
MODELS=(model('two identical pumps with head h minus k times flow squared feeding system static head plus c times total flow squared',{"h":scalar("single pump shutoff head"),"k":scalar("single pump quadratic coefficient"),"s":scalar("system static head"),"c":scalar("system quadratic coefficient")},'pump_combination_curves','Operating points of identical quadratic head pumps in series or parallel.',calc,
(('parallel combined flow', 'number', True), ('parallel operating head', 'number', False), ('series combined flow', 'number', True), ('series operating head', 'number', False), ('single pump operating flow', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
