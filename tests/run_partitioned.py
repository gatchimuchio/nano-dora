# SPDX-License-Identifier: Apache-2.0
"""Partition unittest discovery without dropping test methods or module fixtures.

The input is the ordinary discover() suite. Complete modules stay together;
the union of shard inventories is exactly the discovered multiset. A
deterministic weighted schedule spreads proof-heavy integration modules
across runners. The weights affect placement, never eligibility or results.
"""
from collections import Counter, defaultdict
import argparse
import sys
from pathlib import Path
import unittest

def flatten(suite):
    for node in suite:
        if isinstance(node,unittest.TestSuite):
            yield from flatten(node)
        else:
            yield node

def module_key(test):
    # FunctionTestCase/doctest IDs are not always normal module-qualified
    # method IDs. Grouping by the Python class module still preserves
    # unittest's underlying module fixture boundaries.
    return test.__class__.__module__

def weight(name,tests):
    # Integration modules do repeated independent proof recomputation;
    # test-method count alone severely underestimates these suites.
    overhead=240 if "integration" in name else 30 if "proof" in name else 0
    # A graph representative method may invoke the proof/verify/specialist
    # pipeline for every graph. Use the declared graph inventory rather than
    # treating the complete method as one inexpensive test. This changes only
    # placement; module fixtures, eligibility, and exact multiset are unchanged.
    public=any("public" in t.id().rsplit(".",1)[-1] and "representative" in t.id().rsplit(".",1)[-1] for t in tests)
    if public:
        mod=sys.modules.get(name)
        inventory=vars(mod).get("GRAPHS",()) if mod is not None else ()
        n=len(inventory) if isinstance(inventory,(tuple,list)) else 0
        overhead=max(overhead,4*n,80)
    return len(tests)+overhead

def partition(suite,shards):
    if not 1<=shards<=32:raise ValueError("invalid shard count")
    tests=list(flatten(suite))
    modules=defaultdict(list)
    for test in tests:modules[module_key(test)].append(test)
    assignment={};loads=[0]*shards
    for name,group in sorted(modules.items(),key=lambda x:(-weight(*x),x[0])):
        k=min(range(shards),key=lambda i:(loads[i],i))
        assignment[name]=k;loads[k]+=weight(name,group)
    result=[[] for _ in range(shards)]
    # Restore original discovery order within each shard.
    for test in tests:result[assignment[module_key(test)]].append(test)
    expected=Counter(id(t) for t in tests)
    actual=Counter(id(t) for group in result for t in group)
    if expected!=actual:raise RuntimeError("test partition coverage invariant violated")
    if any(len({i for i,group in enumerate(result) if any(module_key(t)==name for t in group)})!=1 for name in modules):
        raise RuntimeError("module fixture split")
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--shards",type=int,default=8)
    p.add_argument("--shard",type=int)
    p.add_argument("--inventory",action="store_true")
    args=p.parse_args()
    if args.shard is not None and not 0<=args.shard<args.shards:p.error("shard outside range")
    directory=str(Path(__file__).resolve().parent)
    sys.path.insert(0,str(Path(directory).parent))
    suite=unittest.TestLoader().discover(directory)
    groups=partition(suite,args.shards)
    print("Complete discovery:",sum(map(len,groups)),"tests; shard counts:",[len(g) for g in groups],flush=True)
    if args.inventory:return
    if args.shard is None:p.error("specify --shard or --inventory")
    group=groups[args.shard]
    if not group:raise SystemExit("empty shard")
    print("Shard",args.shard,"modules:",len({module_key(t) for t in group}),flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(group))
    # unittest may skip an entire class/module fixture; preserve native
    # skip semantics but reject silent loss of selected test methods.
    if result.testsRun!=len(group) and result.wasSuccessful() and not result.skipped:raise SystemExit("unexpected test count")
    raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__=="__main__":main()
