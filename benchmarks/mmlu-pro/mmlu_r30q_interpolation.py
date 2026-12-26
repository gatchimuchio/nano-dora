# SPDX-License-Identifier: Apache-2.0
"""Exact polynomial interpolation and quadrature from equispaced samples."""
from mmlu_r30q_support import *

def lagrange(xs,ys,x,deriv=False):
    n=len(xs)
    if not 1<=n<=25 or len(ys)!=n or len(set(xs))!=n:raise ValueError("distinct sample points required")
    total=F(0)
    for i in range(n):
        z=F(0)
        others=[j for j in range(n) if j!=i]
        if deriv:
            for k in others:
                z+=math.prod(x-xs[j] for j in others if j!=k)
        else:z=math.prod(x-xs[j] for j in others)
        total+=ys[i]*z/F(math.prod(xs[i]-xs[j] for j in others))
    return total

def simpson(h,f):
    positive(h)
    n=len(f)-1
    if n<=0 or n%2:raise ValueError("positive even number of subintervals")
    return h/3*(f[0]+f[-1]+sum((4 if i%2 else 2)*f[i] for i in range(1,n)))

def hermite(x0,x1,y0,y1,m0,m1,x,quantity):
    positive(x1-x0)
    d=x1-x0;t=(x-x0)/d
    if not 0<=t<=1:raise ValueError("interpolating interval")
    if quantity=="value":return ((2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*d*m0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*d*m1)
    return ((6*t*t-6*t)*y0+(-6*t*t+6*t)*y1)/d+(3*t*t-4*t+1)*m0+(3*t*t-2*t)*m1

MODELS=(
 Model(r"lagrange interpolation model|polynomial interpolant",{"xs":vec("sample abscissas|x coordinates|x values"),"ys":vec("sample ordinates|y coordinates|y values"),"x":scalar("evaluation point|target x")},{
 r"interpolated (?:polynomial )?value":out("lagrange_interpolation","evaluate unique degree less than sample count interpolant with Lagrange basis",lagrange),
 r"interpolant derivative":out("lagrange_derivative","exact derivative of each Lagrange basis product",lambda **v:lagrange(**v,deriv=True))}),
 Model(r"composite simpson quadrature with equally spaced samples|composite simpson's one-third rule",{"h":scalar("sample spacing|step size"),"f":vec("sampled function values|function values")},{
 r"integral estimate|approximated integral":out("simpson_samples","Simpson 1/3 quadrature with alternating 4,2 weights",simpson)}),
 Model(r"cubic hermite interpolation on one interval",{"x0":scalar("left x|x0"),"x1":scalar("right x|x1"),"y0":scalar("left value|y0"),"y1":scalar("right value|y1"),"m0":scalar("left derivative|m0"),"m1":scalar("right derivative|m1"),"x":scalar("evaluation point|target x")},{
 r"interpolated value":out("hermite_value","evaluate Hermite basis cubic with specified endpoint slopes",lambda **v:hermite(**v,quantity="value")),
 r"interpolant derivative":out("hermite_derivative","differentiate Hermite basis cubic in original coordinate",lambda **v:hermite(**v,quantity="derivative"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
