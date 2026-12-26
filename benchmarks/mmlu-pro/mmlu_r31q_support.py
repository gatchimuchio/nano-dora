# SPDX-License-Identifier: Apache-2.0
"""Complete typed observations and candidate-independent R31 computation."""
from mmlu_r30q_support import *
from mmlu_extended_model_support import matrix_result
from dataclasses import dataclass

@dataclass(frozen=True)
class R31Output(Output):
    def bind(self,vals,choices):
        if self.kind=="matrix":
            return matrix_result(self.law,self.trace,self.solve(**vals),choices)
        return super().bind(vals,choices)

def out(law,trace,f,kind="number",units=(),approx=False):
    return R31Output("r31_"+law,trace,f,kind,tuple(units),approx)

def bounded(x):
    if isinstance(x,F) and (x.numerator.bit_length()>2048 or x.denominator.bit_length()>2048):raise ValueError("rational budget")
    return x

def dot(a,b):
    if len(a)!=len(b):raise ValueError("dimension mismatch")
    return sum(x*y for x,y in zip(a,b))

def total_prob(p):
    probability(*p)
    if sum(p)!=1:raise ValueError("normalized probabilities")

def matching(*vectors):
    if len({len(x) for x in vectors})!=1 or not vectors[0]:raise ValueError("vector lengths")

def sqrt(x):
    if x<0:raise ValueError("nonnegative radicand")
    if isinstance(x,F):
        a,b=math.isqrt(x.numerator),math.isqrt(x.denominator)
        if a*a==x.numerator and b*b==x.denominator:return F(a,b)
    return math.sqrt(float(x))
