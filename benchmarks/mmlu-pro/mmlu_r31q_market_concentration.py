# SPDX-License-Identifier: Apache-2.0
"""market concentration and merger impact, with fully normalized shares."""
from mmlu_r31q_support import *
def hhi(shares):total_prob(shares);return dot(shares,shares)*10000
def merge(shares,a,b):
    old=hhi(shares);integer(a,1,len(shares));integer(b,1,len(shares))
    if a==b:raise ValueError("different firms")
    rise=20000*shares[int(a)-1]*shares[int(b)-1]
    return old+rise,rise
MODELS=(
Model(r"market herfindahl hirschman concentration analysis",{"shares":vec("market shares as fractions")},{
r"herfindahl hirschman index on a 10000 point scale":out("hhi_index","sum squared market shares times 10000.",hhi),
r"effective number of equally sized firms":out("hhi_effective_firms","inverse sum of squared shares.",lambda shares:10000/hhi(shares))}),
Model(r"merger of two firms in a market with unchanged combined market shares",{"shares":vec("premerger market shares as fractions"),"a":scalar("first merging firm index starting at one"),"b":scalar("second merging firm index starting at one")},{
r"postmerger herfindahl hirschman index on a 10000 point scale":out("hhi_merger","old hhi plus twice the product of merging market shares times 10000.",lambda **k:merge(**k)[0]),
r"increase in herfindahl hirschman index points":out("hhi_increase","twice the product of merging shares times 10000.",lambda **k:merge(**k)[1])}))
def infer(question,choices):return infer_models(question,choices,MODELS)
