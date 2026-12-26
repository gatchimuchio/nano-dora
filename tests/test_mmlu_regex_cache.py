# SPDX-License-Identifier: Apache-2.0
"""Compiled grammar caching must preserve standard regular-expression semantics."""
import re,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_regex_cache as cached
class RegexCacheTests(unittest.TestCase):
    def test_match_operations_and_flags(self):
        for pattern,text,flags in ((r"([a-z]+)(\d+)","Abc34",re.I),(r"([a-z]+)(\d+)","x Abc34 z",0),(b"(ab)([0-9]+)",b"ab12",0),(r"(?P<n>\d+)","1 32 4",0)):
            for name in ("match","fullmatch","search"):
                a=getattr(re,name)(pattern,text,flags);b=getattr(cached,name)(pattern,text,flags)
                self.assertEqual(None if a is None else (a.span(),a.groups(),a.groupdict()),None if b is None else (b.span(),b.groups(),b.groupdict()))
            self.assertEqual(re.findall(pattern,text,flags),cached.findall(pattern,text,flags))
            self.assertEqual([m.span() for m in re.finditer(pattern,text,flags)],[m.span() for m in cached.finditer(pattern,text,flags)])
            self.assertEqual(re.split(pattern,text,1,flags),cached.split(pattern,text,1,flags))
    def test_compiled_flags_replacement_and_invalid(self):
        p=re.compile(r"\d+")
        self.assertEqual(cached.sub(p,lambda m:str(int(m[0])+1),"a1 b2",1),"a2 b2")
        self.assertEqual(cached.subn(p,"X","a1 b2"),re.subn(p,"X","a1 b2"))
        with self.assertRaises(ValueError):cached.fullmatch(p,"1",re.I)
        with self.assertRaises(re.error):cached.compile("[")
        self.assertIs(cached.compile("p"),cached.compile("p"))
        self.assertEqual(cached.compile.cache_info().maxsize,8192)
if __name__=="__main__":unittest.main()
