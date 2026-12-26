# SPDX-License-Identifier: Apache-2.0
"""Explicit bit-vector arithmetic, error detection and bounded numeral semantics."""
import re
from mmlu_model_support import clean,result
def _bits(v,width=None):
    if not re.fullmatch(r"[01]{1,128}",v) or width is not None and len(v)!=width:raise ValueError("invalid bit vector")
    return int(v,2)
def _out(value,width,choices,tag,trace):
    if not 0<=value<1<<width:return None
    expected=format(value,f"0{width}b")
    hits=[i for i,c in enumerate(choices) if re.fullmatch(r"(?:0b)?"+expected,clean(c))]
    return (hits[0],tag,trace,expected) if len(hits)==1 else None
def infer(question,choices):
    q=clean(question)
    try:
        m=re.fullmatch(r"(?:using |in )?(\d+)[- ]bit two'?s complement(?: representation)?[,:] (?:encode|represent|what is the binary representation of) (-?\d+)",q)
        if m:
            n,x=int(m[1]),int(m[2])
            if not 2<=n<=128 or not -(1<<(n-1))<=x<(1<<(n-1)):return None
            return _out(x%(1<<n),n,choices,"bit_twos_encode","fixed-width modulo two's complement")
        m=re.fullmatch(r"(?:decode|interpret|what is the decimal value of) (?:the )?(?:(\d+)[- ]bit )?two'?s complement(?: bit pattern| binary number)? (?:0b)?([01]{2,128})",q)
        if m:
            v=_bits(m[2]);n=len(m[2]);
            if m[1] and int(m[1])!=n:return None
            x=v-(1<<n) if v&(1<<(n-1)) else v
            return result("bit_twos_decode","unsigned magnitude minus 2^n if sign bit set",x,choices)
        m=re.fullmatch(r"(?:in |using )?(\d+)[- ]bit two'?s complement(?: arithmetic)?[,:] (?:add\s+)?([01]{2,128})\s*(?:\+|and)\s*([01]{2,128})\s*[.;]\s*(?:what is|find|determine)(?: the)? (result(?:ing bit pattern)?|signed overflow(?: flag)?|carry out)",q)
        if m:
            n=int(m[1])
            if not 2<=n<=128:return None
            a,b=_bits(m[2],n),_bits(m[3],n);s=a+b;v=s%(1<<n)
            if m[4].startswith("result"):return _out(v,n,choices,"bit_add","fixed-width sum modulo 2^n")
            flag=int(s>=1<<n) if m[4]=="carry out" else int((a>>(n-1))==(b>>(n-1))!=(v>>(n-1)))
            hits=[i for i,c in enumerate(choices) if clean(c) in (("yes","true","1") if flag else ("no","false","0"))]
            return (hits[0],"bit_add_flags","carry from unsigned sum; signed overflow iff same input sign differs from output sign",str(flag)) if len(hits)==1 else None
        m=re.fullmatch(r"(?:compute|find|what is) (?:the )?(?:bitwise )?(and|or|xor|nand|nor|xnor) of (?:0b)?([01]{1,128}) and (?:0b)?([01]{1,128})",q)
        if m:
            n=len(m[2]);a,b=_bits(m[2]),_bits(m[3],n);mask=(1<<n)-1
            values={"and":a&b,"or":a|b,"xor":a^b,"nand":mask^(a&b),"nor":mask^(a|b),"xnor":mask^(a^b)}
            return _out(values[m[1]],n,choices,"bit_logic","equal-width bitwise operation")
        m=re.fullmatch(r"(?:perform|compute|apply) (?:an? )?(logical left shift|logical right shift|arithmetic right shift|left rotate|right rotate) (?:on|of) (?:0b)?([01]{1,128}) by (\d+) bits?(?: positions?)?",q)
        if m:
            k,n=int(m[3]),len(m[2]);a=_bits(m[2]);mask=(1<<n)-1
            if k>128:return None
            if m[1]=="logical left shift":v=a<<k & mask
            elif m[1]=="logical right shift":v=a>>k
            elif m[1]=="arithmetic right shift":v=(a-(1<<n) if a>>(n-1) else a)>>k & mask
            elif m[1]=="left rotate":k%=n;v=((a<<k)|(a>>(n-k)))&mask
            else:k%=n;v=((a>>k)|(a<<(n-k)))&mask
            return _out(v,n,choices,"bit_transform","fixed-width zero fill, sign fill or circular rotation as requested")
        m=re.fullmatch(r"(?:crc|cyclic redundancy check)(?: model)?:\s*data(?:word| bits)?\s*[:=]\s*([01]{1,128});\s*generator(?: polynomial| bits)?\s*[:=]\s*([01]{2,32})\s*[.;]\s*(?:find|calculate|what is)(?: the)? (crc remainder|transmitted codeword)",q)
        if m:
            msg,g=m[1],m[2]
            if g[0]!="1" or g[-1]!="1":return None
            r=len(g)-1;poly=_bits(g);value=_bits(msg)<<r;remainder=value
            while remainder.bit_length()>=poly.bit_length():remainder^=poly<<(remainder.bit_length()-poly.bit_length())
            return _out(remainder if "remainder" in m[3] else value|remainder,r if "remainder" in m[3] else len(msg)+r,choices,"bit_crc","GF(2) polynomial division of data times x^r; append remainder")
        m=re.fullmatch(r"(?:byte representation|endianness) model:\s*bytes in ascending address order\s*[:=]\s*\[([0-9a-fx, ]+)\];\s*(?:byte order|endianness)\s*[:=]\s*(little|big)[- ]endian\s*[.;]\s*(?:find|calculate|what is) (?:the )?unsigned integer value",q)
        if m:
            xs=[x.strip().removeprefix("0x") for x in m[1].split(",")]
            if not 1<=len(xs)<=8 or any(not re.fullmatch(r"[0-9a-f]{2}",x) for x in xs):return None
            v=int.from_bytes(bytes(int(x,16) for x in xs),m[2]);return result("bit_endian_integer","decode ordered bytes with explicit endianness",v,choices)
        m=re.fullmatch(r"(?:compute|find|what is) (?:the )?(even|odd) parity bit for (?:the )?(?:bit pattern |data bits )?([01]{1,128})",q)
        if m:
            v=(m[2].count("1")+(m[1]=="odd"))%2
            return result("bit_parity","choose added bit for requested parity of total ones",v,choices)
    except (ValueError,OverflowError,IndexError):return None
