# SPDX-License-Identifier: Apache-2.0
"""Quantitative computer architecture and bit-level representations."""
from fractions import Fraction as F
import re

from mmlu_model_support import ASK, NUM, clean, field, number, result, vector_result


def log2_power(n):
    if int(n)!=n or n<=0:raise ValueError("positive integer required")
    n=int(n)
    if n&(n-1):raise ValueError("not power of two")
    return n.bit_length()-1


def cache_address(bits,capacity,block,ways):
    if not 1<=bits<=128 or min(capacity,block,ways)<=0 or capacity%(block*ways):raise ValueError("invalid cache geometry")
    offset=log2_power(block);index=log2_power(capacity//(block*ways));tag=bits-index-offset
    if tag<0:raise ValueError("cache exceeds address space")
    return tag,index,offset


def pipeline_cycles(instructions,stages,stalls=0):
    if min(instructions,stages)<1 or stalls<0 or max(instructions,stages,stalls)>10**12:raise ValueError("invalid pipeline")
    return instructions+stages-1+stalls


def amdahl(fraction,speedup):
    if not 0<=fraction<=1 or speedup<=0:raise ValueError("invalid speedup")
    return 1/(1-fraction+fraction/speedup)


def hamming_parity_bits(data):
    if not 1<=data<=10**12:raise ValueError("invalid data size")
    r=0
    while 2**r<data+r+1:r+=1
    return r


def ieee_value(bits):
    size=len(bits)
    if size not in (16,32,64) or any(c not in "01" for c in bits):raise ValueError("unsupported binary float")
    ew={16:5,32:8,64:11}[size];mw=size-1-ew
    sign=(-1)**int(bits[0]);e=int(bits[1:1+ew],2);m=int(bits[1+ew:],2)
    if e==2**ew-1:raise ValueError("NaN or infinity")
    bias=2**(ew-1)-1
    sig=F(m,2**mw)+(1 if e else 0)
    expo=(e if e else 1)-bias
    return sign*sig*F(2)**expo


def quantity_bytes(q,names):
    m=re.findall(rf"\b(?:{names})\s*(?:=|:|is|of)\s*({NUM})\s*(bytes?|kib|mib|gib|tib|kb|mb|gb|tb)\b",q)
    if len(m)!=1:raise ValueError("storage field missing")
    v,unit=m[0];scale={"byte":1,"bytes":1,"kib":2**10,"mib":2**20,"gib":2**30,"tib":2**40}
    if unit not in scale:
        # Require explicit binary/decimal convention for ambiguous textbook KB.
        if "1 kb = 1024 bytes" in q or "binary units" in q:scale.update({"kb":2**10,"mb":2**20,"gb":2**30,"tb":2**40})
        elif "decimal units" in q:scale.update({"kb":10**3,"mb":10**6,"gb":10**9,"tb":10**12})
        else:raise ValueError("storage units unspecified")
    return number(v)*scale[unit]


def infer(question,choices):
    q=clean(question)
    if len(q)>10000 or re.search(r"\b(?:except|unless|not)\b",q):return None
    f=lambda names:field(q,names)
    try:
        if "cache" in q and "byte-addressed" in q and re.search(ASK+r"(?:number of )?(tag|index|set index|block offset|byte offset|offset) bits",q):
            bits=f("address bits|address width|physical address bits|physical address width")
            if bits.denominator!=1:return None
            capacity=quantity_bytes(q,"cache (?:data )?(?:capacity|size)")
            block=quantity_bytes(q,"(?:cache )?(?:block|line) size")
            if "direct mapped" in q or "direct-mapped" in q:ways=1
            elif "fully associative" in q or "fully-associative" in q:
                ways=capacity/block
            else:
                a=re.search(r"\b(\d+)[- ]way set[- ]associative\b",q)
                if not a:return None
                ways=int(a[1])
            if any(v!=int(v) for v in (capacity,block,ways)):return None
            tag,index,offset=cache_address(int(bits),int(capacity),int(block),int(ways))
            metric=re.search(ASK+r"(?:number of )?(tag|index|set index|block offset|byte offset|offset) bits",q)[1]
            value=tag if metric=="tag" else index if "index" in metric else offset
            return result("architecture_cache_bits",f"address={bits}; capacity={capacity}; block={block}; ways={ways}; bits=tag:{tag},index:{index},offset:{offset}",value,choices,units=("bits","bit"))
        if re.search(r"\b(?:amdahl'?s law|amdahl law)\b",q) and re.search(ASK+r"(?:overall |total |system )?speedup",q):
            frac=field(q,"(?:enhanced |accelerated )?fraction|fraction (?:enhanced|accelerated|improved)",rate=True)
            speed=f("component speedup|speedup factor|local speedup")
            val=amdahl(frac,speed)
            return result("architecture_amdahl",f"accelerated fraction={frac}; local speedup={speed}; S=1/((1-f)+f/s)",val,choices,approximate=True,units=("times",))
        if re.search(r"\b(?:ideal|stall-free|no stalls|without stalls)\b",q) and "pipeline" in q and re.search(ASK+r"(?:total |number of )?(?:clock )?cycles",q):
            s=re.search(r"\b(\d+)[- ]stage\s+(?:ideal )?pipeline\b",q)
            n=re.search(r"\b(\d+)\s+instructions\b",q)
            if not s or not n:return None
            cycles=pipeline_cycles(int(n[1]),int(s[1]))
            return result("architecture_pipeline",f"N={n[1]}; K={s[1]}; no stalls; cycles=N+K-1",cycles,choices,units=("cycles","clock cycles"))
        if "hamming" in q and re.search(ASK+r"(?:minimum |number of )?(?:hamming )?(?:parity|check|redundant) bits",q):
            n=re.search(r"\b(\d+)\s+data bits\b",q)
            if not n:return None
            if "single-error correction" not in q and "single error correction" not in q and "secded" not in q:return None
            r=hamming_parity_bits(int(n[1]))
            extended="secded" in q
            return result("architecture_hamming_check",f"m={n[1]}; minimum r with 2^r>=m+r+1; extended parity={extended}",r+int(extended),choices,units=("bits","bit"))
        if "hamming distance" in q and re.search(ASK+r"hamming distance",q):
            m=re.search(r"\b(?:between|of)\s+(?:the (?:binary )?(?:strings|words)\s+)?([01]{1,256})\s+and\s+([01]{1,256})\b",q)
            if not m or len(m[1])!=len(m[2]):return None
            n=sum(a!=b for a,b in zip(m[1],m[2]))
            return result("architecture_hamming_distance",f"bit strings {m[1]} and {m[2]}; unequal positions={n}",n,choices,units=("bits","bit"))
        if "ieee" in q and re.search(r"\b(?:754|binary16|binary32|binary64)\b",q) and re.search(ASK+r"(?:decimal|numeric|real) value",q):
            m=re.search(r"\b(?:bit pattern|bits|binary representation)\s*[:=]\s*([01](?:[01 ]{14,90})[01])\b",q)
            if not m:return None
            bits=m[1].replace(" ","")
            for label,length in (("binary16",16),("half precision",16),("binary32",32),("single precision",32),("binary64",64),("double precision",64)):
                if label in q and len(bits)!=length:return None
            value=ieee_value(bits)
            return result("architecture_ieee_value",f"IEEE 754 bits={bits}; exact exponent/significand decoding",value,choices)
        if re.search(r"\b(?:page size|paging)\b",q) and "byte-addressed" in q and re.search(ASK+r"(?:number of )?(?:page offset|virtual page number|vpn) bits",q):
            page=quantity_bytes(q,"page size")
            bits=f("virtual address bits|virtual address width|address width|address bits")
            if bits.denominator!=1 or bits>128:return None
            offset=log2_power(page)
            if offset>bits:return None
            value=offset if re.search(ASK+r"(?:number of )?page offset bits",q) else bits-offset
            return result("architecture_virtual_address",f"V={bits}; page={page}bytes; offset=log2(page)={offset}; vpn=V-offset",value,choices,units=("bits","bit"))
    except (ValueError,TypeError,ArithmeticError,IndexError,KeyError):return None
