# SPDX-License-Identifier: Apache-2.0
"""Periodic inventory review order-up-to protection period under iid demand."""
from mmlu_r33q_support import *
def calc(m,s,l,r,z,h,o,b):
    nonnegative(m,s,l,z,h,o,b);integer(l,0,1000000);integer(r,1,1000000);p=l+r;ss=z*s*sqrt(p);target=m*p+ss;position=h+o-b
    return p,m*p,ss,target,max(0,target-position)
MODELS=(model('periodic review inventory with independent identical per period demand and fixed lead time and review interval',{"m":scalar("mean period demand"),"s":scalar("period demand standard deviation"),"l":scalar("lead time in periods"),"r":scalar("review interval in periods"),"z":scalar("service quantile multiplier"),"h":scalar("on hand stock"),"o":scalar("outstanding replenishment"),"b":scalar("backorders")},'periodic_review_inventory','Periodic inventory review order-up-to protection period under iid demand.',calc,
(('protection period length', 'number', False), ('expected protection period demand', 'number', False), ('safety stock', 'number', False), ('order up to target stock position', 'number', False), ('replenishment order quantity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
