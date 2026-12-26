# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.crystal_lattice_models import find_crystal_lattice_models as lattice
from nanodora.analytical_measurement_models import find_analytical_measurement_models as analytical
from nanodora.genetic_probability_models import find_genetic_probability_models as genetic
from nanodora.molecular_motion_models import find_molecular_motion_models as molecular

class CrystalAnalyticalGeneticMolecularTests(unittest.TestCase):
    def check(self,find,q,chs,expected):
        proof=find(q,chs)
        self.assertEqual(len(proof),1,(q,proof))
        i,*trace=proof[0]
        self.assertEqual(chs[i],expected)
        self.assertEqual(find(q,chs[::-1]),((len(chs)-1-i,*trace),))
        return proof[0]

    def test_lattice_geometry(self):
        q="An ideal monatomic face-centered cubic lattice has lattice parameter = 400 pm and molar mass = 100 g/mol. Calculate the density."
        self.check(lattice,q,("10.38 g/cm^3","2 g/cm^3","100 g/cm^3","1000 kg/m^3"),"10.38 g/cm^3")
        q="For a monatomic hard-sphere body-centered cubic lattice, what is the atomic packing factor?"
        self.check(lattice,q,("0.5","0.6802","0.7405","0.9"),"0.6802")
        q="For an ideal monatomic diamond cubic lattice, what is the coordination number?"
        self.check(lattice,q,("2","4","6","8"),"4")
        q="A monatomic hard-sphere simple cubic lattice has atomic radius = 0.1 nm. Calculate the unit cell edge length."
        self.check(lattice,q,("0.1 nm","0.2 nm","0.4 nm","0.5 nm"),"0.2 nm")
        q="An ideal monatomic diamond cubic lattice has lattice parameter = 0.4 nm. Calculate the nearest-neighbor distance."
        self.check(lattice,q,("0.1 nm","0.1732 nm","0.2 nm","0.4 nm"),"0.1732 nm")

    def test_crystal_diffraction(self):
        q="An ideal monatomic face-centered cubic diffraction model has h = 2, k = 0, l = 0, lattice constant = 400 pm, diffraction order = 1, wavelength = 200 pm. Calculate the bragg angle in degrees."
        self.check(lattice,q,("15°","30°","45°","60°"),"30°")
        q="An ideal monatomic diamond cubic diffraction model has h = 2, k = 0, l = 0. Calculate the squared normalized structure factor."
        self.check(lattice,q,("0","16","32","64"),"0")
        q=q.replace("h = 2, k = 0, l = 0","h = 1, k = 1, l = 1")
        self.check(lattice,q,("0","16","32","64"),"32")
        q="An ideal monatomic body-centered cubic diffraction model with h = 2, k = 2, l = 1, lattice parameter = 0.6 nm. Calculate the interplanar spacing."
        self.check(lattice,q,("0.1 nm","0.2 nm","0.3 nm","0.4 nm"),"0.2 nm")

    def test_chromatography(self):
        q="A two-peak chromatography model with baseline widths has dead time = 1 min, first retention time = 4 min, second retention time = 6 min, first baseline width = 0.4 min, second baseline width = 0.6 min. "
        self.check(analytical,q+"Calculate chromatographic resolution.",("1","2","3","4"),"4")
        self.check(analytical,q+"Calculate selectivity.",("1","1.333","1.667","2"),"1.667")
        self.check(analytical,q+"Calculate first theoretical plate count.",("1000","1500","1600","2000"),"1600")
        q=q.replace("baseline widths","half-height widths").replace("baseline width =","half-height width =")
        self.check(analytical,q+"Calculate chromatographic resolution.",("1","1.5","2.355","4"),"2.355")
        q="An ideal thin-layer chromatography distance model with spot migration distance = 3 cm and solvent front distance = 6 cm. Find the Rf."
        self.check(analytical,q,("0.25","0.5","0.75","1"),"0.5")

    def test_calibration(self):
        q="A linear analytical calibration model with calibration slope = 2 mM^-1, blank signal = 1, observed signal = 7. Calculate analyte concentration."
        self.check(analytical,q,("1 mM","2 mM","3 mM","4 mM"),"3 mM")
        q="A zero-intercept linear standard addition model with equal final volumes has sample aliquot volume = 10 mL, added standard concentration = 0.01 M, added standard volume = 1 mL, unspiked signal = 1 and spiked signal = 2. Calculate original sample concentration."
        self.check(analytical,q,("1 mM","2 mM","3 mM","4 mM"),"1 mM")
        q="A linear calibration signal threshold model with blank standard deviation = 0.1, calibration slope = 2 mM^-1, threshold multiplier = 3. Calculate concentration threshold."
        self.check(analytical,q,("0.05 mM","0.1 mM","0.15 mM","3 mM"),"0.15 mM")

    def test_linkage(self):
        q="A two-locus linked diploid gamete model with haplotypes AB/ab and recombination fraction = 20%. Calculate probability of gamete Ab."
        self.check(genetic,q,("10%","20%","30%","40%"),"10%")
        self.check(genetic,q.replace("AB/ab","Ab/aB"),("10%","20%","30%","40%"),"40%")
        q="A linked two-locus cross model: parent 1 haplotypes AB/ab, recombination fraction 1 = 20%; parent 2 haplotypes ab/ab, recombination fraction 2 = 20%. Calculate the probability of offspring genotype AaBb."
        self.check(genetic,q,("10%","20%","30%","40%"),"40%")
        q="An X-linked recessive inheritance model with mother alleles Aa, father X allele a. Calculate probability that a daughter has genotype aa."
        self.check(genetic,q,("0%","25%","50%","100%"),"50%")
        q=q.replace("daughter has genotype aa","son has genotype A")
        self.check(genetic,q,("0%","25%","50%","100%"),"50%")

    def test_observations_and_trials(self):
        q="A binary observation probability model has prior positive-state probability = 10%, sensitivity = 90%, specificity = 90%. Calculate the positive predictive value."
        self.check(genetic,q,("0.1","0.3","0.5","0.9"),"0.5")
        q="An independent offspring event model has per-offspring event probability = 50%, number of offspring = 3, specified event count = 2. "
        self.check(genetic,q+"Calculate probability of exactly the specified count.",("12.5%","25%","37.5%","50%"),"37.5%")
        self.check(genetic,q+"Calculate probability of at least the specified count.",("12.5%","25%","37.5%","50%"),"50%")
        self.check(genetic,q+"Calculate probability of at most the specified count.",("25%","50%","75%","87.5%"),"87.5%")

    def test_molecular_motion(self):
        q="An isolated diatomic harmonic oscillator model has first atom mass = 12 u, second atom mass = 12 u, force constant = 100 N/m. Calculate the reduced molar mass."
        self.check(molecular,q,("1 g/mol","6 g/mol","12 g/mol","24 g/mol"),"6 g/mol")
        q="An isolated diatomic harmonic oscillator model has vibrational frequency = 1e13 Hz. Calculate the zero-point energy."
        self.check(molecular,q,("3.313e-21 J","6.626e-21 J","1.1e-23 J","1e-19 J"),"3.313e-21 J")
        q="An ideal rigid diatomic rotor model has rotational constant = 2 cm^-1, rotational quantum number = 1. Find the rotational transition wavenumber."
        self.check(molecular,q,("2 cm^-1","4 cm^-1","8 cm^-1","16 cm^-1"),"8 cm^-1")
        q="A harmonic isotopic substitution model at unchanged force constant has original reduced mass = 1e-26 kg and substituted reduced mass = 4e-26 kg. Calculate new to original frequency ratio."
        self.check(molecular,q,(".25",".5","2","4"),".5")

    def test_invalid_and_multiple_matches(self):
        q="An ideal monatomic face-centered cubic diffraction model has h = 1, k = 0, l = 0, lattice constant = 400 pm, diffraction order = 1, wavelength = 200 pm. Calculate the bragg angle in degrees."
        self.assertEqual(lattice(q,("15°","30°","45°","60°")),())
        q=q.replace("h = 1","h = 2")
        self.assertEqual(lattice(q,("30°","30 deg","45°","60°")),())
        self.assertEqual(lattice(q,("3000%","15°","45°","60°")),())
        q="A two-peak chromatography model with baseline widths has dead time = 7 min, first retention time = 4 min and second retention time = 6 min. Calculate selectivity."
        self.assertEqual(analytical(q,("1","2","3","4")),())
        q="A two-locus linked diploid gamete model with haplotypes AB/ab and recombination fraction = 60%. Calculate probability of gamete Ab."
        self.assertEqual(genetic(q,("10%","20%","30%","40%")),())
        q="An ideal rigid diatomic rotor model has rotational constant = 2 cm^-1, rotational quantum number = 0.5. Find the rotational transition wavenumber."
        self.assertEqual(molecular(q,("2 cm^-1","4 cm^-1","8 cm^-1","16 cm^-1")),())

    def test_public_api(self):
        from nanodora import 判断
        fixtures=[
          ("For a monatomic hard-sphere body-centered cubic lattice, what is the atomic packing factor?",["0.5","0.6802","0.7405","0.9"],"0.6802","cubic_body-centered_cubic_pack"),
          ("An ideal thin-layer chromatography distance model has spot migration distance = 3 cm and solvent front distance = 6 cm. Find the Rf.",["0.25","0.5","0.75","1"],"0.5","thin_layer_distance_r"),
          ("A linked two-locus cross model: parent 1 haplotypes AB/ab, recombination fraction 1 = 20%; parent 2 haplotypes ab/ab, recombination fraction 2 = 20%. Calculate the probability of offspring genotype AaBb.",["10%","20%","30%","40%"],"40%","linked_two_locus_offspring_probability"),
          ("An ideal rigid diatomic rotor model has rotational constant = 2 cm^-1, rotational quantum number = 1. Find the rotational transition wavenumber.",["2 cm^-1","4 cm^-1","8 cm^-1","16 cm^-1"],"8 cm^-1","diatomic_rigid_rotor_wavenumber"),
        ]
        for q,ch,target,law in fixtures:
            res=判断({"問い":q,"候補":ch},科学モジュール=True)
            self.assertEqual(res["状態"],"COMMIT",(q,res))
            self.assertEqual(res["採用"]["本文"],target)
            self.assertEqual(res["科学計算根拠"]["law"],law)

if __name__=="__main__":unittest.main()
