# SPDX-License-Identifier: Apache-2.0
"""Finite base arithmetic, representation bounds, and discrete information."""
from math import comb,log2
from decimal import Decimal,ROUND_HALF_UP
from fractions import Fraction
import re
from mmlu_atoms import _clean
from mmlu_discrete import _number

def _pick(c,tag,reason,value,predicate):
    hits=[i for i,s in enumerate(c) if predicate(s)]
    if len(hits)==1:return hits[0],"radix_"+tag,reason,str(value)

def _integer(c,tag,reason,value):
    return _pick(c,tag,reason,value,lambda s:_number(s)==value)

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(x) for x in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"a (binary|octal|decimal|hexadecimal) number system has how many digits",q):
        v={"binary":2,"octal":8,"decimal":10,"hexadecimal":16}[m[1]]
        return _integer(c,"digit_count",f"base {v} positional representation has {v} digits",v)
    if m:=re.fullmatch(r"if a (hexadecimal|octal) number needs to convert to binary\. for each \1 digit, there will be how many bits",q):
        v={"hexadecimal":16,"octal":8}[m[1]]
        return _integer(c,"base_bits",f"2^n={v}",(v-1).bit_length())
    if re.fullmatch(r"how many bits are required to store one bcd digit",q):
        return _integer(c,"bcd_width","ten decimal digit values require ceil(log2(10)) bits",(10-1).bit_length())
    if m:=re.fullmatch(r"which of the following is the (hexadecimal|octal|binary) representation of the decimal number (\d{1,15})_\{10\}",q):
        base={"hexadecimal":16,"octal":8,"binary":2}[m[1]];v=int(m[2])
        def agrees(s):
            match=re.fullmatch(r"([0-9a-f]{1,60})_\{"+str(base)+r"\}",s)
            if not match:return False
            try:return int(match[1],base)==v
            except ValueError:return False
        return _pick(c,"conversion",f"parse base {base} positional digits, compare integer to {v}",v,agrees)
    if m:=re.fullmatch(r"in which of the following representations of numbers by (\d{1,2})-bit words is the addition of the integers (-?\d+) and (-?\d+) within range\? i\. one's complement ii\. two's complement iii\. sign and magnitude",q):
        n,a,b=map(int,m.groups())
        if 2<=n<=64:
            upper=2**(n-1)-1;lower=(-upper,-upper-1,-upper)
            values=(a,b,a+b)
            valid=tuple(str(i+1) for i,lo in enumerate(lower) if all(lo<=z<=upper for z in values))
            options={"i and ii only":("1","2"),"i, ii, and iii":("1","2","3"),"iii only":("3",),"ii and iii only":("2","3"),"i and iii only":("1","3"),"i only":("1",),"ii only":("2",),"all are out of range":(),"none of the above":(),"only in signed magnitude and one's complement":("1","3")}
            return _pick(c,"signed_range",f"n={n}; operands and sum={values}; lower bounds={lower}, upper={upper}",valid,lambda s:options.get(s)==valid)
    if m:=re.fullmatch(r"obtain the 1's and 2's complements of the following binary numbers: (.+)",q):
        cells=re.findall(r"([a-z])\)\s*([01]{1,64})",m[1])
        if not cells or len(cells)>12 or len(set(k for k,_ in cells))!=len(cells) or " ".join(k+")"+v for k,v in cells)!=m[1].replace(") ",")"):return None
        expected=[]
        for k,v in cells:
            n=len(v);a=(2**n-1)-int(v,2);b=(a+1)%2**n
            expected.append((k,format(a,f"0{n}b"),format(b,f"0{n}b")))
        def agrees(s):
            parts=s.split("; ")
            if len(parts)!=len(expected):return False
            parsed=[re.fullmatch(r"([a-z])\) 1's complement: ([01]+), 2's complement: ([01]+)",p) for p in parts]
            return all(parsed) and [x.groups() for x in parsed]==expected
        return _pick(c,"complements","each n-bit word: ones=2^n−1−x, twos=(ones+1) mod 2^n",expected,agrees)
    if m:=re.fullmatch(r"round ([+-]?(?:\d+\.\d+|\.\d+)) to \(a\) (\d) decimal places? \(b\) (\d) decimal places? \(c\) (\d) decimal places?",q):
        value=Decimal(m[1]);places=tuple(map(int,m.groups()[1:]));expected=tuple(value.quantize(Decimal(1).scaleb(-n),rounding=ROUND_HALF_UP) for n in places)
        def agrees(s):
            m=re.fullmatch(r"\(a\) ([+-]?[\d.]+),? \(b\) ([+-]?[\d.]+),? \(c\) ([+-]?[\d.]+)",s)
            return m and tuple(map(Decimal,m.groups()))==expected
        return _pick(c,"decimal_rounding",f"decimal nearest quantum for {places}, half-up tie convention",expected,agrees)
    if m:=re.fullmatch(r"a cascade of n identical independent binary symmetric channels each with raw error probability p, and 0<p<1\. what is the capacity of the cascade when n goes to infinity",q):
        return _integer(c,"cascade_limit","effective error probability [1−(1−2p)^n]/2 tends to 1/2; binary symmetric capacity 1−H2(1/2)=0",0)
    if m:=re.fullmatch(r"consider a (\d{1,3})-key typewriter\. suppose that pushing a key results in printing that letter or the next \(with equal probability\)\. thus a results in a or b,\.\.\., z results in z or a\. what is the capacity of this channel in bits",q):
        # The stated A-Z cycle requires alphabet size 26.
        if int(m[1])!=26:return None
        v=log2(int(m[1]))-1
        return _pick(c,"cyclic_channel","weakly symmetric channel; equiprobable input gives H(Y)=log2(N); H(Y|X)=1",v,lambda s:bool(re.fullmatch(r"\d+\.\d+",s)) and abs(float(s)-v)<=.5*10**(-len(s.split(".")[1])))
    if m:=re.fullmatch(r"find the entropy rate of the markov chain associated with a random walk of a king on the (\d{1,2}) by (\d{1,2}) chessboard\. use base 2 logarithm and return the entropy rate in bits",q):
        n,m=map(int,m.groups())
        if n*m>1:
            degrees=[sum(0<=i+di<n and 0<=j+dj<m for di in (-1,0,1) for dj in (-1,0,1) if (di,dj)!=(0,0)) for i in range(n) for j in range(m)]
            v=sum(d*log2(d) for d in degrees)/sum(degrees)
            return _pick(c,"king_entropy",f"stationary probability degree/sum degree for simple undirected walk; degrees={degrees}",v,lambda s:bool(re.fullmatch(r"\d+\.\d+",s)) and abs(float(s)-v)<=.5*10**(-len(s.split(".")[1])))
