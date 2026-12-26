# SPDX-License-Identifier: Apache-2.0
"""Equal-variance signal detection theory under standard normal transform."""
from statistics import NormalDist
from mmlu_r31q_support import *
def detection(hit,false):
    if not 0<hit<1 or not 0<false<1:raise ValueError("finite normal quantiles")
    h=NormalDist().inv_cdf(float(hit));f=NormalDist().inv_cdf(float(false))
    return h-f,-(h+f)/2,math.exp((f*f-h*h)/2)
MODELS=(Model(r"equal variance gaussian signal detection model",{"hit":rate("hit rate"),"false":rate("false alarm rate")},{
q:out("signal_detection_"+str(i),"Transform hit and false alarm rates to normal quantiles and calculate statistic.",lambda i=i,**k:detection(**k)[i],approx=True) for i,q in enumerate((r"d prime sensitivity",r"decision criterion c",r"likelihood ratio criterion beta"))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
