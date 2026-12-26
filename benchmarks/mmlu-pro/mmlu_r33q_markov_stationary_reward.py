# SPDX-License-Identifier: Apache-2.0
"""Stationary probabilities, reward and mean recurrence in a two-state ergodic chain."""
from mmlu_r33q_support import *
def calc(p,q,r0,r1):
    positive(p,q,1-p,1-q);s=p+q;a,b=q/s,p/s
    return a,b,a*r0+b*r1,1/a,1/b
MODELS=(model('stationary two state markov reward chain with states zero and one',{"p":rate("transition probability zero to one"),"q":rate("transition probability one to zero"),"r0":scalar("reward in state zero"),"r1":scalar("reward in state one")},'markov_stationary_reward','Stationary probabilities, reward and mean recurrence in a two-state ergodic chain.',calc,
(('stationary probability of zero', 'number', False), ('stationary probability of one', 'number', False), ('stationary mean reward', 'number', False), ('mean recurrence time of zero', 'number', False), ('mean recurrence time of one', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
