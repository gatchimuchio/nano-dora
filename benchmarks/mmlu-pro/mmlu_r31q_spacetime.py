# SPDX-License-Identifier: Apache-2.0
"""Dimensionless special-relativistic kinematics and energy-momentum."""
from mmlu_r31q_support import *
def lorentz(b):
    if abs(b)>=1:raise ValueError("subluminal velocity")
    return 1/sqrt(1-b*b)
def transform(t,x,b,mode):
    g=lorentz(b)
    return g*(t-b*x) if mode=="time" else g*(x-b*t)
def interval(t,x,b):
    lorentz(b);return t*t-x*x
def boost(u,b):
    if abs(u)>=1 or abs(b)>=1:raise ValueError("subluminal velocity")
    return (u-b)/(1-u*b)
def energy(b,mode):
    g=lorentz(b)
    if mode=="gamma":return g
    if mode=="kinetic":return g-1
    return g*b
MODELS=(
 Model(r"special-relativistic lorentz boost along positive x in units with c equal to one",{"t":scalar("initial time coordinate"),"x":scalar("initial spatial coordinate"),"b":scalar("signed boost speed as fraction of c")},{
 r"transformed time coordinate":out("lorentz_time_coordinate","gamma(t-beta*x) with c=1",lambda **v:transform(**v,mode="time"),approx=True),
 r"transformed spatial coordinate":out("lorentz_space_coordinate","gamma(x-beta*t) with c=1",lambda **v:transform(**v,mode="space"),approx=True),
 r"invariant spacetime interval squared using time-positive signature":out("lorentz_invariant_interval","t^2-x^2 in c=1 units",interval)}),
 Model(r"collinear relativistic velocity transformation to a moving observer",{"u":scalar("particle velocity as signed fraction of c"),"b":scalar("observer velocity as signed fraction of c")},{
 r"observed velocity as signed fraction of c":out("relativistic_velocity_transform","(u-beta)/(1-u*beta) in units c=1",boost)}),
 Model(r"massive particle special-relativistic energy-momentum ratios",{"b":scalar("signed speed as fraction of c")},{
 r"lorentz factor|gamma":out("relativistic_gamma","1/sqrt(1-beta^2)",lambda **v:energy(**v,mode="gamma"),approx=True),
 r"kinetic energy divided by rest energy":out("relativistic_kinetic_ratio","gamma-1",lambda **v:energy(**v,mode="kinetic"),approx=True),
 r"signed momentum multiplied by c divided by rest energy":out("relativistic_momentum_ratio","gamma times beta",lambda **v:energy(**v,mode="momentum"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
