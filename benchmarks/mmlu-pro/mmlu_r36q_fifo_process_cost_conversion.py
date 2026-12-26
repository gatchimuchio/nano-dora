# SPDX-License-Identifier: Apache-2.0
"""Compute equivalent units for current work and allocate material and conversion rates among transferred and ending inventory."""
from mmlu_r36q_support import *
def calc(B,S,T,b,e,M,C,P):
    B=integer(B,0);S=integer(S,1);T=integer(T,B,B+S);probability(b,e);nonnegative(M,C,P)
    end=B+S-T;new=T-B;m=S;z=B*(1-b)+new+end*e;positive(z)
    mr=M/m;cr=C/z;out=P+B*(1-b)*cr+new*(mr+cr);w=end*mr+end*e*cr
    return m,z,mr,cr,out,w
MODELS=(model('fifo process costing single department materials added at start and uniform conversion with beginning work in process',{'B':scalar('beginning work in process units'),'S':scalar('started during period units'),'T':scalar('completed and transferred units'),'b':rate('beginning conversion completion fraction'),'e':rate('ending conversion completion fraction'),'M':cash('current material cost'),'C':cash('current conversion cost'),'P':cash('prior period cost of beginning work in process')},'fifo_process_cost_conversion','Compute equivalent units for current work and allocate material and conversion rates among transferred and ending inventory.',calc,
(('current material equivalent units', 'number', False), ('current conversion equivalent units', 'number', False), ('current material cost per equivalent unit', 'number', False), ('current conversion cost per equivalent unit', 'number', False), ('total transferred output cost', 'number', False), ('ending work in process cost', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
