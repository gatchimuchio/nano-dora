import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_genetics import infer

class TestGenetics(unittest.TestCase):
    def check(self,q,c,index,rule):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual((p[0],p[1]),(index,"genetics_"+rule))
        rev=infer(q,tuple(reversed(c)))
        self.assertEqual((rev[0],rev[1],rev[3]),(len(c)-1-index,p[1],p[3]))

    def test_segregation(self):
        self.check("Two parents with genotypes Aa and Aa are crossed. What is the probability of offspring having genotype aa?",
                   ("1/2","1/4","3/4"),1,"segregation")
        self.check("In a cross with independent assortment, a cross between AaBb and Aabb. What fraction of the offspring have genotype aabb?",
                   ("1/4","1/8","3/8"),1,"segregation")

    def test_dominance(self):
        self.check("With complete dominance, A is dominant over a. Two parents with genotypes Aa and aa are crossed. What fraction of offspring will show the recessive phenotype?",
                   ("25%","75%","50%"),2,"phenotype")

    def test_equilibrium(self):
        self.check("In a population at Hardy-Weinberg equilibrium, the frequency of the recessive allele is 20%. What is the frequency of heterozygotes?",
                   ("20%","32%","64%"),1,"equilibrium")
        self.check("In a population in Hardy-Weinberg equilibrium, the frequency of homozygous recessive individuals is 9%. What is the expected frequency of the dominant allele?",
                   ("0.7","0.9","0.3"),0,"equilibrium_inverse")

    def test_refusals(self):
        cases=[("Two parents with genotypes AaBb and Aabb are crossed. What fraction of offspring having genotype aabb?",("1/8","1/4")),
               ("Two parents with genotypes Aa and Aa are crossed. What is the probability of offspring having genotype aa?",("1/4","25%")),
               ("In a population at Hardy-Weinberg equilibrium, the frequency of homozygous recessive individuals is 8%. What is the frequency of the dominant allele?",("0.7","0.9")),
               ("Two parents with genotypes Aa and Bb are crossed. What is the probability of offspring having genotype aa?",("0","1/4"))]
        for q,c in cases:self.assertIsNone(infer(q,c))
