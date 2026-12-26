# SPDX-License-Identifier: Apache-2.0
"""Intercompany inventory unrealized profit elimination in simplified complete ownership."""
from mmlu_r32q_support import *
def elimination(cost,transfer,sold,external):
    nonnegative(cost,transfer,external);probability(sold)
    if transfer<cost:raise ValueError("positive markup assumption")
    gross=transfer-cost;unsold=transfer*(1-sold)
    unreal=gross*(1-sold)
    cons_inv=cost*(1-sold);cons_cogs=cost*sold
    return unreal,unsold,cons_inv,cons_cogs,external-cons_cogs
MODELS=(model(r"fully owned group with a single intragroup inventory transfer at markup and a given fraction resold externally ignoring tax",{"cost":scalar("original inventory cost"),"transfer":scalar("internal billed amount"),"sold":rate("fraction resold to external customers"),"external":scalar("external sales revenue")},"consolidation_inventory","Eliminate internal sale and unrealized inventory profit to recover group cost.",elimination,(
("unrealized internal profit in closing inventory","number",False),("buying entity reported closing inventory","number",False),("consolidated closing inventory","number",False),("consolidated cost of goods sold","number",False),("consolidated gross profit","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
