# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.orgchem6 import (find_orgchem6, _cycloadducts, _inventory, _name_graph,
                              _new_rings, _pinacol_products)
from nanodora.organic_inference import _isomorphic


class OrganicExpansion6Test(unittest.TestCase):
    def test_endo_pairing_cuts_both_double_bonds(self):
        q = 'Determine the starting material needed to form 3-methylcyclopent-1-ene by ring closing metathesis.'
        c = ('4-methylhepta-1,6-diene','3-methylhepta-1,5-diene','3-methylhepta-1,6-diene','5-methylhepta-1,6-diene')
        row, = find_orgchem6(q,c)
        self.assertEqual(row[:2],(2,'cyclic_metathesis_graph_constraints'))
        self.assertFalse(find_orgchem6(q.replace('cyclopent','cyclohex'),c))
        g = _name_graph('octa-1,7-diene')
        self.assertTrue(any(_isomorphic(x,_name_graph('cyclohexene')) for x in _new_rings(g)))

    def test_fused_diels_alder_checks_orientation_by_adjacency(self):
        c = ('methyl trideca-2,4,10-trienoate','methyl trideca-2,8,10-trienoate')
        q = ('Identify the starting material required to form methyl 2-ethyl-1,2,4a,5,6,7,8,8a-'
             'octahydronaphthalene-1-carboxylate.')
        self.assertEqual(find_orgchem6(q,c)[0][:2],(1,'fused_ester_cycloaddition_connectivity'))
        self.assertEqual(find_orgchem6(q.replace('2-ethyl-1,2,4a','1-ethyl-1,2,4a').replace(
            'naphthalene-1-carboxylate','naphthalene-2-carboxylate'),c)[0][0],0)
        self.assertFalse(find_orgchem6(q.replace('octahydro','hexahydro'),c))

    def test_cycloaddition_bond_edits_conserve_formula(self):
        g=_name_graph('methyl trideca-2,8,10-trienoate')
        candidates=list(_cycloadducts(g))
        self.assertTrue(candidates)
        self.assertTrue(all(_inventory(c)==_inventory(g) for c in candidates))
        self.assertTrue(all(len(c.edges)==len(g.edges)+2 for c in candidates))

    def test_keto_enol_and_chirality_accept_label_syntax(self):
        q = ('Among the given compounds (butan-2-one & 2,2,4,4-tetramethylpentan-3-one) the compound that '
             'does not show tautomerism A and among pentan-3-ol and pentan-2-ol which one will show optical isomerism B.')
        c = ('A: 2,2,4,4-tetramethylpentan-3-one; B: pentan-3-ol',
             'A = 2,2,4,4-tetramethylpentan-3-one, B = pentan-2-ol')
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertFalse(find_orgchem6(q,(*c,c[1])))

    def test_alpha_constitution_can_reject_invalid_valence_name(self):
        q = 'What is the major product of the reaction between 3,3-dimethylcyclopent-1-enol and chlorine?'
        c = ('3-chloro-3,3-dimethylcyclopentanone','2-chloro-3,3-dimethylcyclopentanone',
             '1,2-dichloro-3,3-dimethylcyclopentan-1-ol')
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertFalse(find_orgchem6(q,(*c,c[1])))
        self.assertFalse(find_orgchem6(q.replace('1-enol','2-en-1-ol'),c))

    def test_isotopic_ring_orbits_have_different_classes(self):
        q='{} is treated with sodium amide in liquid ammonia. How many possible organic products are there?'
        c=('one','two','three','four')
        for name,k in (('1-chlorobenzene',0),('1-chlorobenzene-2-d',2),('1-chlorobenzene-4-d',1)):
            with self.subTest(name=name):
                self.assertEqual(find_orgchem6(q.format(name),c)[0][0],k)
        self.assertFalse(find_orgchem6(q.format('1-iodobenzene-1-d'),c))

    def test_pinacol_validates_the_whole_candidate_assignment(self):
        q = ('Choose the possible assignments in a pinacol rearrangement.\n'
             '2,3-dimethylbutane-2,3-diol + acid ---> A\n'
             'B + acid ---> hexan-2-one')
        c = ('A = 3,3-dimethylbutan-2-one; B = hexane-1,4-diol',
             'A = 3,3-dimethylbutan-2-one; B = hexane-2,3-diol',
             'A = hexan-3-one; B = hexane-2,3-diol')
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertFalse(find_orgchem6('Weapon uses. '+q,c))
        self.assertFalse(find_orgchem6(q,(*c,c[1])))

    def test_ring_expansion_keeps_the_diaryl_groups(self):
        raw='1-(hydroxydi-p-tolylmethyl)cyclobutan-1-ol'
        target='2,2-di-p-tolylcyclopentan-1-one'
        start,product=map(_name_graph,(raw,target))
        self.assertTrue(any(_isomorphic(out,product) for _,out in _pinacol_products(start)))

    def test_large_graph_ports_still_keep_atom_inventory(self):
        g = _name_graph('1,1,2,2-tetrakis(4-methoxyphenyl)ethane-1,2-diol')
        self.assertEqual(_inventory(g),{'C':30,'H':30,'O':6})

    def test_sulfur_bridge_orientation_is_not_choice_position(self):
        q = 'Identify the exo [4+2] cycloadduct. 2,5-diethylthiophene + maleic anhydride.'
        tail = '4,7-diethyl-3a,4,7,7a-tetrahydro-4,7-epithioisobenzofuran-1,3-dione'
        c = ('(3aR,4S,7R,7aS)-'+tail,'(3aR,4R,7S,7aS)-'+tail)
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertEqual(find_orgchem6(q,c[::-1])[0][0],0)
        self.assertFalse(find_orgchem6(q.replace('maleic','succinic'),c))

    def test_bicyclic_inversion_in_smaller_ring(self):
        q = 'What follows when (1S,5R)-1-methyl-6-oxabicyclo[3.1.0]hexane is treated with Me2CuLi?'
        c = ('(1S,2S)-1,2-dimethylcyclopentan-1-ol','(1S,2R)-1,2-dimethylcyclopentan-1-ol')
        self.assertEqual(find_orgchem6(q,c)[0][0],0)
        self.assertEqual(find_orgchem6(q.replace('5R','5S'),c)[0][0],1)

    def test_epoxide_methyl_constitution_is_derived(self):
        q = ('Hepta-1,6-dien-4-one was treated with one equivalent of mCPBA. Separately, methyl lithium '
             'reacts with copper(I) iodide. Name one possible product.')
        c = ('6-hydroxyoct-1-en-4-one','5-hydroxyoct-1-en-4-one')
        self.assertEqual(find_orgchem6(q,c)[0][0],0)
        self.assertFalse(find_orgchem6(q.replace('one equivalent','three equivalents'),c))

    def test_alkylation_carbon_count_follows_stages(self):
        q = ('How many 13C NMR signals does the final compound P show?\n'
             'Butanal + 1,2-ethanedithiol / BF3 ---> L\n'
             'L + n-BuLi ---> M\n'
             'M + 1-bromopropane ---> N\n'
             'N + H2O / HgCl2 ---> O\n'
             'O + PPh3 / 4-bromoheptane / n-BuLi ---> P')
        c = ('two','three','four','five')
        self.assertEqual(find_orgchem6(q,c)[0][0],2)
        self.assertFalse(find_orgchem6(q.replace('O + PPh3','X + PPh3'),c))

    def test_optical_listing_retains_exocyclic_label_and_abstains_unknown(self):
        q = ('How many of the following compounds show optical activity?\n'
             '(3aS,7aR,Z)-8-(bromomethylene)hexahydro-4,7-methanoisobenzofuran-1,3-dione\n'
             '(2R,3S)-butane-2,3-diol\n'
             '(2S)-pentan-2-ol')
        c = ('one','two','three')
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertFalse(find_orgchem6(q.replace('(2S)-pentan-2-ol','unrecognized material'),c))

    def test_aza_cope_connectivity_after_numbering_reversal(self):
        q = 'Select a valid structure. (3R,4S)-3-vinyl-3-azabicyclo[2.2.1]hept-5-ene undergoes Cope rearrangement.'
        c = ('4,4a,7,7a-tetrahydro-1H-cyclopenta[c]pyridine','4,4a,5,7a-tetrahydro-3H-cyclopenta[c]pyridine')
        self.assertEqual(find_orgchem6(q,c)[0][0],0)
        self.assertFalse(find_orgchem6(q.replace('hept-5','hept-6'),c))

    def test_terpene_stereo_changes_when_input_handedness_changes(self):
        q = ('A solution of (S)-(-)-limonene was stirred with Pd/C. After one equivalent of hydrogen the product 2 is isolated. '
             'Product 2 is treated with mCPBA, forming product 4. '
             'Product 4 is treated with potassium ethoxide, forming product 5. '
             'Product 5 is treated with butyric acid and DCC, forming product 7. What is a valid structure?')
        stem='4-isopropyl-2-ethoxy-1-methylcyclohexyl butanoate'
        c=('(1R,2R,4S)-'+stem,'(1R,2S,4S)-'+stem,'(1R,2R,4R)-'+stem)
        self.assertEqual(find_orgchem6(q,c)[0][0],0)
        self.assertEqual(find_orgchem6(q.replace('(S)-','(R)-'),c)[0][0],2)
        self.assertFalse(find_orgchem6(q.replace('Product 4','Product 3'),c))

    def test_cot_cis_and_anti_first_adduct_in_ethyl_variant(self):
        q = ('Cyclooctatetraene is heated with maleic anhydride, forming product 2. '
             '2 was heated with ethanol, forming product 5. '
             '5 was heated with cyclopentadiene, forming final product 6. '
             'Pick the major isomer of product 6.')
        a = ('candidate with ethyl esters. SMILES: CCOC(=O)[C@H]1[C@@H](C=C2)[C@@H]3[C@@H]'
             '([C@@H]4[C@H]3[C@@H]5C=C[C@H]4C5)[C@@H]2[C@H]1C(=O)OCC')
        cis_broken=a.replace('[C@H]1[C@@H]','[C@@H]1[C@@H]')
        bridge_face_broken=a.replace('[C@@H](C=C2)','[C@H](C=C2)').replace('[C@@H]2[C@H]1','[C@H]2[C@H]1')
        c=(cis_broken,a,bridge_face_broken)
        self.assertEqual(find_orgchem6(q,c)[0][0],1)
        self.assertFalse(find_orgchem6(q.replace('ethanol','methanol'),c))
        self.assertFalse(find_orgchem6(q.replace('product 5','product 4'),c))
        mirrored=a.replace('@@','@TEMP').replace('@H','@@H').replace('@TEMP','@')
        self.assertEqual(find_orgchem6(q,(cis_broken,mirrored))[0][0],1)
        self.assertFalse(find_orgchem6(q,(a,mirrored)))


if __name__=='__main__':
    unittest.main()
