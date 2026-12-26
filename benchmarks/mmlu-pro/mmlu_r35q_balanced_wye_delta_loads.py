# SPDX-License-Identifier: Apache-2.0
"""Use the fixed line-to-line rms voltage and ideal balanced pure resistances to compare connection powers."""
from mmlu_r35q_support import *
def calc(V,R):
    positive(V,R);return V/3,V/(3*R*R),V/(R*R),3*V/(R*R),V/R,3*V/R
MODELS=(model('balanced three phase ideal source comparing identical resistors in wye and delta',{'V':scalar('line to line rms voltage squared'),'R':scalar('each resistor resistance ohms')},'balanced_wye_delta_loads','Use the fixed line-to-line rms voltage and ideal balanced pure resistances to compare connection powers.',calc,
(('wye phase voltage squared', 'number', False), ('wye line current squared', 'number', False), ('delta phase current squared', 'number', False), ('delta line current squared', 'number', False), ('wye total real power watts', 'number', False), ('delta total real power watts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
