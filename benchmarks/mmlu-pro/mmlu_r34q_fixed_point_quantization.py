# SPDX-License-Identifier: Apache-2.0
"""Scale by fractional-bit power of two, round ties to even, saturate into signed integer representable range."""
from mmlu_r34q_support import *
def calc(n,f,x):
    n=integer(n,2,60);f=integer(f,0,n-1);s=2**f;lo=-2**(n-1);hi=-lo-1
    c=max(lo,min(hi,round(x*s)));y=F(c,s)
    return c,y,y-x,F(lo,s),F(hi,s),F(1,s)
MODELS=(model('signed twos complement fixed point quantization with nearest even rounding and saturation',{'n':scalar('total bit count'),'f':scalar('fractional bit count'),'x':scalar('unquantized real input')},'fixed_point_quantization','Scale by fractional-bit power of two, round ties to even, saturate into signed integer representable range.',calc,
(('stored signed integer', 'number', False), ('represented real value', 'number', False), ('signed error represented minus input', 'number', False), ('minimum representable value', 'number', False), ('maximum representable value', 'number', False), ('quantization step', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
