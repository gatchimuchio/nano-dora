# SPDX-License-Identifier: Apache-2.0
"""Ideal constant-geometry centrifugal turbomachine affinity scaling."""
from mmlu_r32q_support import *
def affinity(q,h,p,n1,n2):
    positive(q,h,p,n1,n2);r=n2/n1
    return q*r,h*r*r,p*r**3,r,r*r*r
MODELS=(model(r"ideal geometrically unchanged centrifugal pump under affinity laws at homologous operating points with constant density and efficiency",{"q":scalar("reference volumetric flow"),"h":scalar("reference head"),"p":scalar("reference shaft power"),"n1":scalar("reference shaft speed"),"n2":scalar("new shaft speed")},"pump_affinity","Homologous speed scaling of flow, head and power under similarity.",affinity,(
("new volumetric flow","number",False),("new head","number",False),("new shaft power","number",False),("speed ratio","number",False),("power ratio","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
