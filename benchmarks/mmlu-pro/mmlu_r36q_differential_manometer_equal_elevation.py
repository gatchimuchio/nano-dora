# SPDX-License-Identifier: Apache-2.0
"""Use hydrostatic pressure balance with density contrast and signed interface level difference."""
from mmlu_r36q_support import *
def calc(r,R,g,h):
    positive(r,R,g)
    if R<=r:raise ValueError("denser fluid")
    return (R-r)*g*h,(R-r)*h/r,R/r
MODELS=(model('static two tap differential u tube manometer with equal elevation taps and denser immiscible manometric liquid',{'r':scalar('process liquid density kilograms per cubic meter'),'R':scalar('manometric liquid density kilograms per cubic meter'),'g':scalar('gravitational acceleration meters per second squared'),'h':scalar('right interface above left interface meters')},'differential_manometer_equal_elevation','Use hydrostatic pressure balance with density contrast and signed interface level difference.',calc,
(('left tap pressure minus right tap pressure pascals', 'number', False), ('left minus right pressure head meters of process liquid', 'number', False), ('manometric to process density ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
