# SPDX-License-Identifier: Apache-2.0
"""Process-local bounded cache of compiled specialist grammars.

The regular expression, flags, match methods, and input remain identical
to Python re. Only immutable compiled patterns are cached; question strings,
choice tuples, proof selections, and evaluation results are never cached.
No global re state is modified.
"""
import re as _re
from functools import lru_cache

@lru_cache(maxsize=8192)
def compile(pattern,flags=0):
    return _re.compile(pattern,flags)

def fullmatch(pattern,string,flags=0):
    return compile(pattern,flags).fullmatch(string)

def match(pattern,string,flags=0):
    return compile(pattern,flags).match(string)

def search(pattern,string,flags=0):
    return compile(pattern,flags).search(string)

def findall(pattern,string,flags=0):
    return compile(pattern,flags).findall(string)

def finditer(pattern,string,flags=0):
    return compile(pattern,flags).finditer(string)

def split(pattern,string,maxsplit=0,flags=0):
    return compile(pattern,flags).split(string,maxsplit)

def sub(pattern,repl,string,count=0,flags=0):
    return compile(pattern,flags).sub(repl,string,count)

def subn(pattern,repl,string,count=0,flags=0):
    return compile(pattern,flags).subn(repl,string,count)

def __getattr__(name):
    # Flags, error, escape, and pattern types belong to the standard module.
    return getattr(_re,name)
