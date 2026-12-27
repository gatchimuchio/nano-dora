# SPDX-License-Identifier: Apache-2.0
"""Original textbook examples, independent of evaluation data."""
import math
import unittest
from nanodora.scientific_scalar_models_r28 import MODELS,find_scientific_scalar_models_r28 as forward
from nanodora.scientific_question_first_r28 import find_scientific_question_first_r28 as natural
from nanodora.inverse_physical_models import find_inverse_scientific_r28 as inverse
from nanodora.composite_physical_models import find_composite_scientific_r28 as chain
pi=math.pi; c=299792458.; h=6.62607015e-34; e=1.602176634e-19; k=1.380649e-23
R=8.31446261815324; F=96485.33212; G=6.67430e-11; eps=8.8541878188e-12;mu=1.25663706212e-6
CASES=[
('acoustic_normal_interface_coefficients','Z1=100 kg/m^2/s, Z2=300 kg/m^2/s',.5,.25,.75),
('plane_acoustic_rms_intensity','prms=20 Pa, rho=2 kg/m^3, c=100 m/s',2),
('diffuse_room_reverberation','V=100 m^3, A=10 m^2, c=300 m/s',.8*math.log(10)),
('damped_oscillator_log_decrement','amplitude ratio=2',math.log(2),math.log(2)/math.sqrt(4*pi*pi+math.log(2)**2)),
('fraunhofer_single_slit_minimum','a=2 um, lambda=1 um, m=1',pi/6),
('diffraction_grating_resolving_power','m=2, N=1000, lambda=500 nm',2000,2.5e-10),
('lossless_oblique_fresnel','n1=1, n2=1.5, theta=0 rad',.04,.04,.04),
('michelson_optics_mirror_displacement','x=1 um, lambda=500 nm',4,8*pi),
('airy_fabry_perot_finesse','R=0.5',pi/(2*math.asin(1/(2*math.sqrt(2))))),
('relativistic_aberration_cosine','beta=0.5, cos_theta=0.8',.5),
('transverse_emitter_doppler','beta=0.6, f0=100 Hz',80),
('thin_point_gravitational_lens_einstein_angle','M=1e30 kg, Dl=1e9 m, Ds=2e9 m, Dls=1e9 m',math.sqrt(2*G*1e21/c**2)),
('schwarzschild_innermost_stable_circular_orbit','M=1e30 kg',6*G*1e30/c**2,c**3/(6**1.5*2*pi*G*1e30)),
('uniform_isothermal_jeans_model','rho=1e-12 kg/m^3, cs=100 m/s',100*math.sqrt(pi/(G*1e-12)),pi/6*1e-6*(pi/(G*1e-12))**1.5),
('steady_supersonic_mach_cone','v=600 m/s, c=300 m/s',pi/6),
('concentric_dielectric_spherical_capacitor','a=1 m, b=2 m, er=2',16*pi*eps),
('ideal_thin_toroid_field','N=100, I=2 A, r=1 m, mur=1',100*mu/pi),
('ideal_parallel_plate_casimir_pressure','a=1 um',pi*h*c/(480e-24)),
('poisson_charge_shot_noise','I=1 mA, B=1 kHz',math.sqrt(2*e)),
('thermal_diffusion_dimensionless_time','alpha=0.5 m^2/s, L=2 m, t=8 s',1,8),
('dilute_solution_freezing_point','Kf=2 K kg/mol, m=0.5 mol/kg, i=2',2),
('dilute_solution_boiling_point','Kb=1 K kg/mol, m=0.25 mol/kg, i=2',.5),
('ideal_dilute_osmotic_solution','c=0.1 M, T=300 K, i=2',60000*R),
('binary_raoult_vapor_equilibrium','x1=0.4, p1=200 kPa, p2=100 kPa',140000,4/7),
('henry_pressure_mole_fraction','H=100 kPa, x=0.25',25000),
('abstract_two_phase_partition_mass_fraction','D=3, V1=1 L, V2=1 L',.75,.25),
('constant_enthalpy_van_t_hoff','K1=2, deltaH=0 J/mol, T1=300 K, T2=500 K',2),
('activity_chemical_potential_difference','T=300 K, a1=1, a2=2',300*R*math.log(2)),
('ideal_concentration_cell_cation','T=300 K, z=2, a1=1, a2=2',150*R/F*math.log(2)),
('debye_huckel_limiting_activity','A=0.5, z=2, I=0.01',10**(-.2)),
('davies_normalized_activity','A=0.5, z=1, I=0.04',10**(-.5*(1/6-.012))),
('nonreacting_gibbs_phase_rule','C=2, P=3',1),
('langmuir_equilibrium_surface_coverage','Kp=3',.75),
('freundlich_normalized_isotherm','K=2, c=9, n=2',6),
('eyring_unit_transmission_rate_constant','deltaG=0 J/mol, T=300 K',300*k/h),
('normalized_graham_effusion_rate_ratio','M1=4 g/mol, M2=16 g/mol',2),
('diffusive_mobility_einstein','D=1e-9 m^2/s, T=300 K, z=1',e*1e-9/(300*k)),
('stern_volmer_dynamic_quenching','KSVQ=4',5,.2),
('fluorescence_competing_decay_rates','kr=2 Hz, knr=6 Hz',.25,.125),
('forster_distance_transfer_probability','r=5 nm, R0=5 nm',.5),
('born_dielectric_solvation_sphere','z=1, r=1 nm, er=2',-e**2/(16*pi*eps*1e-9)),
('ideal_distinct_gas_mixing','n1=1 mol, n2=1 mol, T=300 K',-600*R*math.log(2)),
('biallelic_inbreeding_genotypes','p=0.5, F=0.2',.3,.4,.3),
('wright_fst_heterozygosity','Ht=0.4, Hs=0.3',.25),
('effective_size_unequal_sex_counts','Nm=10, Nf=30',30),
('wright_fisher_single_generation_variance','p=0.5, N=100',.00125,.4975),
('neutral_heterozygosity_drift_generations','H0=0.5, Ne=2, t=2',.28125),
('biallelic_two_locus_disequilibrium','pA=0.5, pB=0.5, pAB=0.375',.125,.25),
('linkage_disequilibrium_recombination_decay','D0=0.2, r=0.5, t=2',.05),
('additive_narrow_sense_heritability','VA=4, VP=10',.4),
('quantitative_trait_breeders_equation','h2=0.5, S=-4',-2),
('haldane_genetic_map_distance','r=0.25',math.log(2)/2,50*math.log(2)),
('kosambi_genetic_map_distance','r=0.25',math.log(3)/4,25*math.log(3)),
('lotka_volterra_positive_coexistence','a=2 Hz, b=0.1 Hz, c=4 Hz, e=0.2 Hz',20,20,math.sqrt(8)),
('holling_type_two_functional_response','a=0.5 Hz, N=4, h=0.5 s',1),
('holling_type_three_functional_response','a=0.25 Hz, N=4, h=0.25 s',2),
('finite_habitat_colonization_extinction','c=4 Hz, e=1 Hz',.75),
('two_species_continuous_competition_equilibrium','K1=100, K2=100, alpha=0.25, beta=0.25',80,80),
('ideal_island_species_equilibrium','P=100, i=2 Hz, e=3 Hz',40),
('abstract_allometric_scaling_comparison','m1=1 kg, m2=16 kg, b=0.75',8),
('single_compartment_constitutive_molecular_turnover','s=4 mol/s, k=2 Hz',2,.5),
('ideal_buffered_population_logistic_growth_time','N0=100, K=200, r=1 Hz, t=0 s',100),
('poisson_random_quadrats_species_presence','mu=1',math.exp(-1),1-math.exp(-1)),
('genealogical_relatedness_through_independent_paths','n1=2, n2=2, F=0',1/32),
]
MODELS_BY_NAME={m.name:m for m in MODELS}
def choices(value):
    return tuple(format(x,'.15g') for x in (.7*value,value,1.4*value,1.9*value)) if value else ('-1','0','1','2')

class ScienceR28(unittest.TestCase):
    def test_all_outputs(self):
        self.assertEqual(set(MODELS_BY_NAME),{x[0] for x in CASES})
        for name,observations,*values in CASES:
            model=MODELS_BY_NAME[name]
            self.assertEqual(len(model.outputs),len(values),name)
            for (key,(role,_,_)),value in zip(model.outputs.items(),values):
                q=f'{model.headers[0]} with {observations}. Find {role.names[0]} in {role.si}.'
                cs=choices(value)
                with self.subTest(model=name,output=key):
                    proof=forward(q,cs)
                    self.assertEqual(len(proof),1,(q,cs,proof))
                    self.assertEqual(proof[0][0],1)
                    self.assertTrue(math.isclose(proof[0][2],value,rel_tol=1e-9,abs_tol=0))
                    reversed_proof=forward(q,cs[::-1])
                    self.assertEqual(reversed_proof[0][0],2)
                    self.assertEqual(forward(q,(cs[1],cs[1],cs[2])),())

    def test_question_first(self):
        rows=(
            ('What is the vapor mole fraction of component one for an ideal binary liquid vapor equilibrium Raoult model with 0.4 liquid mole fraction of component one and a pure component one vapor pressure of 200 kPa and a pure component two vapor pressure of 100 kPa?',4/7),
            ('Calculate the Mach cone half angle in rad for uniform supersonic motion through fluid Mach cone with object speed of 600 m/s and sound speed of 300 m/s.',pi/6),
            ('Determine the damping ratio for an underdamped linear oscillator successive peaks one cycle apart with amplitude ratio of 2.',math.log(2)/math.hypot(2*pi,math.log(2))),
            ('What is the effective population size for an ideal diploid unequal breeding sex count effective population model with 10 breeding male count and 30 breeding female count?',30),
            ('What is the corner frequency in Hz for an ideal first order RC low pass filter with resistance of 1000 ohm and capacitance of 1 uF and frequency of 100 Hz?',1/(2*pi*.001)),
        )
        for q,v in rows:
            with self.subTest(q=q):
                cs=choices(v)
                self.assertEqual(natural(q,cs)[0][0],1)
                self.assertEqual(natural(q,cs[::-1])[0][0],2)
                self.assertEqual(natural(q[:-1]+' and some unknown quantity of 4?',cs),())

    def test_inverse_new_science_and_engineering(self):
        rows=(
            ('Ideal dilute solution freezing point depression with Kf=2 K kg/mol; i=2; observed freezing point depression=4 K. Find solute molality in mol/kg.',1),
            ('Ideal first order RC low pass filter with C=1 uF; f=100 Hz; observed corner frequency=159.154943091895 Hz. Find resistance in ohm.',1000),
        )
        for q,v in rows:
            with self.subTest(q=q):
                cs=choices(v)
                self.assertEqual(inverse(q,cs)[0][0],1)
                self.assertEqual(inverse(q,cs[::-1])[0][0],2)

    def test_multistage(self):
        q='Chained physical model: stage A: ideal binary liquid vapor equilibrium Raoult model with x1=0.4,p1=200 kPa,p2=100 kPa; stage B: ideal dilute Henry law with pressure per mole fraction convention with Henry pressure constant = stage A output total vapor pressure; x=0.5. Find stage B equilibrium gas partial pressure in kPa.'
        cs=('35','70','140')
        self.assertEqual(chain(q,cs)[0][0],1)
        self.assertEqual(chain(q,cs[::-1])[0][0],1)
        self.assertEqual(chain(q.replace('total vapor pressure','vapor mole fraction of component one'),cs),())

    def test_invalid_domains_or_incomplete(self):
        rows=(
            ('nonreacting_gibbs_phase_rule','C=1, P=4','degrees of freedom in 1'),
            ('biallelic_two_locus_disequilibrium','pA=0.1, pB=0.1, pAB=0.2','linkage disequilibrium D in 1'),
            ('concentric_dielectric_spherical_capacitor','a=2 m, b=1 m, er=2','capacitance in F'),
            ('concentric_dielectric_spherical_capacitor','a=1 kg, b=2 m, er=2','capacitance in F'),
            ('haldane_genetic_map_distance','r=0.5','genetic map distance in 1'),
            ('binary_raoult_vapor_equilibrium','x1=1.1, p1=200 kPa, p2=100 kPa','total vapor pressure in Pa'),
            ('binary_raoult_vapor_equilibrium','x1=0.4, x1=0.3, p1=200 kPa, p2=100 kPa','total vapor pressure in Pa'),
            ('binary_raoult_vapor_equilibrium','x1=0.4, p1=200 kPa','total vapor pressure in Pa'),
        )
        for name,state,request in rows:
            with self.subTest(name=name,state=state):
                q=f'{MODELS_BY_NAME[name].headers[0]} with {state}. Find {request}.'
                self.assertEqual(forward(q,('-1','0','1','2')),())

    def test_public_api(self):
        from nanodora import 判断
        for name,obs,v,*_ in (CASES[14],CASES[23],CASES[42]):
            m=MODELS_BY_NAME[name];role=next(iter(m.outputs.values()))[0]
            q=f'{m.headers[0]} with {obs}. Find {role.names[0]} in {role.si}.'
            for cs in (choices(v),choices(v)[::-1]):
                with self.subTest(name=name,choices=cs):
                    result=判断({'問い':q,'候補':list(cs)},科学モジュール=True)
                    self.assertEqual(result['状態'],'COMMIT')
                    self.assertEqual(result['採用']['本文'],choices(v)[1])
                    self.assertIn(name,result['科学計算根拠']['law'])
