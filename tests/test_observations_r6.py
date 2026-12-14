# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest
from nanodora.observations_r6 import find_observations_r6 as solve


class ObservationsTest(unittest.TestCase):
    labels=("CSR", "SHM", "V(D)J rearrangement", "complement activation")
    def check_order(self,q,target):
        for choices in permutations(self.labels):
            self.assertEqual(choices[solve(q,choices)[0][0]],target)

    def test_compartment_and_region(self):
        self.check_order("Proliferating germinal center cells show point mutations in the V-region. What mechanism is this?", "SHM")
        self.check_order("Activated B cells change the heavy-chain constant region. What process occurs?", "CSR")
        self.check_order("In bone marrow, variable region assembly involves joining multiple segments. Which process occurs?", "V(D)J rearrangement")

    def test_need_sufficient_context(self):
        q="Proliferating cells show point mutations in the V-region. Which process occurs?"
        self.assertFalse(solve(q,self.labels))
        self.assertFalse(solve("Germinal center. "+q.replace("occurs", "is not seen"), self.labels))
        self.assertFalse(solve("Germinal center. "+q, self.labels+("Somatic hypermutation",)))

    def test_direct_definition(self):
        q="Which of these definitions is false?"
        c=("An active peptidase cleaves peptides.", "An active lipase prevents degradation of triglycerides.")
        self.assertEqual(solve(q,c)[0][0],1)
        self.assertFalse(solve(q,c+c))
        self.assertFalse(solve(q.replace("false","true"),c))
        self.assertFalse(solve(q,(c[0], "An active lipase indirectly prevents degradation of triglycerides.")))
        self.assertFalse(solve(q,(c[0], "An active nuclease prevents degradation of proteins.")))
