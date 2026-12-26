# SPDX-License-Identifier: Apache-2.0
"""Energy divided by per-photon energy yields incident count expectation; quantum yield per absorbed photon predicts event expectation."""
from mmlu_r35q_support import *
def calc(P,t,E,a,y):
    positive(P,t,E);probability(a);nonnegative(y);N=P*t/E;A=N*a
    return P*t,N,A,A*y,P*t*a
MODELS=(model('abstract single wavelength photonic observation with constant power and absorbed fraction',{'P':scalar('incident radiant power joules per second'),'t':scalar('observation duration seconds'),'E':scalar('photon energy joules'),'a':rate('absorbed fraction'),'y':scalar('event quantum yield per absorbed photon')},'photonic_event_yield','Energy divided by per-photon energy yields incident count expectation; quantum yield per absorbed photon predicts event expectation.',calc,
(('incident radiant energy joules', 'number', False), ('expected incident photon count', 'number', False), ('expected absorbed photon count', 'number', False), ('expected photochemical event count', 'number', False), ('absorbed radiant energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
