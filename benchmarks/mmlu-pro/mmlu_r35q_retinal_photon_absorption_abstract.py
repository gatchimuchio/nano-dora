# SPDX-License-Identifier: Apache-2.0
"""Binomial moments and exact zero-event probability from independent photon absorption without biological or clinical inference."""
from mmlu_r35q_support import *
def calc(n,p):
    n=integer(n,1,200);probability(p);q=1-p;return n*q,n*p,n*p*q,p**n,1-p**n
MODELS=(model('abstract independent photons crossing a homogeneous optical layer with fixed transmission probability',{'n':scalar('incident independent photon count'),'p':rate('single photon transmitted probability')},'retinal_photon_absorption_abstract','Binomial moments and exact zero-event probability from independent photon absorption without biological or clinical inference.',calc,
(('mean absorbed photon count', 'number', False), ('mean transmitted photon count', 'number', False), ('variance of absorbed photon count', 'number', False), ('probability no photon absorbed', 'rate', False), ('probability at least one photon absorbed', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
