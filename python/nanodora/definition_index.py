# SPDX-License-Identifier: Apache-2.0
"""Independent glossary index keyed by complete parsed definitions.

The index stores only source observations, never requests, candidates or
verdicts. The definition graph in the active session still verifies the
original records. If all exact rows cannot fit the search budget, it returns
nothing and ordinary retrieval remains available.
"""
from collections import defaultdict
import re
from .definition_memory import parse_definitions
from .reasoning_memory import unscoped


class 定義資料索引:
    def __init__(self,records):
        self.records=tuple(records)
        self.names=defaultdict(set)
        self.descriptions=defaultdict(set)
        self.aliases=defaultdict(set)
        for i,r in enumerate(self.records):
            # Explicit dictionary rows, rather than all textual sentences.
            if not unscoped(r) or not re.match(r"^[\w][\w '’/()-]{0,125}:\s+",r.内容):
                continue
            definitions=parse_definitions(r.識別子,r.内容)
            for d in definitions:
                self.names[d.term].add(i)
                if d.description.relation=="concept:alias":
                    peer=d.description.fields[0]
                    self.names[peer].add(i)
                    self.aliases[d.term].add(peer)
                    self.aliases[peer].add(d.term)
                else:
                    self.descriptions[d.description].add(i)

    def lookup(self,request,limit):
        if not 1<=limit<=16:
            return ()
        if request.mode=="description":
            names={request.term}
            ids=set()
        elif request.mode=="name":
            ids=set(self.descriptions.get(request.description,()))
            names={name for name,indices in self.names.items() if indices&ids}
            if not ids:
                return ()
        else:
            return ()
        expanded=set(names)
        for name in names:
            expanded.update(self.aliases.get(name,()))
        for name in expanded:
            ids.update(self.names.get(name,()))
        if len(ids)>limit:
            return ()
        return tuple(self.records[i] for i in sorted(ids))


class 定義索引供給器:
    名称="nanoDora独立定義索引"
    def __init__(self,provider,request):
        self.provider,self.request=provider,request
    def 検索(self,query,limit):
        return self.provider.定義検索(self.request,limit)
