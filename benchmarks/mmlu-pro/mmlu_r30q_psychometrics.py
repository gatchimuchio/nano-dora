# SPDX-License-Identifier: Apache-2.0
"""Classical test reliability and signal-detection quantitative models."""
from statistics import NormalDist
from mmlu_r30q_support import *

def prop(r,k):
    probability(r);positive(k)
    den=1+(k-1)*r
    positive(den);return k*r/den

def sem(sd,r):
    nonnegative(sd);probability(r)
    return math.sqrt(float(sd*sd*(1-r)))

def sdt(h,f,what):
    if not 0<h<1 or not 0<f<1:raise ValueError("finite z scores need interior rates")
    normal=NormalDist()
    hi,fa=normal.inv_cdf(float(h)),normal.inv_cdf(float(f))
    return hi-fa if what=="d" else -(hi+fa)/2

def atten(r,a,b):
    if abs(r)>1 or not 0<a<=1 or not 0<b<=1:raise ValueError("invalid correlation/reliability")
    z=float(r)/math.sqrt(float(a*b))
    if abs(z)>1+1e-12:raise ValueError("incompatible reliabilities")
    return z

MODELS=(
 Model(r"spearman-brown test length adjustment|spearman-brown model",{"r":rate("original reliability"),"k":scalar("length multiplier|new-to-old length ratio")},{
 r"(?:adjusted|predicted|new) reliability":out("spearman_brown","Spearman-Brown prediction k*r/(1+(k-1)*r)",prop,kind="rate",approx=True)}),
 Model(r"classical test theory measurement model|classical test theory|psychometric test|test",{"sd":scalar("observed score standard deviation|score standard deviation"),"r":rate("test reliability|reliability coefficient|reliability")},{
 r"standard error of measurement":out("classical_test_sem","classical test error SD = score SD*sqrt(1-reliability)",sem,approx=True)}),
 Model(r"equal-variance gaussian signal detection model|equal variance signal detection model",{"h":rate("hit rate"),"f":rate("false alarm rate")},{
 r"d prime|d'|sensitivity index":out("sdt_dprime","z(hit rate)-z(false alarm rate)",lambda **v:sdt(**v,what="d"),approx=True),
 r"criterion c|decision criterion c":out("sdt_criterion","-(z(hit rate)+z(false alarm rate))/2",lambda **v:sdt(**v,what="c"),approx=True)}),
 Model(r"classical independent measurement error attenuation model",{"r":scalar("observed correlation"),"a":rate("first measure reliability"),"b":rate("second measure reliability")},{
 r"disattenuated correlation|correlation corrected for attenuation":out("attenuation_correction","observed correlation divided by square root of the product of reliabilities",atten,approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
