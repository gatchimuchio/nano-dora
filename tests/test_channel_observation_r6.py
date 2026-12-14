# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest
from nanodora.channel_observation_r6 import find_channel_observation_r6 as choose


class ChannelTest(unittest.TestCase):
    ask = ("An early embryo has undifferentiated cells. The marker is GFP under a lineage-specific promoter. "
           "Which observation is earliest?")
    labels=("Nuclear localization of the red signal","Membrane localization of the green signal",
            "Red signal colocalizes with the green signal")

    def test_symmetry(self):
        for options in permutations(self.labels):
            for name,goal in (("GFP",self.labels[0]),("mCherry",self.labels[1])):
                proof, = choose(self.ask.replace("GFP",name),options)
                self.assertEqual(options[proof[0]],goal)

    def test_tie_and_stage(self):
        self.assertFalse(choose(self.ask,self.labels+("No green fluorescence",)))
        self.assertFalse(choose(self.ask.replace("undifferentiated","mature"),self.labels))
        self.assertFalse(choose(self.ask.replace("earliest","latest"),self.labels))

    def test_unrelated_negative_is_not_supported(self):
        self.assertFalse(choose(self.ask,("No red signal",)+self.labels[1:]))
        proof, = choose(self.ask,("No green signal",)+self.labels[1:])
        self.assertEqual(proof[0],0)
