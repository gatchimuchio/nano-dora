# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.aryl_connectivity_r5 import find_aryl_connectivity_r5

Q="""Benzene was nitrated, forming product 1.
Product 1 was treated with Cl2 and iron, forming product 2.
Product 2 was hydrogenated, forming product 3.
Product 3 was treated with sodium nitrite and tetrafluoroboric acid, forming product 4.
Product 4 was coupled with methoxybenzene, forming final product 5.
Which constitutional pattern is consistent with the supplied route?"""


class ArylConnectivityTest(unittest.TestCase):
    def test_symmetric_ring_labels_keep_relationships(self):
        c=("3-chloro-4'-methoxybiphenyl","4-chloro-4'-methoxybiphenyl","3'-chloro-2-methoxybiphenyl")
        p,=find_aryl_connectivity_r5(Q,c)
        self.assertEqual(p[:2],(0,"conditional_biaryl_ring_position_tracking"))
        self.assertEqual(find_aryl_connectivity_r5(Q,c[::-1])[0][0],2)
        self.assertFalse(find_aryl_connectivity_r5(Q,c+("3'-chloro-4-methoxybiphenyl",)))

    def test_mapping_and_scope(self):
        c=("3-chloro-4'-methoxybiphenyl","4-chloro-4'-methoxybiphenyl","3'-chloro-2-methoxybiphenyl")
        self.assertFalse(find_aryl_connectivity_r5(Q.replace("Product 4 was","Product 3 was"),c))
        self.assertFalse(find_aryl_connectivity_r5(Q+" How to optimize this procedure?",c))
