# SPDX-License-Identifier: Apache-2.0
"""Hypothetical population analytic logistic solution with positive intrinsic growth."""
from mmlu_r33q_support import *
def calc(k,n,r,t):
    positive(k,n,r,k-n);nonnegative(t);a=(k-n)/n;v=float(k)/(1+float(a)*math.exp(-float(r*t)))
    return v,v/k,r*v*(1-v/k),math.log(float(a))/r,r*k/4
MODELS=(model('hypothetical continuous logistic population growth with constant positive carrying capacity and intrinsic rate',{"k":scalar("carrying capacity"),"n":scalar("initial population"),"r":scalar("intrinsic growth rate"),"t":scalar("elapsed model time")},'continuous_logistic_growth','Hypothetical population analytic logistic solution with positive intrinsic growth.',calc,
(('population at elapsed time', 'number', True), ('population divided by carrying capacity at elapsed time', 'number', True), ('instantaneous population growth rate at elapsed time', 'number', True), ('time of inflection relative to initial observation', 'number', True), ('maximum possible instantaneous growth rate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
