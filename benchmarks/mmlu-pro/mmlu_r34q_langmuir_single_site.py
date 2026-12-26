# SPDX-License-Identifier: Apache-2.0
"""Independent saturable sites give coverage, loading, local slope and inverse concentration at specified coverage."""
from mmlu_r34q_support import *
def calc(q,K,c,t):
    positive(q,K);nonnegative(c)
    if not 0<=t<1:raise ValueError("finite coverage")
    x=K*c;theta=x/(1+x)
    return theta,q*theta,q*K/(1+x)**2,t/(K*(1-t)),1-theta
MODELS=(model('ideal noninteracting equivalent site langmuir adsorption equilibrium',{'q':scalar('saturation loading'),'K':scalar('adsorption affinity constant'),'c':scalar('equilibrium solute concentration'),'t':rate('requested fractional coverage')},'langmuir_single_site','Independent saturable sites give coverage, loading, local slope and inverse concentration at specified coverage.',calc,
(('site occupancy fraction', 'rate', False), ('equilibrium loading', 'number', False), ('local loading concentration derivative', 'number', False), ('concentration for requested coverage', 'number', False), ('empty site fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
