# SPDX-License-Identifier: Apache-2.0
"""Finite coding, search, and communications models; no label or ID access."""
from fractions import Fraction as F
from itertools import combinations
import re

def _text(s):
    return " ".join(s.lower().replace("’","'").replace("−","-").split()).rstrip(" ?.")

def _pick(c,rule,trace,value,parse):
    hits=[]
    for i,s in enumerate(c):
        try:
            if parse(s)==value:hits.append(i)
        except (ValueError,AttributeError,ArithmeticError,KeyError,TypeError):
            continue
    if len(hits)==1:
        return hits[0],"computing_"+rule,trace,str(value)

def _n(s):
    return int(s.replace(",",""))

def _rate(n,u):
    return F(n)*{"gbps":10**9,"mbps":10**6,"kbps":1000,"bps":1}[u]

def _codes(q,c):
    if m:=re.fullmatch(r"a particular disk unit uses a bit string to record the occupancy or vacancy of its tracks, with o denoting vacant and 1 denoting occupied\. a (\d+)-bit segment of this string has the hexadecimal value ([0-9a-f]+)\. the percentage of occupied tracks for the corresponding part of the disk, to the nearest percent, is",q):
        bits=int(m[1]); data=int(m[2],16)
        if 0<bits<=4096 and 4*len(m[2])==bits:
            frac=F(100*data.bit_count(),bits)
            return _pick(c,"occupancy",f"100*popcount({m[2]}_16)/{bits}={frac}; round to nearest percent",int(frac+F(1,2)),lambda s:int(re.fullmatch(r"(\d+)%",s)[1]))
    if m:=re.fullmatch(r"calculate the hamming pairwise distances and determine the minimum hamming distance among the following codewords: ([01]+(?: *, *[01]+)+)",q):
        words=tuple(x.strip() for x in m[1].split(","))
        if len(set(map(len,words)))==1 and len(words)<=128:
            distances=tuple(sum(x!=y for x,y in zip(a,b)) for a,b in combinations(words,2))
            return _pick(c,"hamming",f"minimum pair distance from bit disagreements {distances}",min(distances),int)
    if m:=re.fullmatch(r"calculate the number of parity bits required in order to code an ?information consisting of one binary bit on each input line, into ?the hamming code, if each input information has: a\) (\d+) bits, and, b\) (\d+) bits",q):
        sizes=tuple(map(int,m.groups()))
        if 0<min(sizes)<=max(sizes)<=10**6:
            count=lambda k:next(r for r in range(32) if 2**r>=k+r+1)
            def parse(s):
                x=re.fullmatch(r"a\) (\d+) parity bits?, b\) (\d+) parity bits?",s)
                return tuple(map(int,x.groups()))
            return _pick(c,"parity",f"minimum r with 2^r≥m+r+1 for m={sizes}",tuple(map(count,sizes)),parse)
    if m:=re.fullmatch(r"obtain the 1's and 2's complements of the following binary numbers: (.+)",q):
        pairs=re.findall(r"([a-z])\) *([01]+)",m[1])
        if pairs and " ".join(f"{a}){b}" for a,b in pairs)==re.sub(r"\) +",")",m[1]) and len({a for a,b in pairs})==len(pairs):
            expected=tuple((a,format((1<<len(b))-1-int(b,2),f"0{len(b)}b"),format((-int(b,2))%(1<<len(b)),f"0{len(b)}b")) for a,b in pairs)
            def parse(s):
                p=r"([a-z])\) 1's complement: ([01]+), 2's complement: ([01]+)"
                return tuple(re.fullmatch(p,x).groups() for x in s.split("; "))
            return _pick(c,"complement","one's=(2^width−1) xor value; two's=(−value) mod 2^width for each operand",expected,parse)
    if m:=re.fullmatch(r"which of the following pairs of (\d+)-bit, two's-complement numbers will result in overflow when the members of the pairs are added",q):
        width=int(m[1])
        if 2<=width<=128:
            low=-(1<<(width-1)); high=-low-1
            def parse(s):
                a,b=re.fullmatch(rf"([01]{{{width}}}), ([01]{{{width}}})",s).groups()
                val=lambda x:int(x,2)-(1<<width) if x[0]=="1" else int(x,2)
                return not low<=val(a)+val(b)<=high
            return _pick(c,"overflow",f"signed width {width}: allowed sum interval [{low},{high}]",True,parse)
    if m:=re.fullmatch(r"each student that enrolls at a school is assigned a unique id number, which is stored as a binary number\. the id numbers increase sequentially by (\d+) with each newly enrolled student\. if the id number assigned to the last student who enrolled was the binary number ([01 ]+), what binary number will be assigned to the next student who enrolls",q):
        step=int(m[1]); old=m[2].replace(" ","")
        if step>0 and int(old,2)+step<2**len(old):
            return _pick(c,"binary_increment",f"base-two {old}+{step}",int(old,2)+step,lambda s:int(s.replace(" ",""),2))
    if m:=re.fullmatch(r"consider the following numbers\. (.+) which of the following lists the numbers in order from least to greatest",q):
        vals=re.findall(r"° (binary|decimal|hexadecimal) ([0-9a-f]+)",m[1])
        radix={"binary":2,"decimal":10,"hexadecimal":16}
        if vals and " ".join(f"° {a} {b}" for a,b in vals)==m[1]:
            def numeric(x):return int(x[1],radix[x[0]])
            if len(set(map(numeric,vals)))==len(vals):
                expected=tuple(sorted(vals,key=numeric))
                return _pick(c,"radix_sort",f"convert each to integer and sort: {tuple(map(numeric,vals))}",expected,lambda s:tuple(tuple(x.split()) for x in s.split(", ")))

def _algorithms(q,c):
    if m:=re.fullmatch(r"a sorted list of numbers contains (\d+) elements\. which of the following is closest to the maximum number of list elements that will be examined when performing a binary search for a value in the list",q):
        n=int(m[1])
        if n>0 and all(s.isdecimal() for s in c):
            count=n.bit_length()
            nearest=min(abs(int(s)-count) for s in c)
            return _pick(c,"search_closest",f"binary search worst-case floor(log2({n}))+1={count}; closest offered",nearest,lambda s:abs(int(s)-count))
    if m:=re.fullmatch(r"a sorted list of (\d+) integers is to be searched to determine whether the value -?\d+ is in the list\. assuming that the most efficient searching algorithm is used, what is the maximum number of elements that must be examined",q):
        n=int(m[1])
        if n>0:
            return _pick(c,"search_worst",f"comparison search worst-case floor(log2({n}))+1",n.bit_length(),int)
    if q in ("which is the smallest asymptotically","which is the largest asymptotically"):
        def growth(s):
            m=re.fullmatch(r"o\((.+)\)",s)
            x=m[1]
            if x=="1":return (0,0,0)
            if x=="log log n":return (0,0,1)
            if x=="log n":return (0,1,0)
            if x=="sqrt(n)" or x=="n^1/2":return (1,F(1,2),0)
            if x=="n":return (1,1,0)
            if x=="n log n":return (1,1,1)
            if x=="n!":return (3,0,0)
            if a:=re.fullmatch(r"n\^(\d+)",x):return (1,int(a[1]),0)
            if a:=re.fullmatch(r"(\d+)\^n",x):
                if int(a[1])>1:return (2,int(a[1]),0)
            raise ValueError
        ranks=tuple(map(growth,c))
        extreme=(min if "smallest" in q else max)(ranks)
        return _pick(c,"growth_order","ordered growth classes: constant, logarithmic, polynomial, exponential, factorial",extreme,growth)
    if m:=re.fullmatch(r"you want to cluster (\d+) points into (\d+) clusters using the k-means clustering algorithm\. suppose after the first iteration, clusters (.+) contain the following two-dimensional points: (.+) what are the cluster centers computed for these (\d+) clusters",q):
        n,k=int(m[1]),int(m[2])
        groups=list(re.finditer(r"(c\d+) contains the (\d+) points: \{([^{}]+)\}",m[4]))
        if len(groups)!=k or k!=int(m[5]) or " ".join(g[0] for g in groups)!=m[4]:return None
        centers=[];total=0
        for g in groups:
            pts=re.findall(r"\((-?\d+), *(-?\d+)\)",g[3])
            if len(pts)!=int(g[2]) or not pts or re.sub(r" +","",g[3])!=",".join(f"({a},{b})" for a,b in pts):return None
            total+=len(pts)
            centers.append((g[1],F(sum(int(a) for a,b in pts),len(pts)),F(sum(int(b) for a,b in pts),len(pts))))
        if total!=n or len({name for name,_,_ in centers})!=k or re.findall(r"c\d+",m[3])!=[name for name,_,_ in centers]:return None
        def parse(s):
            parts=re.findall(r"(c\d+): \((-?\d+(?:\.\d+)?), *(-?\d+(?:\.\d+)?)\)",s)
            if re.fullmatch(r"c\d+: \(-?\d+(?:\.\d+)?, *-?\d+(?:\.\d+)?\)(?:, c\d+: \(-?\d+(?:\.\d+)?, *-?\d+(?:\.\d+)?\))*",s):
                return tuple((name,F(a),F(b)) for name,a,b in parts)
        return _pick(c,"centroids","mean of each coordinate across members of each cluster",tuple(centers),parse)

def _network(q,c):
    if m:=re.fullmatch(r"the bandwidth of an analog signal is (\d+(?:\.\d+)?) *khz\. an a/d converter is used to convert the signal from analog to digital\. what is the minimum sampling rate for eliminating the aliasing problem\? \(in khz\)",q):
        return _pick(c,"nyquist",f"baseband sampling rate ≥2B, B={m[1]} kHz",2*F(m[1]),F)
    if m:=re.fullmatch(r"in a gigabit ethernet lan, the average size of a frame is ([\d,]+) bytes\. if a noise of (\d+(?:\.\d+)?) *ms occurs on the lan, how many frames are destroyed",q):
        size,duration=_n(m[1]),F(m[2])
        if size>0 and duration>0:
            return _pick(c,"frame_count",f"continuous full-rate idealization, 10^9 bits/s * {duration}/1000 / (8*{size})",duration*10**6/(8*size),F)
    if m:=re.fullmatch(r"two computers communicate with each other by sending data packets across a local area network\. the size of these packets is ([\d,]+) bytes\. the network has the capacity to carry ([\d,]+) packets per second\. the cpu time required to execute the network protocol to send one packet is (\d+(?:\.\d+)?) milliseconds\. the maximum rate at which one computer can send data to another is approximately",q):
        size,n,ms=_n(m[1]),_n(m[2]),F(m[3])
        if size>0 and n>0 and ms>0:
            return _pick(c,"packet_bottleneck",f"size*min(network packet rate,1000/CPU ms)={size}*min({n},1000/{ms})",size*min(n,1000/ms),lambda s:_n(re.fullmatch(r"([\d,]+) bytes/ *second",s)[1]))
    if m:=re.fullmatch(r"in a csma/cd network with a data rate of (\d+(?:\.\d+)?) (gbps|mbps|kbps|bps), the minimum frame size is found to be (\d+) bits for the correct operation of the collision detection process\. what should be the minimum frame size \(in bits\) if we increase the data rate to (\d+(?:\.\d+)?) (gbps|mbps|kbps|bps)",q):
        a,b=_rate(m[1],m[2]),_rate(m[4],m[5])
        if 0<a<b:
            return _pick(c,"collision_window",f"fixed round-trip propagation time, size scales with rate {b}/{a}",int(m[3])*b/a,F)

def infer(question,choices):
    q=_text(question); c=tuple(_text(s) for s in choices)
    try:return _codes(q,c) or _algorithms(q,c) or _network(q,c)
    except (ValueError,AttributeError,ArithmeticError,KeyError,TypeError):return None
