# SPDX-License-Identifier: Apache-2.0
"""Weber, Fechner and Stevens quantitative psychophysics."""
from mmlu_r31q_support import *
def weber(i,delta,new):
    positive(i,new);nonnegative(delta);return delta/i,delta*new/i
def fechner(a,b,k):
    positive(a,b,k);return float(k)*math.log(float(b/a))
def stevens(a,b,p):
    positive(a,b,p)
    if p>100:raise ValueError("exponent")
    return float(b/a)**float(p)
MODELS=(
Model(r"weber law with a constant just noticeable difference fraction",{"i":scalar("reference stimulus intensity"),"delta":scalar("reference just noticeable difference"),"new":scalar("new stimulus intensity")},{
r"weber fraction":out("weber_fraction","Reference threshold divided by reference intensity.",lambda **k:weber(**k)[0],"rate"),
r"new just noticeable difference":out("weber_threshold","Scale reference threshold by intensity ratio.",lambda **k:weber(**k)[1])}),
Model(r"natural logarithm form of fechner psychophysical law",{"a":scalar("initial positive stimulus intensity"),"b":scalar("final positive stimulus intensity"),"k":scalar("sensation scale constant")},{r"signed change in sensation":out("fechner_change","k times natural logarithm of final-to-initial intensity.",fechner,approx=True)}),
Model(r"stevens power law with constant exponent and proportionality constant",{"a":scalar("initial positive stimulus intensity"),"b":scalar("final positive stimulus intensity"),"p":scalar("power law exponent")},{r"final to initial sensation magnitude ratio":out("stevens_ratio","Stimulus intensity ratio raised to power-law exponent.",stevens,approx=True)}))
def infer(question,choices):return infer_models(question,choices,MODELS)
