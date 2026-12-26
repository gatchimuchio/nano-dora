# SPDX-License-Identifier: Apache-2.0
"""RC frequency-response and first-order time response in SI."""
from mmlu_r30q_support import *

def rc(r,c,f,topology,what):
    positive(r,c);nonnegative(f)
    x=2*math.pi*float(r*c*f)
    if what=="cutoff":return 1/(2*math.pi*float(r*c))
    if what=="magnitude":return (1 if topology=="low-pass" else x)/math.sqrt(1+x*x)
    if topology=="low-pass":return -math.degrees(math.atan(x))
    if not x>0:raise ValueError("zero-amplitude phase is undefined")
    return 90-math.degrees(math.atan(x))

def resonant(r,l,c,kind):
    positive(r,l,c)
    if kind=="f":return 1/(2*math.pi*math.sqrt(float(l*c)))
    return math.sqrt(float(l/c))/float(r)

def time(v0,vf,r,c,t):
    positive(r,c);nonnegative(t)
    return float(vf+(v0-vf)*math.exp(float(-t/(r*c))))

MODELS=tuple(Model("ideal first-order rc "+top+" filter",{"r":unit("resistance","ohms","ohm"),"c":unit("capacitance","f","farads"),"f":unit("input frequency|frequency","hz","hertz")},{
 r"cutoff frequency(?: in hertz)?":out("rc_filter_cutoff","first-order RC corner frequency 1/(2*pi*R*C)",lambda top=top,**v:rc(**v,topology=top,what="cutoff"),units=("hz","hertz"),approx=True),
 r"voltage gain magnitude":out("rc_filter_"+top.replace("-","_")+"_gain","evaluate normalized complex RC transfer function magnitude",lambda top=top,**v:rc(**v,topology=top,what="magnitude"),approx=True),
 r"phase shift in degrees":out("rc_filter_"+top.replace("-","_")+"_phase","evaluate normalized complex transfer function argument",lambda top=top,**v:rc(**v,topology=top,what="phase"),units=("degrees",),approx=True)
}) for top in ("low-pass","high-pass")) + (
 Model(r"ideal series rlc resonator",{"r":unit("series resistance|resistance","ohms","ohm"),"l":unit("inductance","h","henries"),"c":unit("capacitance","f","farads")},{
 r"resonant frequency(?: in hertz)?":out("series_rlc_frequency","reactance cancellation f0=1/(2*pi*sqrt(L*C))",lambda **v:resonant(**v,kind="f"),units=("hz","hertz"),approx=True),
 r"quality factor|q factor":out("series_rlc_quality","series RLC quality factor sqrt(L/C)/R",lambda **v:resonant(**v,kind="q"),approx=True)}),
 Model(r"first-order rc step response with fixed source and initial capacitor voltage",{"v0":unit("initial capacitor voltage","v","volts"),"vf":unit("final capacitor voltage|asymptotic voltage","v","volts"),"r":unit("resistance","ohm","ohms"),"c":unit("capacitance","f","farads"),"t":unit("elapsed time","s","seconds")},{
 r"capacitor voltage at elapsed time":out("rc_general_step","capacitor voltage Vfinal+(Vinitial-Vfinal)*exp(-t/(RC))",time,units=("v","volts"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
