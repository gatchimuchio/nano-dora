# SPDX-License-Identifier: Apache-2.0
"""Fixture-safe, deterministic partition coverage independent of evaluation data."""
from collections import Counter
import unittest
from run_partitioned import partition,module_key,flatten
def fixture_module(name,n):
    cls=type("SyntheticCase",(unittest.TestCase,),{"__module__":name,"runTest":lambda self:None})
    return unittest.TestSuite(cls() for _ in range(n))
class PartitionTests(unittest.TestCase):
    def test_complete_and_stable(self):
        suite=unittest.TestSuite(fixture_module(x,n) for x,n in (("a",7),("b_integration",3),("c",9),("d",4),("e_proof",6)))
        a,b=partition(suite,3),partition(suite,3)
        self.assertEqual([[id(t) for t in g] for g in a],[[id(t) for t in g] for g in b])
        self.assertEqual(Counter(id(t) for t in flatten(suite)),Counter(id(t) for g in a for t in g))
        for name in {"a","b_integration","c","d","e_proof"}:
            self.assertEqual(sum(any(module_key(t)==name for t in g) for g in a),1)
    def test_limits(self):
        with self.assertRaises(ValueError):partition(unittest.TestSuite(),0)
        self.assertEqual(len(partition(unittest.TestSuite(),2)),2)
if __name__=="__main__":unittest.main()
