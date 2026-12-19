import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_population_genetics import infer

class PopulationGenetics(unittest.TestCase):
    def test_alleles(self):
        q="In a population in Hardy-Weinberg equilibrium, the frequency of the recessive allele is 0.2. What is the frequency of heterozygous individuals?"
        c=("0.32","0.04","0.48")
        p=infer(q,c)
        self.assertEqual(p[:2],(0,"population_genetics_equilibrium"))
        self.assertEqual(infer(q,c[::-1]),(2,*p[1:]))
        self.assertEqual(infer(q.replace("0.2","0.4"),c)[0],2)
        self.assertIsNone(infer(q,c+("32%",)))
        self.assertIsNone(infer(q.replace("Hardy-Weinberg equilibrium","a population"),c))
    def test_genotype(self):
        q="A population is in Hardy-Weinberg equilibrium. The frequency of homozygous recessive individuals is 0.09. Calculate the expected percentage of heterozygous individuals."
        c=("42","9","49")
        self.assertEqual(infer(q,c)[0],0)
        self.assertIsNone(infer(q.replace("0.09","0.10"),c))
        self.assertIsNone(infer(q.replace("heterozygous individuals","dominant phenotype"),c))

    def test_autosomal(self):
        q="An autosomal recessive trait is expressed in 4% of a population. Assuming that the population is in Hardy-Weinberg equilibrium, what percent of the population are carriers but do not express the trait?"
        c=("32%","48%","4%")
        self.assertEqual(infer(q,c)[0],0)
        self.assertEqual(infer(q.replace("4%","16%"),c)[0],1)
        self.assertIsNone(infer(q.replace("autosomal recessive","autosomal dominant"),c))
    def test_xlinked(self):
        q="If an X-linked recessive trait is in Hardy-Weinberg equilibrium and the incidence in males equals 1 in 20, then the expected incidence of affected homozygous females would be _______."
        c=("1 in 100","1 in 400","1 in 900")
        self.assertEqual(infer(q,c)[0],1)
        self.assertEqual(infer(q.replace("1 in 20","1 in 30"),c)[0],2)

