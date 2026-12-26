# SPDX-License-Identifier: Apache-2.0
import unittest
from test_mmlu_r30q_first import project,tax,psycho
from test_mmlu_r30q_second import cash
from test_mmlu_r30q_third import geo

class NaturalQuant(unittest.TestCase):
    def check(self,f,q,v,*other):
        c=(v,*other);p=f(q,c)
        self.assertIsNotNone(p,q)
        self.assertEqual(p[0],0)
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*other)))
    def test_multiple_sentences(self):
        self.check(project,"For a PERT activity, the optimistic time is 2. The most likely time is 5. The pessimistic time is 8. What is the expected time?","5","6","4")
        self.check(tax,"A competitive market has elasticity of supply equal to 3. The elasticity of demand is -1. What is the share of the tax borne by consumers?","75%","25%","50%")
        self.check(psycho,"A test has reliability of 0.64. The score standard deviation is 10. What is the standard error of measurement?","6","8","0")
        self.check(cash,"Consider an annual working capital cycle model: average inventory=$100. Average accounts receivable=$200. Average accounts payable=$50; annual credit sales=$3600; annual cost of goods sold=$1800. Days per year is 360. What is the cash conversion cycle?","30 days","20 days","40 days")
        self.check(geo,"A road on a planar slope has vertical rise of 3 m. The horizontal run is 4 m. What is the percent grade?","75%","60%","80%")
    def test_unconsumed_or_invalid(self):
        self.assertIsNone(psycho("A test has reliability of 0.64. It is not reliable. The score standard deviation is 10. What is the standard error of measurement?",("6","8")))
        self.assertIsNone(tax("A competitive market has elasticity of supply=-3. The elasticity of demand is -1. What is the share of tax borne by buyers?",("75%","25%")))
        self.assertIsNone(cash("Annual working capital cycle model: average inventory=$100;average accounts receivable=200 euros;average accounts payable=$50;annual credit sales=$3600;annual cost of goods sold=$1800;days per year=360. Find cash conversion cycle",("30","40")))
if __name__=="__main__":unittest.main()
