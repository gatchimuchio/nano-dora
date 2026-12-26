# SPDX-License-Identifier: Apache-2.0
"""period-specific depreciation schedules with residual floors."""
from mmlu_r31q_support import *
def schedule(cost,residual,years,period,method,rate=None):
    positive(cost); nonnegative(residual); integer(years,1,100); integer(period,1,int(years))
    if residual>=cost:raise ValueError("residual")
    if method=="declining":
        if rate<=0 or rate>1:raise ValueError("declining rate")
    book=cost
    for y in range(1,int(period)+1):
        raw=book*rate if method=="declining" else (cost-residual)*F(2*(int(years)-y+1),int(years)*(int(years)+1))
        dep=min(raw,book-residual);book-=dep
    return dep,book,cost-book
fields={"cost":cash("asset acquisition cost"),"residual":cash("asset residual value"),"years":scalar("useful life in complete years"),"period":scalar("year number starting at one")}
def outputs(method):
    return {q:out("depreciation_"+method+"_"+str(i), "apply period-specific formula and residual-value floor.",lambda i=i,**k:schedule(**k,method=method)[i],"cash") for i,q in enumerate(("depreciation expense for specified year","end of specified year book value","accumulated depreciation at end of specified year"))}
MODELS=(Model(r"fixed-rate declining-balance asset depreciation with residual floor and no switch to straight line",{**fields,"rate":rate("annual declining balance rate")},outputs("declining")),Model(r"sum of years digits asset depreciation with no partial periods",fields,outputs("syd")))
def infer(question,choices):return infer_models(question,choices,MODELS)
