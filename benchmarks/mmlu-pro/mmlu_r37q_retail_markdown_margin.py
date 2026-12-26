# SPDX-License-Identifier: Apache-2.0
"""Compute markdown price, sales, realized gross margin and gross margin fraction on new price."""
from mmlu_r37q_support import *
def calc(p,c,m0,n0):
    positive(p);nonnegative(c);probability(m0);positive(1-m0);n0=integer(n0,0,10**7);v=p*(1-m0)
    return v,n0*v,n0*(v-c),(v-c)/v
MODELS=(model('retail stock with original unit selling price and cost and fractional markdown',{'p':scalar('original unit price'),'c':scalar('unit cost'),'m0':scalar('markdown fraction of original price'),'n0':scalar('units sold')},'retail_markdown_margin','Compute markdown price, sales, realized gross margin and gross margin fraction on new price.',calc,(('marked down unit price', 'number', False), ('realized sales revenue', 'number', False), ('gross margin amount', 'number', False), ('gross margin fraction on sales price', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
