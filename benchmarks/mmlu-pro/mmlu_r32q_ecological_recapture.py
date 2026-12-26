# SPDX-License-Identifier: Apache-2.0
"""Closed-population two-sample mark-recapture estimator."""
from mmlu_r32q_support import *
def recapture(m,c,r):
    m,c,r=integer(m,1,100000000),integer(c,1,100000000),integer(r,1,100000000)
    if r>min(m,c):raise ValueError("overlap")
    lin=F(m*c,r);chap=F((m+1)*(c+1),r+1)-1
    var=F((m+1)*(c+1)*(m-r)*(c-r),(r+1)**2*(r+2))
    return lin,chap,F(r,c),var,chap-m
MODELS=(model(r"closed population two-sample mark recapture under equal catchability and complete mixing assumptions",{"m":scalar("number initially marked"),"c":scalar("second sample count"),"r":scalar("marked individuals in second sample")},"recapture","Lincoln-Petersen estimator and Chapman bias correction with Chapman variance.",recapture,(
("lincoln-petersen population estimate","number",False),("chapman population estimate","number",False),("observed marked proportion in second sample","rate",False),("estimated variance of chapman estimate","number",False),("estimated number not marked initially by chapman method","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
