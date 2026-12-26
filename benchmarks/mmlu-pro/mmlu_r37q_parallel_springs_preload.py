# SPDX-License-Identifier: Apache-2.0
"""Solve common displacement from summed individual signed spring reactions."""
from mmlu_r37q_support import *
def calc(k,z,f):
    matching(k,z);positive(*k);kt=sum(k);x=(f+dot(k,z))/kt
    p=tuple(a*(x-b) for a,b in zip(k,z));e=sum(a*(x-b)**2/2 for a,b in zip(k,z))
    return x,p,kt,e
MODELS=(model('parallel linear springs carrying prescribed net force with signed free position offsets',{'k':vec('positive spring stiffness vector'),'z':vec('free position offset vector'),'f':scalar('net axial force')},'parallel_springs_preload','Solve common displacement from summed individual signed spring reactions.',calc,(('common position', 'number', False), ('individual spring force vector', 'vector', False), ('equivalent parallel stiffness', 'number', False), ('total elastic stored energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
