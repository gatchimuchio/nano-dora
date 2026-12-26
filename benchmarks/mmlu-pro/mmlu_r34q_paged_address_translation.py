# SPDX-License-Identifier: Apache-2.0
"""Split a virtual address into page and offset and apply the observed frame mapping."""
from mmlu_r34q_support import *
def calc(s,a,f):
    s=integer(s,1,2**20);a=integer(a,0,10**12);f=ints(f,0,10**9)
    if s&(s-1):raise ValueError("power of two page size")
    p,o=divmod(a,s)
    if p>=len(f):raise ValueError("unmapped virtual page")
    return p,o,f[p],s*f[p]+o,s.bit_length()-1
MODELS=(model('zero based virtual paging with all pages resident and fixed power of two page size',{'s':scalar('page size bytes'),'a':scalar('virtual byte address'),'f':vec('page to frame vector indexed from zero')},'paged_address_translation','Split a virtual address into page and offset and apply the observed frame mapping.',calc,
(('virtual page index', 'number', False), ('within page byte offset', 'number', False), ('mapped frame index', 'number', False), ('physical byte address', 'number', False), ('page offset bit count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
