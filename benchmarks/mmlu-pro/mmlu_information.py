# SPDX-License-Identifier: Apache-2.0
"""Information bounds, channel capacity, and finite binary representations."""
import re
from math import log2
from fractions import Fraction
from mmlu_atoms import _clean,_N
from mmlu_solution import _rounded

def _number(c,tag,proof,v,unit=""):
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(rf"({_N}){unit}",s)
        if m and _rounded(m[1],v):hits.append(i)
    if len(hits)==1:return hits[0],"information_"+tag,proof,format(v,".12g")

def _unique(c,tag,proof,v,parse):
    hits=[i for i,s in enumerate(c) if parse(s)==v]
    if len(hits)==1:return hits[0],"information_"+tag,proof,str(v)

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(x) for x in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,IndexError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"the color of a pixel can be represented using the rgb \(red, green, blue\) color model, which stores values for red, green, and blue, each ranging from (\d+) to (\d+)\. how many bits \(binary digits\) would be needed to represent a color in the rgb model",q):
        a,b=map(int,m.groups())
        if a<b and (b-a+1)&(b-a)==0:
            bits=3*(b-a).bit_length()
            return _number(c,"rgb_bits","three independent channels; ceil(log2(values)) bits per channel",bits)
    if m:=re.fullmatch(r"an online store uses (\d+)-bit binary sequences to identify each unique item for sale\. the store plans to increase the number of items it sells and is considering using (\d+)-bit binary sequences\. which of the following best describes the result of using \2-bit sequences instead of \1- *bit sequences",q):
        a,b=map(int,m.groups())
        if 0<a<b<=64:
            factor=2**(b-a)
            def parse(s):
                m=re.fullmatch(r"(\d+) times as many items can be uniquely identified",s)
                if m:return int(m[1])
            return _unique(c,"identifier_growth","binary n-bit codes have 2^n distinct words; ratio=2^(new-old)",factor,parse)
    if m:=re.fullmatch(r"(?:a|an) (\d+)-way,? set-associative cache is",q):
        ways=int(m[1])
        def parse(s):
            m=re.fullmatch(r"one in which each main memory word can be stored at any of (\d+) cache locations",s)
            if m:return int(m[1])
        if 1<=ways<=1024:
            return _unique(c,"cache_ways","address selects a set; each set has W eligible cache ways",ways,parse)
    if m:=re.fullmatch(r"given (\d+) colors whose rgb representations are given as follows: (.+), which color does not carry chrominance \(color\) information\? answer with (.+)",q):
        rows=re.findall(rf"color (\d+): \(({_N}), ({_N}), ({_N})\)",m[2])
        if len(rows)==int(m[1]) and [int(r[0]) for r in rows]==list(range(1,int(m[1])+1)):
            if m[2] != ", ".join("color "+i+": ("+", ".join((r,g,b))+")" for i,r,g,b in rows):return None
            achromatic=[int(i) for i,r,g,b in rows if Fraction(r)==Fraction(g)==Fraction(b)]
            if len(achromatic)==1:return _number(c,"achromatic","no chrominance when the three RGB components are equal",achromatic[0])
    if m:=re.fullmatch(r"consider the discrete memoryless channel y=xz where x and z are independent binary random variables that take on values 0 and 1\. let p\(z=1\)=("+_N+r")\. find the capacity of this channel in bits",q):
        p=float(m[1])
        if 0<p<1:
            if p<1e-12:return None
            entropy=-p*log2(p)-(1-p)*log2(1-p)
            v=log2(1+2**(-entropy/p))
            return _number(c,"z_channel","maximize H(Y)-H(Y|X)=h(p*q)-q*h(p); differentiate over q in [0,1]",v)
    if m:=re.fullmatch(r"for the zero-memory information source described by the table, find the average length \(l_avg\) of binary code needed to encode the symbols\. source symbol symbol probability p_i (.+)",q):
        entries=re.findall(r"s_(\d+) \((\d+)/(\d+)\)",m[1])
        if len(entries)>1 and m[1]==" ".join(f"s_{i} ({a}/{b})" for i,a,b in entries):
            p=[Fraction(int(a),int(b)) for _,a,b in entries]
            if len(set(i for i,_,_ in entries))==len(entries) and sum(p)==1 and all(x>0 and x.numerator==1 and x.denominator&(x.denominator-1)==0 for x in p):
                v=sum(x*(x.denominator.bit_length()-1) for x in p)
                return _number(c,"dyadic_entropy","dyadic probability p=2^-l; Kraft equality and optimal prefix length E[l]=H(X)",float(v),r" bits?/symbol")
    if m:=re.fullmatch(r"the cost of making the correct decisions for the given binary channel is zero, i\.e\., c\(d_1/x_1\)=c\(d_2/x_2\)=0\. the cost of making the incorrect decision d_1 is (twice|three times|four times) as much as that of making the incorrect decision d_2\. that is to say, c\(d_1/x_2\)=(\d+)c\(d_2/x_1\) which decision should be made, first, \(a\) when a y_1 is received, and \(b\) when a y_2 is received\? givenp\(y_1/x_1\)=("+_N+r"), p\(y_2/x_2\)=("+_N+r"), andp\(x_1\)=("+_N+r")",q):
        ratio={"twice":2,"three times":3,"four times":4}[m[1]]
        if int(m[2])!=ratio:return None
        a,b,p=map(Fraction,m.groups()[2:])
        if all(0<=x<=1 for x in (a,b,p)):
            risks=((ratio*(1-b)*(1-p),a*p),(ratio*b*(1-p),(1-a)*p))
            if any(l==r for l,r in risks):return None
            v=tuple(1 if l<r else 2 for l,r in risks)
            def parse(s):
                m=re.fullmatch(r"\(a\) decision made is d_([12]), \(b\) decision(?: made is)? d_([12])",s)
                if m:return tuple(map(int,m.groups()))
            return _unique(c,"bayes_risk","compare unnormalized posterior loss for each output: d1 cost R*P(x2,y), d2 cost P(x1,y)",v,parse)
