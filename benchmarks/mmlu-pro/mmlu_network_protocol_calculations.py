# SPDX-License-Identifier: Apache-2.0
"""Unit-consistent network timing and IPv4 subnet address calculations."""
import re,ipaddress
from fractions import Fraction as F
from mmlu_extended_model_support import *
RATE={"bps":1,"kbps":1000,"mbps":1000**2,"gbps":1000**3}
TIME={"s":F(1),"sec":F(1),"seconds":F(1),"ms":F(1,1000),"milliseconds":F(1,1000),"us":F(1,10**6),"microseconds":F(1,10**6)}
SIZE={"bit":1,"bits":1,"bytes":8,"byte":8,"kb":8000,"mb":8*1000**2,"gb":8*1000**3,"kib":8*1024,"mib":8*1024**2}
ADDR=r"\d{1,3}(?:\.\d{1,3}){3}"
def infer(question,choices):
    if re.search(r"\b(?:[kKmMgG]?Bps)\b",question):return None
    q=clean(question)
    # Case in physical quantities carries meaning; only explicit byte or bit names,
    # and standardized lower-case bit-rate units are recognized.
    try:
        if m:=re.fullmatch(rf"(?:ipv4 (?:subnet|network)\s*:\s*|given (?:the )?ipv4 address )({ADDR}/\d{{1,2}})\s*[.;]\s*{ASK}(network address|broadcast address|subnet mask|total addresses|usable host addresses under traditional network and broadcast reservation|first usable host|last usable host)",q):
            net=ipaddress.IPv4Interface(m[1]).network;t=m[2]
            trace="apply CIDR prefix mask and complement to the 32-bit IPv4 address"
            if t=="total addresses":return result("network_ipv4_count",trace,net.num_addresses,choices)
            if "usable host addresses" in t:
                if net.prefixlen>30:return None
                return result("network_ipv4_count",trace,net.num_addresses-2,choices)
            if t=="network address":v=net.network_address
            elif t=="broadcast address":v=net.broadcast_address
            elif t=="subnet mask":v=net.netmask
            elif net.prefixlen>30:return None
            elif t=="first usable host":v=net.network_address+1
            else:v=net.broadcast_address-1
            return unique("network_ipv4_address",trace,str(v),choices,lambda x:str(ipaddress.IPv4Address(x)))
        if m:=re.fullmatch(rf"(?:a |an |the )?(?:link|network link) (?:has|with) (?:a )?(?:rate|capacity|bandwidth) (?:of )?({NUM})\s*(bps|kbps|mbps|gbps) (?:and|, and|,) (?:an? )?(?:round-trip time|rtt) (?:of )?({NUM})\s*(s|sec|seconds|ms|milliseconds|us|microseconds)\s*[.;]\s*{ASK}bandwidth-delay product in (bits|bytes)",q):
            rate=number(m[1])*RATE[m[2]];t=number(m[3])*TIME[m[4]]
            if rate<=0 or t<0:return None
            v=rate*t/(8 if m[5]=="bytes" else 1)
            return result("network_bdp","link bit rate multiplied by round-trip time in seconds",v,choices,units=(m[5],))
        if m:=re.fullmatch(rf"(?:a |the )?packet (?:of size |of |with length )({NUM})\s*(bits|bytes) (?:is )?(?:transmitted|sent) (?:over|on) (?:a |an |the )?(?:link|channel) (?:at|with rate|with a rate of)\s*({NUM})\s*(bps|kbps|mbps|gbps)\s*[.;]\s*{ASK}(?:serialization|transmission) delay in (s|sec|seconds|ms|milliseconds|us|microseconds)",q):
            l=number(m[1])*SIZE[m[2]];r=number(m[3])*RATE[m[4]]
            if l<=0 or r<=0:return None
            return result("network_serialization","divide packet length in bits by bit rate, then convert to requested time unit",l/r/TIME[m[5]],choices,units=(m[5],),approximate=True)
        if m:=re.fullmatch(rf"store-and-forward network model:\s*packet length\s*=\s*({NUM})\s*(bits|bytes)\s*;\s*link bit rates in bps\s*=\s*({V})\s*;\s*propagation delays in seconds\s*=\s*({V})\s*;\s*no queuing or processing delays\s*[.;]\s*{ASK}end-to-end delay in (s|seconds|ms|milliseconds|us|microseconds)",q):
            l=number(m[1])*SIZE[m[2]];r,t=seq(m[3]),seq(m[4])
            if len(r)!=len(t) or min(r)<=0 or min(t)<0 or l<=0:return None
            return result("network_store_forward","sum full serialization delays and propagation delays on all links",sum(l/x+y for x,y in zip(r,t))/TIME[m[5]],choices,units=(m[5],),approximate=True)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError):return None
