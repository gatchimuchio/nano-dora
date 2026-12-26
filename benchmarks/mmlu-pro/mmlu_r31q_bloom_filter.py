# SPDX-License-Identifier: Apache-2.0
"""Bloom filter occupancy under independent uniform hashing."""
from mmlu_r31q_support import *
def bloom(m,n,k):
    integer(m,2,1000000000);integer(n,0,1000000000);integer(k,1,1000)
    # log1p avoids loss of precision when m is large.
    one=-math.expm1(float(n*k)*math.log1p(-1/float(m)))
    return one,one**int(k),float(m)*one
MODELS=(Model(r"ideal bloom filter with independent uniform hash placements and independent bit occupancy approximation",{"m":scalar("number of bits"),"n":scalar("number of inserted elements"),"k":scalar("number of hash functions")},{
q:out("bloom_"+str(i),"Occupancy from probability a bit has never been set; independent-bit approximation for a false positive.",lambda i=i,**k:bloom(**k)[i],kind,approx=True) for i,(q,kind) in enumerate((("expected fraction of bits set","rate"),("approximate false positive probability for a new element","rate"),("expected number of set bits","number")))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
