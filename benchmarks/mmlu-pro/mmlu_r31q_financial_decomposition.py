# SPDX-License-Identifier: Apache-2.0
"""dupont profitability/activity/leverage decomposition on common-period balances."""
from mmlu_r31q_support import *
def parts(income,revenue,assets,equity):
    positive(revenue,assets,equity)
    if equity>assets:raise ValueError("equity exceeds assets")
    return income/revenue,revenue/assets,assets/equity
MODELS=(Model(r"three-factor dupont analysis using common-period average balance sheet values",{
    "income":cash("net income"),"revenue":cash("sales revenue"),"assets":cash("average total assets"),"equity":cash("average shareholders equity")},{
    r"net profit margin":out("dupont_margin","net income / sales.",lambda **k:parts(**k)[0],"rate"),
    r"total asset turnover":out("dupont_turnover","sales / average assets.",lambda **k:parts(**k)[1]),
    r"equity multiplier":out("dupont_multiplier","average assets / average equity.",lambda **k:parts(**k)[2]),
    r"return on equity":out("dupont_roe","profit margin times asset turnover times leverage.",lambda **k:math.prod(parts(**k)),"rate"),
    r"return on assets":out("dupont_roa","profit margin times asset turnover.",lambda **k:math.prod(parts(**k)[:2]),"rate")}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
