# SPDX-License-Identifier: Apache-2.0
"""Apply boost volt-second balance and lossless average power balance."""
from mmlu_r37q_support import *
def calc(Vin,D,Iout):
    positive(Vin,Iout);probability(D);positive(1-D);Vo=Vin/(1-D);Ii=Iout/(1-D)
    return Vo,Ii,Vo*Iout,Vo/Iout
MODELS=(model('ideal lossless continuous conduction boost converter steady state with given output current',{'Vin':scalar('positive input voltage'),'D':scalar('switch on duty ratio'),'Iout':scalar('positive mean output current')},'ideal_boost_converter_ccm','Apply boost volt-second balance and lossless average power balance.',calc,(('mean output voltage', 'number', False), ('mean input current', 'number', False), ('output power', 'number', False), ('equivalent output load resistance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
