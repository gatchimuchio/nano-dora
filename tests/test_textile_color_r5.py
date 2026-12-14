# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.textile_color_r5 import find_textile_color_r5


class TextileColorTest(unittest.TestCase):
    def test_palette_changes_when_apparent_color_changes(self):
        q="A textile dye gives observed colour at 523 nm. What color is absorbed by the dye?"
        c=("Red","Yellow","Violet","Blue")
        (p,)=find_textile_color_r5(q,c)
        self.assertEqual(p[:4],(0,"textile_subtractive_color_conditional_opponent",523.0,"nm"))
        self.assertEqual(find_textile_color_r5(q,c[::-1])[0][0],3)
        self.assertEqual(find_textile_color_r5(q.replace("523","581"),c)[0][0],2)

    def test_numeric_and_distinct_photophysics(self):
        q="A fabric dye appears to emit light with energy of 2.38 eV. What color is absorbed?"
        c=("Red","Blue","Yellow")
        self.assertEqual(find_textile_color_r5(q,c)[0][0],0)
        self.assertFalse(find_textile_color_r5(q+" The signal is fluorescence.",c))
        self.assertFalse(find_textile_color_r5(q.replace("fabric dye","excited atom"),c))
