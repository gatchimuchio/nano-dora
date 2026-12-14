# SPDX-License-Identifier: Apache-2.0

import math
import unittest

from nanodora.quantumastro6 import find_quantumastro6


class QuantumAstro6Tests(unittest.TestCase):
    def matched(self, q, choices, i, law):
        proof = find_quantumastro6(q, choices)
        self.assertEqual(len(proof),1,proof)
        self.assertEqual(proof[0][:2],(i,law))
        reversed_proof = find_quantumastro6(q, tuple(reversed(choices)))
        self.assertEqual(reversed_proof[0][0],len(choices)-i-1)
        self.assertEqual(proof[0][1:],reversed_proof[0][1:])
        self.assertTrue(proof[0][-1])
        return proof[0][2]

    def test_earthlike_mass_density(self):
        q=("Which exoplanet has the highest density?\na) A planet with the same composition as Earth but 2 times more massive."
           "\nb) A planet with a density of 5.8 g/cm^3.\nc) An Earth-mass and Earth-radius planet.")
        self.matched(q,("b","a","c"),1,"rocky_same_composition_density_ranking")
        self.matched(q.replace("highest", "lowest"),("b","a","c"),2,"rocky_same_composition_density_ranking")

    def test_kepler_transit_uses_both_comparisons(self):
        q=("For circular orbits which has the highest probability of transiting? Both stars have the same radii. "
           "The orbital period of Planet_A is four times shorter than that of Planet_B. "
           "The star hosting Planet_A has a mass that is twice that of the host star of Planet_B.")
        c=("Planet_A has 2 times higher probability.","Planet_A has 1.75 times higher probability.",
           "Planet_B has 2 times higher probability.","Planet_B has 1.75 times higher probability.")
        self.assertEqual(self.matched(q,c,0,"circular_transit_probability_kepler_ratio"),2.)
        self.matched(q.replace("shorter", "longer"),("Planet_B has 3.17 times higher probability.",*c),0,
                     "circular_transit_probability_kepler_ratio")
        self.assertEqual(find_quantumastro6(q.replace("same radii", "different radii"),c),())

    def test_boosted_lifetime_tail(self):
        q=(r"A particle decays in a Bubble Chamber with a proper lifetime of 5*10^-15 s. "
           "The energy is 10 GeV and its mass is 2 GeV. What resolution is needed to observe at least 50% of the decays?")
        d=299792458*5e-15*math.sqrt(24)*math.log(2)
        c=(f"{d:.8g} m",f"{d/10:.8g} m",f"{d*10:.8g} m")
        self.matched(q,c,0,"boosted_decay_detectable_tail_distance")
        self.matched(q.replace("50%", "25%"),(f"{2*d:.8g} m",*c),0,"boosted_decay_detectable_tail_distance")

    def test_dipole_connector_preserves_route(self):
        q=(r"The hydrogen atom in state |4,0,0\rangle decays to |2,0,0\rangle via two electric dipole transitions. "
           r"Find the route and probability.")
        c=(r"|4,0,0\rangle\rightarrow|3,1,-1\rangle\rightarrow|2,0,0\rangle and \frac{2}{3}",
           r"|4,0,0\rangle\rightarrow|3,1,1\rangle\rightarrow|2,0,0\rangle and \frac{1}{3}")
        self.matched(q,c,1,"hydrogen_electric_dipole_cascade")
        self.assertEqual(find_quantumastro6(q,(c[0].replace("{2}","{1}"),c[1])),())

    def test_rotor_labeled_choices_and_explicit_transition_scope(self):
        base=("A diatomic molecule in its ground state has both rotation and vibration. The mass of atom K = 12 amu; "
              "mass of atom L = 3 amu. The bond length is 60 pm; the vibrational angular frequency is 1*10^14 rad/s. ")
        hbar=1.054571817e-34
        inertia=(12*3/(12+3))*1.66053906660e-27*(60e-12)**2
        rot=hbar**2/inertia/299792458
        vib=hbar*1e14/299792458
        c=(f"p = {rot:.9g} N*s",f"p = {vib+rot:.9g} N*s",f"p = {vib:.9g} N*s")
        self.matched(base+"What momentum does a photon need to access the lowest excitation?",c,0,
                     "rotational_vibrational_photon_momentum")
        self.matched(base+"What momentum does a photon need for the lowest rovibrational transition?",c,1,
                     "explicit_rovibrational_photon_momentum")
        self.matched(base+"What momentum does a photon need for a purely rotational transition?",c,0,
                     "explicit_rotation_photon_momentum")
        self.assertEqual(find_quantumastro6(base+"Pure rotational transitions are forbidden. "
            "What momentum does a photon need for a purely rotational transition?",c),())

    def test_zeeman_scale(self):
        q=(r"Compare the paramagnetic coupling to transition energy of a 0.5 µm wavelength, B=0.5 T, "
           r"and orbital magnetic quantum number m=2.")
        c=(r"H \gg\Delta E",r"H \ll\Delta E",r"H = \Delta E")
        self.matched(q,c,1,"orbital_zeeman_to_photon_energy_scale")
        self.matched(q.replace("0.5 T","100000000 T"),c,0,"orbital_zeeman_to_photon_energy_scale")

    def test_conditional_rovibrational_candidate_records_lower_line(self):
        q=("A diatomic molecule in its ground state follows a rotation-vibration model. "
           "The mass of atom K = 12 amu; mass of atom L = 3 amu. The bond length = 250 pm; "
           "The vibrational angular frequency = 6*10^14 rad/s. "
           "What momentum does a photon need to reach the next state with lowest possible energy?")
        h=1.054571817e-34
        I=(12*3/15)*1.66053906660e-27*(250e-12)**2
        pure=h*h/I/299792458
        branch=h*6e14/299792458+pure
        c=(f"p = {branch:.10g} N*s",f"p = {2*branch:.10g} N*s",f"p = {3*branch:.10g} N*s")
        self.matched(q,c,0,"listed_rovibrational_photon_momentum")
        self.assertTrue(any("unconditional" in x for x in find_quantumastro6(q,c)[0][-1]))
        self.assertEqual(find_quantumastro6(q,(c[0],c[1],f"p = {pure:.10g} N*s"))[0][0],2)

    def test_partial_wave_only_unique_rejection(self):
        q=("Two nucleons in a 1S0 state emit a spinless particle of intrinsic parity -1. "
           "Final NN state has T(NN) = 0, and T(NN) = S(NN) + L(NN) + 1 (mod 2). "
           "Which of these partial waves is not permitted by angular momentum and parity?")
        c=("1S0 -> 3P0 + s","1S0 -> 3G5 + h","1S0 -> 3D2 + d")
        # 'd' emission also fails parity, so the solver does not pick arbitrarily.
        self.assertEqual(find_quantumastro6(q,c),())
        self.matched(q,(c[0],c[1],"1S0 -> 3D3 + f"),0,"partial_wave_angular_momentum_parity_pauli")

    def test_formal_partial_waves_state_nonphysical_spin_separately(self):
        q=("Two nucleons in a 1S0 state emit a spinless particle of intrinsic parity -1. "
           "Final NN state has T(NN) = 0, and T(NN) = S(NN) + L(NN) + 1 (mod 2). "
           "Which of these partial waves is not permitted by angular momentum and parity?")
        c=("1S0 -> 3P0 + s","1S0 -> 7G5 + h","1S0 -> 3D3 + f")
        self.assertEqual(find_quantumastro6(q,c),())
        formal_q=q+" Use only the stated rules for the formal term symbols."
        self.matched(formal_q,c,0,"formal_partial_wave_conservation_and_pauli")
        self.assertIn("not physically realizable",find_quantumastro6(formal_q,c)[0][-1][-1])

    def test_yukawa_threshold_changes_with_mass(self):
        q=r"For a boson Y the coupling is Y\bar{\psi}{f}\psi_f. The mass of the boson Y is 0.02 GeV. What are the kinematically allowed decays at tree level?"
        c=(r"Y\rightarrow u\bar{u},d\bar{d},e^{+}e^{-}",r"Y\rightarrow u\bar{u},e^{+}e^{-}",r"Y\rightarrow e^{+}e^{-}")
        self.matched(q,c,0,"diagonal_yukawa_tree_pair_threshold")
        self.matched(q.replace("0.02 GeV","0.006 GeV"),c,1,"diagonal_yukawa_tree_pair_threshold")

    def test_hydrogen_line_shift_and_cold_dominance(self):
        q="At 1.0 Gpc in radial comoving distance, a photon absorption line of 4.74 μeV is identified. What does the corresponding line trace in the Milky Way?"
        c=("Warm molecular interstellar medium", "Cold atomic interstellar medium", "Warm atomic interstellar medium")
        self.matched(q,c,1,"redshifted_neutral_hydrogen_cold_absorption")
        self.assertEqual(find_quantumastro6(q.replace("4.74", "17"),c),())

    def test_altitude_distance_and_observed_magnitude(self):
        q=("Which stars could be detected with both the ESPRESSO spectrograph at Paranal and the HIRES spectrograph at Keck? "
           "ESPRESSO detects stars brighter than 16 mag; HIRES detects stars brighter than 14 mag.\n"
           "Star1 - DEC = 20 deg, absolute V magnitude of 14 mag at 5 pc.\n"
           "Star2 - DEC = -16 deg, apparent V magnitude of 13 mag, E(B-V) = 2 mag.\n"
           "Star3 - DEC = -75 deg, absolute V magnitude of 10 mag at 10 pc.\n"
           "Star4 - DEC = 0 deg, absolute V magnitude of 13 mag at 10 pc, E(B-V) = 0.5 mag.")
        c=("Star1 and Star2", "Star1 and Star3", "Star1 and Star4")
        self.matched(q,c,0,"geometric_observability_distance_extinction")
        self.assertEqual(find_quantumastro6(q.replace("apparent V magnitude of 13","apparent V magnitude of 17"),c),())

    def test_solar_band_order_and_stopped_branch(self):
        q=("The Sun's pp-III branch stopped. Approximate the ratio of the neutrino flux in 650-780 keV (band 1) "
           "and 820-880 keV (band 2).")
        self.matched(q,("100","0.01","1"),1,"standard_solar_neutrino_band_integrals")
        self.matched(q.replace("(band 1)","(band 2)",1).replace("880 keV (band 2)","880 keV (band 1)"),
                     ("100","0.01","1"),0,"standard_solar_neutrino_band_integrals")

    def test_impulse_conditions_not_list_positions(self):
        q=("For the impulse approximation involving free nucleons, which assumptions jointly imply it?\n"
           "1. Quarks are non-relativistic.\n2. The probe interacts with one nucleon.\n"
           "3. There are no binding forces.\n4. The nucleus is transparent apart from the active constituent.")
        self.matched(q,("1,2,3","2,3,4","1,2,4"),1,"one_body_plane_wave_impulse_assumptions")

    def test_ion_energy_general_formula(self):
        q="An accelerator provides energy such that the speed of a test ion is 0.60 c. The rest energy is 8 GeV. What energy is required?"
        self.matched(q,("8 GeV","9 GeV","10 GeV"),2,"relativistic_total_ion_energy")

    def test_scalon_diagram_signs_and_mass_dimensions(self):
        q=("The Standard Model is extended with singlet fermions (1,1,0), a scalar-doublet (1,2,1), and a singlet scalar. "
           "What pseudo-Goldstone boson mass through radiative corrections applies?")
        c=r"\frac{1}{8\pi^{2}(x^{2}+v^{2})}(+\alpha_1 M_{h_1}^4 +\alpha_2 M_W^4 +\alpha_3 M_Z^4 -\alpha_4 M_t^4 +\alpha_5 M_{H^{\pm}}^4 +\alpha_6 M_{H^0}^4 +\alpha_7 M_{A^0}^4 -\alpha_8\sum M_{N_i}^4)"
        self.matched(q,(c.replace("-\\alpha_4", "+\\alpha_4"),c,c.replace(r"\frac{1}{",r"\frac{2}{")),1,
                     "gildener_weinberg_mass_supertrace")

    def test_unseen_massless_particle_preserves_continuum(self):
        q=("A decay emits two much lighter particles N and two visible leptons, whose total energy spectrum is continuous with an endpoint. "
           "Now one massless particle Z is emitted instead of the N pair. What changes in the energy spectrum?")
        self.matched(q,("The spectrum is discrete and the endpoint increases.","The spectrum remains continuous and the endpoint increases.",
                        "The spectrum remains continuous and the endpoint decreases."),1,"invisible_particle_phase_space_endpoint")


if __name__ == "__main__":
    unittest.main()
