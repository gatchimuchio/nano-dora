# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.inheritance_laws import find_inheritance_laws as solve


class InheritanceTest(unittest.TestCase):
    def test_single_locus_and_parental_variation(self):
        q = "For an autosomal Mendelian locus, consider Aa × Aa. What fraction of offspring will have genotype aa?"
        self.assertEqual(solve(q, ("1/2", "25%", "0", "1"))[0][:4], (1, "mendelian_segregation", .25, "probability"))
        self.assertEqual(solve(q.replace("Aa × Aa", "aa × AA"), ("1/2", "25%", "0", "1"))[0][2], 0)
        self.assertEqual(solve(q.replace("genotype aa", "genotype Aa"), ("1/2", "25%", "0", "1"))[0][2], .5)

    def test_textual_cross_detection_preserves_genotype(self):
        q = "A pea plant with genotype Aa is crossed with another pea plant with genotype aa. What is the probability of genotype aa among the offspring?"
        self.assertEqual(solve(q, ("0.25", "1/2", "1", "0"))[0][2], .5)

    def test_independent_two_loci(self):
        q = "In pea plants, loci A and B assort independently. Consider AaBb × AaBb. What proportion of offspring are aaBb?"
        self.assertEqual(solve(q, ("1/8", "1/16", "1/2", "1/4"))[0][:3], (0, "mendelian_independent_assortment", .125))
        for text in (q.replace("loci A and B assort independently", "consider two loci"),
                     q.replace("loci A and B", "loci C and D"),
                     q.replace("aaBb?", "aaCc?"), q.replace("AaBb × AaBb", "AaBb × AaCc")):
            self.assertEqual(solve(text, ("1/8", "1/16", "1/2", "1/4")), ())

    def test_phenotype_requires_dominance_on_requested_locus(self):
        q = "In pea plants A is completely dominant to a. Consider Aa × Aa. What percentage of the offspring will express the dominant phenotype?"
        self.assertEqual(solve(q, ("50%", "25%", "75%", "0"))[0][2], .75)
        self.assertEqual(solve(q.replace("A is completely dominant to a", "B Is Completely Dominant To b"), ("50%", "25%", "75%", "0")), ())
        self.assertEqual(solve(q.replace("A is completely dominant to a", "there is one trait"), ("50%", "25%", "75%", "0")), ())

    def test_equilibrium_uses_named_freq_and_respects_case(self):
        q = "A biallelic population is in Hardy–Weinberg equilibrium. The frequency of allele a is 20%. What is the expected fraction of heterozygotes?"
        c = ("0.04", "0.32", "0.64", "0.20")
        self.assertEqual(solve(q, c)[0][:3], (1, "hardy_weinberg_biallelic_equilibrium", .32))
        self.assertEqual(solve(q.replace("heterozygotes", "genotype aa"), c)[0][2], .04)
        self.assertEqual(solve(q.replace("heterozygotes", "genotype AA"), c)[0][2], .64)
        self.assertEqual(solve(q.replace("heterozygotes", "genotype bb"), c), ())
        self.assertEqual(solve(q.replace("20%.", "20%. The frequency of allele A is 0.6."), c), ())
        self.assertEqual(solve(q.replace("bia", "tria"), c), ())

    def test_equilibrium_recessive_frequency(self):
        q = "A population with alleles A and a is in Hardy-Weinberg equilibrium and has complete dominance. The frequency of the recessive phenotype is 16%. What is the frequency of allele a?"
        self.assertEqual(solve(q, ("40%", "80%", "0.16", "0.48"))[0][2], .4)
        self.assertEqual(solve(q.replace("complete dominance", "uniform age"), ("40%", "80%", "0.16", "0.48")), ())

    def test_duplicate_support_and_irrelevant_context(self):
        q = "For pea plants, consider Aa × Aa. What fraction of offspring are Aa?"
        self.assertEqual(solve(q, ("50%", "0.5", "1/4", "1/8")), ())
        self.assertEqual(solve(q, ("about 50% or 25%", "1/0", "1/4", "1/8")), ())
        self.assertEqual(solve(q.replace("offspring are Aa", "offspring are Aa given that they have red flowers"), ("1/2", "1/4")), ())
        self.assertEqual(solve(q.replace("consider", "compare aa × aa with"), ("1/2", "1/4")), ())
        self.assertEqual(solve("Some fake text contains Aa × Aa. Which proportion is relevant?", ("1/2", "1/4")), ())
