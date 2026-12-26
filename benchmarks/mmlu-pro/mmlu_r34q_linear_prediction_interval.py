# SPDX-License-Identifier: Apache-2.0
"""Classical homoscedastic simple least-squares mean-response and individual-prediction variance at specified predictor."""
from mmlu_r34q_support import *
def calc(n,mu,ss,a,b,s,x,t):
    n=integer(n,3);positive(ss,t);nonnegative(s);y=a+b*x;h=F(1,n)+(x-mu)**2/ss;v=s*h;w=s*(1+h)
    return y,h,v,w,t*sqrt(v),t*sqrt(w)
MODELS=(model('simple linear regression with supplied residual variance design moments for a single target',{'n':scalar('sample size'),'mu':scalar('predictor mean'),'ss':scalar('centered predictor sum of squares'),'a':scalar('fitted intercept'),'b':scalar('fitted slope'),'s':scalar('estimated residual variance'),'x':scalar('target predictor value'),'t':scalar('supplied positive t critical value')},'linear_prediction_interval','Classical homoscedastic simple least-squares mean-response and individual-prediction variance at specified predictor.',calc,
(('fitted response', 'number', False), ('target design leverage', 'number', False), ('estimated mean response variance', 'number', False), ('estimated individual prediction variance', 'number', False), ('mean response interval half width', 'number', True), ('individual prediction interval half width', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
