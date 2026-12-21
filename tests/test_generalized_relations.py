# SPDX-License-Identifier: Apache-2.0
"""Synthetic parameter and order changes, without dataset items or gold labels."""
import math
import unittest
from nanodora.stellar_relations import find_stellar_relations, value
from nanodora.quantum_linear import find_quantum_linear, pure_ket_coefficients, separable, bloch
from nanodora.physics_relations import find_physics_relations
from nanodora.equilibrium_relations import find_equilibrium_relations, acid_ph
from nanodora import 判断

class GeneralRelations(unittest.TestCase):
    def check(self,fn,q,c,i,law):
        r=fn(q,tuple(c));self.assertEqual(len(r),1,r);self.assertEqual(r[0][:2],(i,law))
        self.assertEqual(fn(q,tuple(reversed(c))),((len(c)-1-i,*r[0][1:]),))
        return r[0]

    def test_inclinations_vary_intervals(self):
        q='In an isotropic distribution of stellar inclinations, what is the ratio of stars at 60 to 90 degrees to stars at 0 to 60 degrees?'
        self.check(find_stellar_relations,q,['3','1','0.1'],1,'isotropic_orientation_solid_angle')
        self.assertEqual(find_stellar_relations(q.replace('isotropic','anisotropic'),('3','1','0.1')),())
        self.assertEqual(find_stellar_relations(q,('1','1.0','4')),())

    def test_stellar_flux_changed_distance(self):
        q='The parallax of a star is 5 mas. By what factor will its flux change if placed at a distance of 50 parsecs?'
        self.check(find_stellar_relations,q,['4','16','80'],1,'parallax_inverse_square_flux')
        self.assertEqual(find_stellar_relations(q.replace('50 parsecs','0 parsecs'),('4','16','80')),())

    def test_quantum_schmidt_rank(self):
        self.assertTrue(separable(pure_ket_coefficients('(|00> + 3|01> + 2|10> + 6|11>)')))
        self.assertFalse(separable(pure_ket_coefficients('(|00> + 3|01> + 2|10> - 6|11>)')))
        self.assertTrue(bloch((.5+0j,0j,0j,.5+0j))[0]);self.assertFalse(bloch((.5+0j,1j,-1j,.5+0j))[0])

    def test_orbital_recurrence(self):
        q='Three planets have orbital periods of 12, 15, and 18 days. What is the periodicity of a triple transit?'
        self.check(find_physics_relations,q,['60 days','180 days','360 days'],1,'commensurate_orbital_period_recurrence')

    def test_bound_position_quantile(self):
        q='A particle in V(x) = -α δ(x) (Dirac delta function) is bound. Find x0 such that the probability of |x|< x0 is equal to 3/4.'
        self.check(find_physics_relations,q,['ln(4) [ℏ^2/2mα]','ln(2) [ℏ^2/2mα]','ln(4) [ℏ^2/mα^2]'],0,'attractive_delta_bound_position_quantile')

    def test_water_autoionization(self):
        self.assertAlmostEqual(acid_ph(0.,1e-9),7,places=10)
        self.assertAlmostEqual(acid_ph(1e-8,1e-2),6.978294,places=5)
        q='Calculate the pH of an aqueous solution containing 1e-8 M monoprotic weak acid at 25 °C, Ka = 1e-2.'
        self.check(find_equilibrium_relations,q,['6.98','7.1','3'],0,'weak_acid_water_charge_balance')

    def test_cassie_area(self):
        q='A smooth coating has contact angles 90° and 60° for water and oil respectively. On the rough surface water and oil are in contact with 50% coating and 50% air.'
        self.check(find_equilibrium_relations,q,['Water = 120°, Oil = 104°','Water = 120°, Oil = 120°','Water = 90°, Oil = 60°'],0,'cassie_baxter_composite_contact_angles')
        self.assertEqual(find_equilibrium_relations(q.replace('50% air','40% air'),('Water = 120°, Oil = 104°',)),())

    def test_mutation_selection_model(self):
        q='In a hypothetical population a deleterious recessive allele has no back mutation. What is fitness of the two unaffected genotypes and equilibrium frequency of the favored allele given selection coefficient (s) of 0.2 and mutation rate of 0.002?'
        self.check(find_equilibrium_relations,q,['1, 0.5, 0.9','1, 1, 0.9','1, 1, 0.1'],1,'recessive_mutation_selection_balance')

    def test_eddington_scaling_changed(self):
        q='Quasar A with a bolometric flux of 10^-22 W/m^2 is observed at a redshift of z=0.04. Quasar B with bolometric flux of 10^-22 W/m^2 is observed at redshift of z=0.02. Assume their central black hole accretion is Eddington limited. Find the ratio of the mass of their central black hole, MA/MB?'
        self.check(find_stellar_relations,q,['2','4','1'],1,'low_redshift_eddington_mass_ratio')

    def test_magnitude_flux_sum(self):
        q='Which system is brightest in V magnitude? Assume no extinction.'
        choices=['A star with an apparent V magnitude of 8 mag at a distance of 25 parsecs.', 'A two-star system with individual apparent magnitudes of Vmag_1 = 8 and Vmag_2 = 8 mag, both at distances of 50 parsecs.', 'A star with an absolute magnitude of Vmag = 8 mag at a distance of 10 parsecs.']
        self.check(find_stellar_relations,q,choices,1,'stellar_magnitude_flux_addition')

    def test_operator_order_is_mathematical_not_answer_key(self):
        from nanodora.quantum_linear import oscillator_expectation
        q=r'For a quantum harmonic oscillator, \psi(x) = 1/sqrt(2) \phi_0(x)+1/sqrt(2) \phi_2(x). Calculate the value of (a a^{\dagger} + 1/2)\hbar \omega.'
        self.check(oscillator_expectation,q,[r'E= (3/2)\hbar \omega',r'E= (5/2)\hbar \omega',r'E= (7/2)\hbar \omega'],1,'oscillator_number_operator_expectation')
        self.check(oscillator_expectation,q.replace(r'a a^{\dagger}',r'a^{\dagger} a'),[r'E= (3/2)\hbar \omega',r'E= (5/2)\hbar \omega',r'E= (7/2)\hbar \omega'],0,'oscillator_number_operator_expectation')

    def test_symmetric_exchange_general_n(self):
        q='Consider a system of 2 spin 1/2 particles with Hamiltonian H=A*(S1*S2). The state psi=1/sqrt(2)*(up1*down2+down1*up2). Is this an eigenstate?'
        self.check(find_quantum_linear,q,['It is an eigenstate, eigenvalue 1/4*A*hbar^2', 'It is an eigenstate, eigenvalue 3/4*A*hbar^2'],0,'symmetric_spin_complete_exchange_spectrum')

    def test_numeric_expression_rejects_code_and_extremes(self):
        for s in ('__import__("os")','9**999999','(1,2)','1/0'):
            with self.assertRaises((ValueError,ArithmeticError,SyntaxError)):value(s)

    def test_public_api_same_input_order(self):
        q='Three planets have orbital periods of 12, 15, and 18 days. What is the periodicity of a triple transit?'
        r=判断({'問い':q,'候補':['60 days','180 days','360 days']},科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(r['採用']['本文'],'180 days');self.assertEqual(r['科学計算根拠']['law'],'commensurate_orbital_period_recurrence')

if __name__=='__main__':unittest.main()
