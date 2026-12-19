# SPDX-License-Identifier: Apache-2.0
"""Bounded architectural derivations, with complete quantity and unit binding."""
from fractions import Fraction as F
import re

N = r"([1-9][0-9]{0,11})"
D = r"([0-9]{1,10}(?:\.[0-9]{1,8})?)"
U = r"(bytes?|kb|kib|mb|mib|gb|gib)"
SIZE = {"byte":1,"bytes":1,"kb":1000,"kib":1024,"mb":10**6,"mib":2**20,"gb":10**9,"gib":2**30}
# Decimal KB vs binary KiB are not silently interchangeable.

def _clean(s):
    return " ".join(s.lower().replace("−","-").replace("’","'").split()).rstrip(" ?.")

def _scalar(s, unit=""):
    m=re.fullmatch(r"([0-9]{1,20}(?:\.[0-9]{1,10})?(?:/[1-9][0-9]{0,15})?)" +
                   (r"(?: *"+unit+r")?" if unit else ""),s)
    return F(m[1]) if m else None

def _pick(c, rule, trace, value, parser):
    values=[parser(x) for x in c]
    if any(x is None for x in values):
        return None
    matches=[i for i,x in enumerate(values) if x==value]
    if len(matches)==1:
        return matches[0],"architecture_"+rule,trace,str(value)

def _pow2(n):
    return n>0 and n&(n-1)==0

def _cache(q,c):
    m=re.fullmatch(r"(?:a|the) (?:direct-mapped|direct mapped) cache (?:has a capacity of|has a size of|contains) "+N+" *"+U+
                   r"(?: of data)?(?:,| and) (?:with )?(?:a )?block size (?:of|is) "+N+" bytes?\. "
                   r"(?:how many (?:cache )?(?:lines|blocks) (?:does it contain|are there|are in the cache)|"
                   r"what is the number of (?:cache )?(?:lines|blocks))",q)
    if m:
        total=int(m[1])*SIZE[m[2]]; block=int(m[3])
        if total%block==0:
            return _pick(c,"cache_lines",f"data capacity {total} B / block size {block} B",total//block,
                         lambda s:_scalar(s,r"(?:cache )?(?:lines?|blocks?)"))
    m=re.fullmatch(r"(?:a|the) (?:byte-addressable )?(?:computer|system) (?:uses|has) "+N+
                   r"-bit (?:physical )?addresses\. (?:a|the) (direct-mapped|direct mapped|[1-9][0-9]{0,3}-way set-associative) cache "
                   r"(?:has|contains) "+N+r" (?:data )?(?:bytes|b) (?:of data )?(?:with|and) (?:a )?block size (?:of|is) "+N+r" bytes?\. "
                   r"how many bits (?:are (?:needed|required)|are used) for (?:the )?(tag|index|set index|block offset|byte offset)",q)
    if m:
        width,total,block=int(m[1]),int(m[3]),int(m[4]); ways=1 if m[2].startswith("direct") else int(m[2].split("-")[0])
        if not 1<=width<=128 or total%(block*ways):
            return None
        sets=total//(block*ways)
        if not (_pow2(sets) and _pow2(block)):
            return None
        offset,index=block.bit_length()-1,sets.bit_length()-1
        tag=width-offset-index
        if tag<0:return None
        val={"tag":tag,"index":index,"set index":index,"block offset":offset,"byte offset":offset}[m[5]]
        return _pick(c,"cache_address",f"address bits={width}, sets={sets}, offset={offset}, index={index}, tag={tag}",
                     val,lambda s:_scalar(s,"bits?"))

def _timing(q,c):
    m=re.fullmatch(r"(?:a|the) processor (?:has a clock (?:rate|frequency) of|runs at) "+D+r" *(ghz|mhz|khz|hz)"
                   r"(?: and|\. (?:it|the processor)) (?:executes|has) "+N+r" instructions? "
                   r"(?:with an average cpi of|at an average cpi of|with a cpi of) "+D+r"\. "
                   r"what is (?:the )?(?:cpu |execution )?time (?:in|expressed in) (seconds|milliseconds|microseconds|nanoseconds)",q)
    if m:
        hz=F(m[1])*{"ghz":10**9,"mhz":10**6,"khz":1000,"hz":1}[m[2]]
        n,cpi=int(m[3]),F(m[4]); ticks={"seconds":1,"milliseconds":1000,"microseconds":10**6,"nanoseconds":10**9}[m[5]]
        if hz>0 and cpi>0:
            return _pick(c,"execution_time",f"{n} instructions × {cpi} cycles/instruction / {hz} Hz × {ticks}",
                         n*cpi/hz*ticks,lambda s:_scalar(s,m[5].removesuffix("s")+"s?"))
    m=re.fullmatch(r"(?:a|the) (?:cpu|processor) (?:has a clock (?:rate|frequency) of|runs at) "+D+
                   r" *(ghz|mhz|khz|hz)\. (?:what is|calculate) (?:the )?clock period (?:in|expressed in) (nanoseconds|microseconds|milliseconds|seconds)",q)
    if m:
        hz=F(m[1])*{"ghz":10**9,"mhz":10**6,"khz":1000,"hz":1}[m[2]]
        scale={"seconds":1,"milliseconds":1000,"microseconds":10**6,"nanoseconds":10**9}[m[3]]
        if hz:
            return _pick(c,"clock_period",f"T=1/{hz} Hz; scale={scale}",F(scale)/hz,lambda s:_scalar(s,m[3].removesuffix("s")+"s?"))
    m=re.fullmatch(r"(?:an? )?(?:ideal|stall-free) "+N+r"-stage pipeline (?:executes|processes) "+N+
                   r" instructions?\. how many clock cycles (?:are (?:needed|required)|does it take) (?:to complete (?:all|the) instructions)?",q)
    if m:
        k,n=map(int,m.groups())
        return _pick(c,"pipeline_cycles",f"first completion at cycle {k}, then {n-1} successive completions",
                     k+n-1,lambda s:_scalar(s,r"(?:clock )?cycles?"))

def _bandwidth(q,c):
    m=re.fullmatch(r"(?:a|the) (?:memory )?bus (?:is|has a width of) "+N+
                   r"(?: bits? wide|-bits? wide| bits?) (?:and|, and) (?:performs|supports) "+N+
                   r" transfers per second\. what is (?:its|the) (?:maximum|peak|theoretical) bandwidth in bytes per second",q)
    if m:
        w,n=map(int,m.groups())
        return _pick(c,"bus_throughput",f"{w} bits/transfer × {n} transfers/s / 8 bits/byte",
                     F(w*n,8),lambda s:_scalar(s,r"(?:bytes? per second|bytes?/s|b/s)"))

def _memory(q,c):
    m=re.fullmatch(r"(?:a|the) (?:byte-addressable )?memory (?:has|contains) "+N+
                   r" (?:bytes|byte locations)\. how many (?:address lines|address bits) (?:are (?:required|needed)|does it require) (?:to address (?:all )?(?:the )?(?:bytes|locations))?",q)
    if m:
        n=int(m[1])
        if n>=2:
            return _pick(c,"address_width",f"ceil(log2({n}))={(n-1).bit_length()}",
                         (n-1).bit_length(),lambda s:_scalar(s,r"(?:bits?|address lines?)"))
    m=re.fullmatch(r"(?:a|the) memory (?:chip|device) (?:has|uses) "+N+r" address lines and "+N+
                   r" data lines\. (?:what is|calculate) (?:its|the) memory capacity in bits",q)
    if m:
        a,d=map(int,m.groups())
        if a<=64:
            return _pick(c,"memory_capacity",f"2^{a} addressable words × {d} bits/word",
                         (1<<a)*d,lambda s:_scalar(s,"bits?"))

def _speedup(q,c):
    m=re.fullmatch(r"(?:a|the) program spends "+D+r"% of its (?:execution )?time in (?:a|one) portion "
                   r"(?:that is|which is) (?:sped up|accelerated) by a factor of "+D+
                   r"\. (?:what is|calculate) (?:the )?overall speedup",q)
    if m:
        p,r=F(m[1])/100,F(m[2])
        if 0<=p<=1 and r>0:
            return _pick(c,"amdahl",f"new time relative to original=(1-{p})+{p}/{r}",
                         1/(1-p+p/r),lambda s:_scalar(s,r"(?:x|times)"))

def infer(question,choices):
    if not isinstance(question,str) or len(question)>4096 or not 2<=len(choices)<=26:
        return None
    if any(not isinstance(s,str) or len(s)>256 for s in choices):
        return None
    q=_clean(question); c=tuple(map(_clean,choices))
    try:
        return _cache(q,c) or _timing(q,c) or _bandwidth(q,c) or _memory(q,c) or _speedup(q,c)
    except (ValueError,ArithmeticError,IndexError,KeyError,TypeError):
        return None
