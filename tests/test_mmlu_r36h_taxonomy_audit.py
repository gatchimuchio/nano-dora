# SPDX-License-Identifier: Apache-2.0
"""Independent edge-case regressions for R36 taxonomy identity."""
from pathlib import Path
import sys,unittest
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(PRO))
from mmlu_r36n_taxonomy_lca import infer as lca
from mmlu_r36n_taxonomy_pairs import infer as pair
class TaxonomyIdentityTests(unittest.TestCase):
    def test_ancestor_reflexivity(self):
        q="What is the lowest common ancestor of mineral and siderite?"
        a=("mineral","geological material")
        self.assertEqual(lca(q,a)[0],0)
        self.assertEqual(lca(q,a[::-1])[0],1)
        self.assertIsNone(lca(q,("mineral","mineral")))
        self.assertEqual(lca("What is the lowest common parent class of mineral and siderite?",a)[0],1)
    def test_pair_requires_distinct_identity(self):
        q="Which pair are both members of educational assessment?"
        self.assertIsNone(pair(q,("formative assessment; assessment for learning","unrelated first; unrelated second")))
        a=("formative assessment; assessment for learning","formative assessment; summative assessment")
        self.assertEqual(pair(q,a)[0],1)
        self.assertEqual(pair(q,a[::-1])[0],0)
        self.assertIsNone(pair(q,("formative assessment; summative assessment","formative assessment; summative assessment")))
if __name__=="__main__":unittest.main()
