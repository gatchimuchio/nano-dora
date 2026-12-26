# SPDX-License-Identifier: Apache-2.0
"""Normal restitution and conserved tangent velocities in a planar two-body collision."""
from mmlu_r33q_support import *
def calc(m,n,a,b,c,d,e):
    positive(m,n,a-c);probability(e)
    # a,b initial normal and tangent of first, c,d those of second.
    j=(1+e)*(a-c)/(1/m+1/n)
    v,w=a-j/m,c+j/n;loss=(a-c)**2*(1-e*e)/(2*(1/m+1/n))
    return (v,b),(w,d),j,loss,(w-v)
MODELS=(model('planar frictionless impulsive collision on a shared normal and tangent with approaching bodies',{"m":scalar("first mass"),"n":scalar("second mass"),"a":scalar("first normal speed component"),"b":scalar("first tangential speed component"),"c":scalar("second normal speed component"),"d":scalar("second tangential speed component"),"e":rate("normal restitution coefficient")},'frictionless_oblique_collision','Normal restitution and conserved tangent velocities in a planar two-body collision.',calc,
(('first outgoing normal and tangent velocity vector', 'vector', False), ('second outgoing normal and tangent velocity vector', 'vector', False), ('normal impulse magnitude', 'number', False), ('kinetic energy lost', 'number', False), ('normal separation velocity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
