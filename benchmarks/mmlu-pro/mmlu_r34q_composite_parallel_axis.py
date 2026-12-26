# SPDX-License-Identifier: Apache-2.0
"""Area-weighted centroid and centroidal inertia by parallel axis theorem."""
from mmlu_r34q_support import *
def calc(a,y,i):
    matching(a,y,i);positive(*a);nonnegative(*i)
    s=sum(a);c=dot(a,y)/s;K=sum(j+b*(z-c)**2 for b,z,j in zip(a,y,i));o=sum(j+b*z*z for b,z,j in zip(a,y,i))
    return s,c,K,o,sqrt(K/s)
MODELS=(model('parallel axis theorem for disjoint planar components with parallel centroidal reference axes in consistent units',{'a':vec('component areas'),'y':vec('component centroid coordinates'),'i':vec('component centroidal second moments')},'composite_parallel_axis','Area-weighted centroid and centroidal inertia by parallel axis theorem.',calc,
(('total area', 'number', False), ('composite centroid coordinate', 'number', False), ('second moment about composite centroidal axis', 'number', False), ('second moment about coordinate zero axis', 'number', False), ('radius of gyration about composite centroidal axis', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
