# SPDX-License-Identifier: Apache-2.0
"""Count positive-negative wins, ties and losses and calculate rank ROC area."""
from mmlu_r37q_support import *
def calc(x,y):
    matching(x,y);y=ints(y,0,1);a=tuple(t for t,c in zip(x,y) if c);b=tuple(t for t,c in zip(x,y) if not c)
    if not a or not b:raise ValueError("both classes required")
    win=sum(i>j for i in a for j in b);tie=sum(i==j for i in a for j in b);pairs=len(a)*len(b)
    return win,tie,pairs-win-tie,F(2*win+tie,2*pairs)
MODELS=(model('binary classifier rank statistic with explicit scores and binary observed classes',{'x':vec('predicted score vector'),'y':vec('binary class vector')},'binary_classifier_rank_auc','Count positive-negative wins, ties and losses and calculate rank ROC area.',calc,(('strict positive negative ranking wins', 'number', False), ('positive negative ranking ties', 'number', False), ('strict ranking losses', 'number', False), ('roc area with half credit for ties', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
