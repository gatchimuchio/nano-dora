# SPDX-License-Identifier: Apache-2.0
"""exact integer-token sequence edit distance and longest common subsequence."""
from mmlu_r31q_support import *
def edit(a,b,ins,delete,sub):
    nonnegative(ins,delete,sub)
    row=[j*ins for j in range(len(b)+1)]
    for i,x in enumerate(a,1):
        new=[i*delete]
        for j,y in enumerate(b,1):new.append(min(new[-1]+ins,row[j]+delete,row[j-1]+(0 if x==y else sub)))
        row=new
    return row[-1]
def lcs(a,b):
    row=[0]*(len(b)+1)
    for x in a:
        new=[0]
        for j,y in enumerate(b,1):new.append(row[j-1]+1 if x==y else max(row[j],new[-1]))
        row=new
    return row[-1]
def prefix(a):
    p=[0]*len(a)
    for i in range(1,len(a)):
        j=p[i-1]
        while j and a[i]!=a[j]:j=p[j-1]
        if a[i]==a[j]:j+=1
        p[i]=j
    return p
fields={"a":vec("source sequence"),"b":vec("target sequence")}
MODELS=(
Model(r"weighted levenshtein edit distance on integer token sequences with no transpositions",{**fields,"ins":scalar("insertion cost"),"delete":scalar("deletion cost"),"sub":scalar("unequal token substitution cost")},{r"minimum total edit cost":out("levenshtein_weighted","dynamic program over prefix pairs.",edit)}),
Model(r"longest common subsequence of two integer token sequences",fields,{r"length of longest common subsequence":out("token_lcs","dynamic program over prefix pairs with matching token recurrence.",lcs)}),
Model(r"knuth morris pratt prefix function for an integer token sequence",{"a":vec("pattern token sequence")},{r"prefix function vector with proper prefixes":out("kmp_prefix","extend and fall back to previous proper border length.",prefix,"vector")}))
def infer(question,choices):return infer_models(question,choices,MODELS)
