# SPDX-License-Identifier: Apache-2.0
"""Exact interior mixed equilibria and zero-sum minimax values of 2x2 games."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,NUM,number,result
def infer(question,choices):
    q=clean(question)
    try:
        # Two actions per player, explicitly payoff order row,column.
        m=re.fullmatch(rf"(?:two-player |2x2 )?(?:normal-form game|mixed strategy game):\s*payoff matrix \(row,\s*column\)\s*[:=]\s*\[\s*\[\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)\s*,\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)\s*\]\s*,\s*\[\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)\s*,\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)\s*\]\s*\]\s*[.;]\s*(?:find|calculate|what is) (?:the )?(.+)",q)
        if m:
            a,e,b,f,c,g,d,h=map(number,m.groups()[:8]);t=m[9]
            # Row indifference determines column mixing q; column
            # indifference determines row mixing p.
            z=a-b-c+d;w=e-f-g+h
            if z==0 or w==0:return None
            y=(d-b)/z;x=(h-g)/w
            if not 0<x<1 or not 0<y<1:return None
            if a*y+b*(1-y)!=c*y+d*(1-y) or e*x+g*(1-x)!=f*x+h*(1-x):return None
            if t=="interior mixed nash probability of row action 1":v=x;kind="rate"
            elif t=="interior mixed nash probability of row action 2":v=1-x;kind="rate"
            elif t=="interior mixed nash probability of column action 1":v=y;kind="rate"
            elif t=="interior mixed nash probability of column action 2":v=1-y;kind="rate"
            elif t=="row player's expected payoff at interior mixed nash equilibrium":v=a*y+b*(1-y);kind="number"
            elif t=="column player's expected payoff at interior mixed nash equilibrium":v=e*x+g*(1-x);kind="number"
            else:return None
            return result("mixed_game_indifference","solve both players' indifference equations and require an interior probability pair",v,choices,kind,approximate=True)
        m=re.fullmatch(rf"two-player zero-sum game:\s*row payoff matrix\s*[:=]\s*\[\s*\[\s*({NUM})\s*,\s*({NUM})\s*\]\s*,\s*\[\s*({NUM})\s*,\s*({NUM})\s*\]\s*\]\s*[.;]\s*(?:find|calculate|what is) (?:the )?(minimax value|maximin value|value of the game|optimal probability of row action 1|optimal probability of column action 1)",q)
        if m:
            a,b,c,d=map(number,m.groups()[:4]);t=m[5]
            # Extremal candidates for the lower envelope of two linear row payoffs.
            candidates={F(0),F(1)}
            z=a-b-c+d
            if z and 0< (d-c)/z <1:candidates.add((d-c)/z)
            scores={x:min(c+(a-c)*x,d+(b-d)*x) for x in candidates};value=max(scores.values())
            if t.startswith("optimal"):
                if "column" in t:
                    candidates={F(0),F(1)}
                    if z and 0<(d-b)/z<1:candidates.add((d-b)/z)
                    scores={y:max(b+(a-b)*y,d+(c-d)*y) for y in candidates};best=min(scores.values())
                    if best!=value:return None
                else:best=value
                hits=[x for x,v in scores.items() if v==best]
                if len(hits)!=1:return None
                v=hits[0];kind="rate"
            else:v=value;kind="number"
            return result("mixed_game_zero_sum","optimize lower or upper envelope at boundaries and intersection; verify minimax",v,choices,kind,approximate=True)
    except (ValueError,ZeroDivisionError,OverflowError,IndexError):return None
