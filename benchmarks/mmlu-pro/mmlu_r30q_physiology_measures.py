# SPDX-License-Identifier: Apache-2.0
"""Educational physiological bookkeeping using supplied measurements only.

Not a diagnostic, treatment or dosing model; requires explicit idealized
physiology relation and complete measured variables.
"""
from mmlu_r30q_support import *

def ventilation(v,d,r,kind):
    positive(v,r);nonnegative(d)
    if d>v:raise ValueError("dead-space volume exceeds tidal volume")
    return r*(v-d if kind=="alveolar" else v)

def volumes(t,i,e,r,kind):
    nonnegative(t,i,e,r)
    return {"vc":t+i+e,"ic":t+i,"frc":e+r,"tlc":t+i+e+r}[kind]

def fick(o,ca,cv):
    nonnegative(o,ca,cv)
    positive(ca-cv)
    return o/(ca-cv)

def clearance(u,p,v):
    nonnegative(u,v);positive(p)
    return u*v/p

MODELS=(
 Model(r"idealized lung ventilation measurement",{"v":unit("tidal volume","ml","milliliters"),"d":unit("anatomical dead space volume|dead space volume","ml","milliliters"),"r":unit("breathing rate|respiratory rate","breaths/min")},{
 r"minute ventilation in milliliters per minute":out("minute_ventilation","tidal volume times breathing rate",lambda **v:ventilation(**v,kind="minute")),
 r"alveolar ventilation in milliliters per minute":out("alveolar_ventilation","(tidal volume minus dead-space volume) times breathing rate",lambda **v:ventilation(**v,kind="alveolar"))}),
 Model(r"idealized pulmonary lung volume measurements",{"t":unit("tidal volume","l","liters"),"i":unit("inspiratory reserve volume","l","liters"),"e":unit("expiratory reserve volume","l","liters"),"r":unit("residual volume","l","liters")},{
 target:out("lung_volume_"+k,"add physiologically defined nonoverlapping lung volume components",lambda k=k,**v:volumes(**v,kind=k),units=("l","liters"))
 for target,k in ((r"vital capacity","vc"),(r"inspiratory capacity","ic"),(r"functional residual capacity","frc"),(r"total lung capacity","tlc"))}),
 Model(r"idealized fick cardiac output measurement",{"o":unit("oxygen consumption","ml/min"),"ca":unit("arterial oxygen content","ml/l"),"cv":unit("mixed venous oxygen content","ml/l")},{
 r"cardiac output in liters per minute":out("fick_cardiac_output","whole-body oxygen consumption divided by arterial-venous oxygen extraction",fick,approx=True)}),
 Model(r"idealized renal marker clearance measurement with matched concentration units",{"u":scalar("urine marker concentration"),"p":scalar("plasma marker concentration"),"v":unit("urine flow rate","ml/min")},{
 r"marker clearance in milliliters per minute":out("renal_marker_clearance","marker excretion rate divided by plasma marker concentration",clearance)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
