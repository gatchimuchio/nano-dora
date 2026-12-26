# SPDX-License-Identifier: Apache-2.0
"""Rigid-body rotational inertia and conservative rotational energy."""
from mmlu_r31q_support import *
def inertia(m,r):
    matching(m,r);positive(*m);nonnegative(*r)
    return sum(x*y*y for x,y in zip(m,r))
def moving(m,r,w,mode):
    i=inertia(m,r)
    if mode=="angular":return i*w
    return i*w*w/2
def shifted(i,m,d):
    nonnegative(i,d);positive(m);return i+m*d*d
def rolling(m,r,i,h,g,mode):
    positive(m,r,g);nonnegative(i,h)
    v2=2*m*g*h/(m+i/(r*r))
    if mode=="speed":return sqrt(v2)
    return sqrt(v2)/r
def torque_rotation(i,w,t,dt,mode):
    positive(i);nonnegative(dt)
    wf=w+t*dt/i
    if mode=="omega":return wf
    return i*(wf*wf-w*w)/2
MODELS=(
 Model(r"rigid assembly of point masses rotating about a fixed axis",{"m":vec("point masses in kilograms"),"r":vec("perpendicular distances from axis in meters"),"w":unit("angular speed|signed angular velocity","rad/s")},{
 r"moment of inertia in kilogram square meters":out("point_mass_inertia","sum mass times squared perpendicular distance",lambda m,r,w:inertia(m,r)),
 r"angular momentum about the axis in kilogram square meters per second":out("point_mass_angmom","I times signed angular velocity",lambda **v:moving(**v,mode="angular")),
 r"rotational kinetic energy in joules":out("point_mass_rotenergy","I times squared angular velocity over two",lambda **v:moving(**v,mode="energy"),units=("j","joules"))}),
 Model(r"parallel axis theorem for a rigid body and a shifted parallel axis",{"i":unit("centroidal moment of inertia","kg m^2"),"m":unit("mass","kg"),"d":unit("axis separation","m")},{
 r"shifted moment of inertia in kilogram square meters":out("parallel_axis","centroidal moment plus mass times squared axis offset",shifted)}),
 Model(r"rigid body rolling without slipping from rest down a lossless height drop",{"m":unit("mass","kg"),"r":unit("rolling radius","m"),"i":unit("central moment of inertia","kg m^2"),"h":unit("vertical drop","m"),"g":unit("gravitational acceleration","m/s^2")},{
 r"final translational speed":out("rolling_energy_speed","conserve mgh into translation and rotation with omega=v/r",lambda **v:rolling(**v,mode="speed"),units=("m/s",),approx=True),
 r"final angular speed":out("rolling_energy_omega","conservation of energy then omega=v/r",lambda **v:rolling(**v,mode="omega"),units=("rad/s",),approx=True)}),
 Model(r"fixed-axis rigid body accelerated by constant net torque",{"i":unit("moment of inertia","kg m^2"),"w":unit("initial signed angular velocity","rad/s"),"t":unit("signed torque|net torque","n m"),"dt":unit("elapsed time","s")},{
 r"final signed angular velocity":out("angular_impulse","constant angular acceleration torque/I integrated over interval",lambda **v:torque_rotation(**v,mode="omega"),units=("rad/s",)),
 r"net rotational work":out("rotational_work","change in rotational kinetic energy computed from torque impulse",lambda **v:torque_rotation(**v,mode="work"),units=("j","joules"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
