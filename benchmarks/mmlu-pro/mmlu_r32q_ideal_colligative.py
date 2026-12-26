# SPDX-License-Identifier: Apache-2.0
"""Ideal dilute solute colligative temperature shifts and osmotic pressure."""
from mmlu_r32q_support import *
def coll(m,M,i,Kf,Kb,R,T):
    nonnegative(m,M);positive(i,Kf,Kb,R,T)
    return i*m*Kf,i*m*Kb,i*M*R*T,i*m,i*M
MODELS=(model(r"ideal dilute solution with a given effective van't hoff factor and independent molality and molarity in consistent units",{"m":scalar("solute molality"),"M":scalar("solute molarity"),"i":scalar("van't hoff factor"),"Kf":scalar("cryoscopic constant"),"Kb":scalar("ebullioscopic constant"),"R":scalar("gas constant"),"T":scalar("absolute temperature")},"colligative","Effective dissolved particle count controls ideal colligative changes.",coll,(
("freezing point depression magnitude","number",False),("boiling point elevation magnitude","number",False),("osmotic pressure","number",False),("effective particle molality","number",False),("effective particle molarity","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
