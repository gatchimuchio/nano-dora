# SPDX-License-Identifier: Apache-2.0
"""General finite dynamic programs for sequences, coins and traveling salesman."""
from fractions import Fraction as F
from itertools import combinations
import re
from mmlu_extended_model_support import *

def infer(question,choices):
    q=clean(question)
    literal_question=" ".join(question.strip().rstrip("?.").split())
    try:
        if m:=re.fullmatch(rf"{ASK}(levenshtein edit distance|length of (?:a |the )?longest common subsequence|length of (?:a |the )?longest common substring) (?:between|of) [\"']([a-z0-9]{{0,100}})[\"'] and [\"']([a-z0-9]{{0,100}})[\"']",literal_question,flags=re.I):
            t,x,y=m.groups();t=t.lower()
            prev=list(range(len(y)+1)) if t.startswith("levenshtein") else [0]*(len(y)+1);best=0
            for i,a in enumerate(x,1):
                row=[i if t.startswith("levenshtein") else 0]
                for j,b in enumerate(y,1):
                    if t.startswith("levenshtein"):v=min(prev[j]+1,row[j-1]+1,prev[j-1]+(a!=b))
                    elif t.endswith("subsequence"):v=prev[j-1]+1 if a==b else max(row[j-1],prev[j])
                    else:v=prev[j-1]+1 if a==b else 0
                    row.append(v);best=max(best,v)
                prev=row
            v=best if t.endswith("substring") else prev[-1]
            return result("dp_sequence","dynamic program over all prefixes with insertion/deletion/substitution or matching recurrence",v,choices)
        if m:=re.fullmatch(rf"coin change model\s*:\s*denominations\s*=\s*({V})\s*;\s*amount\s*=\s*(\d{{1,5}})\s*;\s*unlimited coins\s*[.;]\s*{ASK}(minimum number of coins|number of unordered ways|number of ordered ways)",q):
            c=tuple(bounded_int(v,1,10000) for v in seq(m[1]));a=bounded_int(m[2],0,10000);t=m[3]
            if len(set(c))!=len(c) or len(c)>100:return None
            if t.startswith("minimum"):
                dp=[0]+[a+1]*a
                for i in range(1,a+1):
                    dp[i]=min([dp[i-c0]+1 for c0 in c if i>=c0]+[a+1])
                v=dp[a]
                if v>a:return None
            else:
                dp=[1]+[0]*a
                if t.startswith("number of unordered"):
                    for c0 in c:
                        for i in range(c0,a+1):
                            dp[i]+=dp[i-c0]
                            if dp[i]>10**20:return None
                else:
                    for i in range(1,a+1):
                        dp[i]=sum(dp[i-c0] for c0 in c if i>=c0)
                        if dp[i]>10**20:return None
                v=dp[a]
            return result("dp_coin_change","build amount states; loop order distinguishes unordered combinations from ordered sequences",v,choices)
        if m:=re.fullmatch(rf"traveling salesman model\s*:\s*distance matrix\s*=\s*({M})\s*;\s*start city\s*=\s*(\d{{1,2}})\s*;\s*city indices start at 1\s*[.;]\s*{ASK}(minimum tour length|minimum hamiltonian path length starting at given city)",q):
            a=matrix(m[1]);n=len(a);s=bounded_int(m[2],1,n)-1
            if not 2<=n<=12 or len(a[0])!=n or any(x<0 for r in a for x in r) or any(a[i][i]!=0 for i in range(n)):return None
            dp={(1<<s,s):F(0)}
            for mask in range(1<<n):
                if not (mask>>s)&1:continue
                for i in range(n):
                    if (mask,i) not in dp:continue
                    for j in range(n):
                        if (mask>>j)&1:continue
                        key=(mask|1<<j,j);v=dp[mask,i]+a[i][j]
                        if key not in dp or v<dp[key]:dp[key]=v
            full=(1<<n)-1
            ends=[dp[full,i]+(a[i][s] if m[3]=="minimum tour length" else 0) for i in range(n) if i!=s and (full,i) in dp]
            if ends:return result("dp_held_karp","subset DP stores minimum cost to each endpoint; append return edge for a tour",min(ends),choices)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,IndexError):return None
