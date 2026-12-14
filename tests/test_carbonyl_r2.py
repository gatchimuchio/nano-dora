import unittest
from nanodora.carbonyl_r2 import find_carbonyl_r2


class CarbonylTest(unittest.TestCase):
    def test_substitution_length_and_stage_order(self):
        q=("Choose the enamine sequence and product.\n"
           "(E)-N-methyl-N-(hexan-2-ylidene)ethanaminium + A -> B")
        c=("A = (i) LDA, DME (ii) CH3CH2I (iii) H3O+, B = octan-4-one",
           "A = (i) LDA, DME (ii) CH3CH2I (iii) H3O+, B = octan-2-one",
           "A = (i) LDA (ii) DME, CH3CH2I, H3O+, B = octan-4-one")
        (p,)=find_carbonyl_r2(q,c)
        self.assertEqual(p[:3],(0,"kinetic_azaenolate_alkylation_and_hydrolysis",(8.0,4.0)))
        self.assertEqual(find_carbonyl_r2(q,c[::-1])[0][0],2)

    def test_ring_contraction_changes_methylene_orbits(self):
        q=("Cycloheptanone was treated with bromine, forming product 1.\n"
           "Product 1 was heated with potassium hydroxide, forming product 2.\n"
           "Product 2 was treated with thionyl chloride and pyridine, forming product 3.\n"
           "Product 3 was treated with Lithium tri-tert-butoxyaluminum hydride, forming product 4.\n"
           "How many chemically distinct protons are there on product 4?")
        c=("6","8","10")
        self.assertEqual(find_carbonyl_r2(q,c)[0][:3],(1,"contracted_cyclic_aldehyde_proton_orbits",8.0))
        self.assertEqual(find_carbonyl_r2(q.replace("heptanone","hexanone"),c)[0][0],0)
        self.assertFalse(find_carbonyl_r2(q.replace("Product 3 was treated","Product 2 was treated"),c))
