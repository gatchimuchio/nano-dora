# SPDX-License-Identifier: Apache-2.0
"""Catchment water conservation and rational storm-runoff model."""
from mmlu_r31q_support import *
def budget(p,et,q,inflow):
    nonnegative(p,et,q,inflow);return p+inflow-et-q
def rational(area,intensity,c):
    positive(area,intensity);probability(c);return area*intensity*c/F(18,5)
def runoff(area,rain,c):
    positive(area);nonnegative(rain);probability(c);return area*rain*c*1000
MODELS=(
Model(r"catchment water balance with precipitation evapotranspiration runoff and upstream inflow as water depths",{"p":scalar("precipitation depth in millimeters"),"et":scalar("evapotranspiration depth in millimeters"),"q":scalar("outgoing runoff depth in millimeters"),"inflow":scalar("upstream inflow equivalent depth in millimeters")},{r"signed change in catchment storage depth in millimeters":out("catchment_storage","Conservation: precipitation + inflow - evapotranspiration - runoff.",budget)}),
Model(r"rational method for peak runoff rate in a catchment under uniform design rainfall",{"area":scalar("catchment area in square kilometers"),"intensity":scalar("rainfall intensity in millimeters per hour"),"c":rate("dimensionless runoff coefficient")},{r"peak runoff rate in cubic meters per second":out("catchment_rational_peak","Runoff coefficient times area times intensity and unit conversion.",rational)}),
Model(r"catchment storm total direct runoff with a constant volumetric runoff coefficient",{"area":scalar("catchment area in square kilometers"),"rain":scalar("total storm rainfall depth in millimeters"),"c":rate("dimensionless runoff coefficient")},{r"direct runoff volume in cubic meters":out("catchment_direct_volume","Rain depth in meters times area in square meters times runoff fraction.",runoff)}))
def infer(question,choices):return infer_models(question,choices,MODELS)
