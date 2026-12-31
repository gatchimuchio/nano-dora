# SPDX-License-Identifier: Apache-2.0
"""Independent ordinary-language synthetic specimens, not evaluation records."""
import math
import unittest
from unittest.mock import patch
from nanodora.scientific_natural_r30 import (
    RULES, find_scientific_natural_r30 as solve, _body_regex,
)
from nanodora.physics_model_support import physical_unit

g=6.67430e-11
R=8.31446261815324
h=6.62607015e-34
c=299792458.
k=1.380649e-23
sig=5.670374419e-8
u=1.66053906892e-27
mu=1.25663706212e-6
pi=math.pi
CASES=(
 ("classical_translating_body","A 2-kg block moves at 3 m/s",9,6),
 ("constant_parallel_force_work","A constant force of 4 N acts on an object through a distance of 3 m in the direction of the force",12),
 ("force_work_at_angle","A displacement of magnitude 3 m makes an angle of 60 deg with a constant force of 4 N",6),
 ("uniform_gravity_energy","A body of mass 2 kg is raised by a height of 3 m in a uniform gravitational field of 10 m/s^2",60),
 ("from_rest_constant_acceleration","A cart starts from rest and accelerates uniformly at 2 m/s^2 for 4 s",8,16),
 ("signed_one_dimensional_acceleration","A particle moving along the x-axis has initial velocity 2 m/s and constant acceleration of -1 m/s^2 and elapsed time of 4 s",-2,0),
 ("sticking_two_body_collision","A cart of mass 1 kg moving at 4 m/s collides with an initially stationary cart of mass 3 kg and they stick together",1,6),
 ("head_on_elastic_collision","Two carts of masses 1 kg and 3 kg have initial velocities 4 m/s and 0 m/s respectively along the same axis and collide elastically",-2,2),
 ("linear_stretch_spring","An ideal spring with a spring constant of 4 N/m is stretched from equilibrium by 2 m",8,8),
 ("ideal_mass_spring_oscillator","A mass of 1 kg oscillates on an ideal spring of stiffness 4 N/m without damping",pi,1/pi),
 ("small_swing_pendulum","A simple pendulum of length 1 m swings at small angles where gravitational acceleration is 4 m/s^2",pi),
 ("planetary_test_particle_orbit","A satellite of negligible mass orbits a planet of mass 1e20 kg in a circular orbit of radius 1000 km",math.sqrt(1e14*g),2*pi*math.sqrt(1e-2/g),1e8*g),
 ("spherical_surface_gravity","A spherical planet has mass 1e20 kg and a radius of 100 km",g*1e10,math.sqrt(2*g*1e15)),
 ("wave_frequency_wavelength","A wave has a frequency of 2 Hz and a wavelength of 5 m",10),
 ("vacuum_light_wavelength","A photon has a vacuum wavelength of 500 nm",h*c/5e-7,c/5e-7),
 ("vacuum_light_frequency","A photon has a frequency of 1e15 Hz",h*1e15,c/1e15),
 ("nonrelativistic_de_broglie_body","A nonrelativistic particle of mass 1e-30 kg moves at a speed of 500 m/s",h/5e-28),
 ("open_pipe_fundamental","A pipe of length 1 m is open at both ends and the speed of sound is 330 m/s",165),
 ("one_closed_pipe_fundamental","A pipe of length 1 m is closed at one end and open at the other and the speed of sound is 330 m/s",82.5),
 ("thin_lens_real_object","A real object is placed 30 cm in front of a thin converging lens of positive focal length 10 cm",.15,-.5),
 ("single_slit_first_dark_fringe","A single slit of width 1 um is illuminated normally by monochromatic light of wavelength 500 nm",pi/6),
 ("ohmic_resistor_voltage","A potential difference of 10 V is applied across an ohmic resistor of resistance 5 ohm",2,20),
 ("two_series_resistors","A 3-ohm resistor and a 6-ohm resistor are connected in series",9),
 ("two_parallel_resistors","Two ideal resistors of resistances 3 ohm and 6 ohm are connected in parallel",2),
 ("charge_on_linear_capacitor","A capacitor of capacitance 2 uF is charged to 3 V",6e-6,9e-6),
 ("rc_series_time_constant","An ideal resistor of resistance 1000 ohm and capacitor of capacitance 1 uF are connected in series to form an RC circuit",.001),
 ("air_core_long_solenoid","A long air core solenoid has a turn density of 1000 m^-1 and carries a current of 2 A",2000*mu),
 ("perpendicular_magnetic_force","A charged particle of charge magnitude 2 uC moves at 10 m/s perpendicular to a uniform magnetic field of 3 T",6e-5),
 ("ideal_gas_from_amount_temperature_pressure","2 mol of an ideal gas is at 300 K and 100 kPa",600*R/1e5),
 ("ideal_gas_from_amount_volume_temperature","2 mol of an ideal gas occupies a volume of 10 L at 300 K",60000*R),
 ("ideal_gas_amount_from_pvt","An ideal gas occupies a volume of 2 L at a pressure of 100 kPa and an absolute temperature of 300 K",2/(3*R)),
 ("ideal_gas_absolute_temperature","2 mol of an ideal gas occupies a volume of 10 L at a pressure of 100 kPa",500/R),
 ("constant_heat_capacity_temperature_rise","A 2 kg sample of specific heat capacity 3 J/kg/K changes temperature from 20 degC to 30 degC without phase change",60),
 ("ideal_heat_engine_first_law","A cyclic heat engine absorbs heat of 100 J from a hot reservoir and rejects heat of 40 J to a cold reservoir per cycle",60,.6),
 ("carnot_engine_from_reservoirs","A reversible heat engine operates between a hot reservoir at 600 K and a cold reservoir at 300 K",.5),
 ("blackbody_total_emission","A perfect blackbody has a surface area of 2 m^2 and an absolute temperature of 300 K",2*sig*300**4),
 ("isothermal_gas_kinetic_rms","An ideal gas at 300 K contains molecules of individual mass 1e-26 kg",math.sqrt(900*k/1e-26)),
 ("static_liquid_pressure_difference","A point lies 2 m below the surface of a static liquid of density 1000 kg/m^3 where gravitational acceleration is 10 m/s^2",20000),
 ("archimedes_buoyant_force","An object of volume 2 L is fully submerged in a liquid of density 1000 kg/m^3 under constant gravity of 10 m/s^2",20),
 ("incompressible_flow_continuity","An incompressible fluid flows steadily through a pipe of cross sectional area 2 m^2 at a speed of 3 m/s and then through a section of area 1 m^2",6,6),
 ("mole_amount_from_mass","A pure sample has a mass of 20 g and a molar mass of 40 g/mol",.5),
 ("amount_from_solute_concentration","A solution of volume 2 L contains a solute at a concentration of 1 M",2),
 ("concentration_from_amount_solution_volume","A solution of total volume 1 L contains 0.5 mol of solute",500),
 ("conserved_solute_volume_change","A solution initially has a volume of 1 L and a solute concentration of 1 M. Its volume changes to 2 L without change in solute amount",500),
 ("chemical_percent_yield","A reaction has a theoretical yield of 10 g and an actual yield of 8 g",.8),
 ("binary_isotope_mean_atomic_mass","An element has two isotopes of masses 10 u and 11 u with a fractional abundance of 0.2 for the first isotope",10.8*u),
 ("ideal_gas_component_partial_pressure","An ideal gas mixture has a total pressure of 100 kPa and a mole fraction of 0.4 for gas A",40000),
 ("ideal_gas_mass_density_pmt","An ideal gas of molar mass 30 g/mol is at a pressure of 100 kPa and an absolute temperature of 300 K",10/R),
 ("hydrogen_ion_activity_ph","A solution has a dimensionless hydrogen ion activity of 0.0001",4),
 ("ideal_dilute_hydrogen_concentration_ph","An ideal dilute aqueous solution has a hydrogen ion concentration of 0.001 M",3),
 ("ideal_buffer_acid_base_ratio","An ideal dilute buffer has an acid pKa of 4.5 and a conjugate base to acid activity ratio of 10",5.5),
 ("first_order_remaining_concentration","An abstract first order decay starts with an initial concentration of 1 M and has a rate constant of 0.2 Hz; the elapsed time is 5 s",1000/math.e,1/math.e,5*math.log(2)),
 ("arrhenius_temperature_rate_ratio","A reaction follows the Arrhenius law with activation energy 10 kJ/mol and a temperature change from 300 K to 400 K at constant prefactor",math.exp(10000/R/1200)),
 ("reaction_gibbs_signed_molar","A reaction has a molar enthalpy change of 20 kJ/mol and a molar entropy change of 80 J/mol/K at 300 K",-4000),
 ("equilibrium_constant_free_energy","A reaction at 300 K has a dimensionless equilibrium constant of 2",-300*R*math.log(2)),
 ("ideal_nondissociating_osmotic_pressure","An ideal dilute solution of a non dissociating solute has a molar concentration of 0.01 M at 300 K",3000*R),
 ("radiometric_beer_lambert","A dilute solution obeys the Beer Lambert law with a molar absorption coefficient of 2 m^2/mol and a concentration of 1 mol/m^3 and an optical path length of 0.5 m",1,.1),
 ("unimolecular_isomer_equilibrium","Two ideal dilute species A and B interconvert at equilibrium as A ⇌ B. The equilibrium concentrations are 1 M and 2 M respectively",2),
 ("half_life_fraction_decay","A radioactive isotope with a half life of 2 h decays for 6 h",.125,.875),
 ("half_life_mass_decay","An initial mass of 8 g of a radioactive isotope with a half life of 2 h decays for 6 h",.001),
 ("hardy_weinberg_recessive_frequency","A diploid population in Hardy-Weinberg equilibrium has a recessive allele frequency of 0.2",.8,.04,.32,.64),
 ("hardy_weinberg_recessive_phenotype","A diploid population in Hardy-Weinberg equilibrium has a completely recessive trait expressed by a fraction of 0.04 of individuals",.2,.32),
 ("neutral_population_doubling","A population grows exponentially from 100 individuals with a doubling time of 2 h for 4 h",400),
 ("logistic_growth_rate_formula","A population follows continuous logistic growth with a carrying capacity of 100 and an intrinsic per capita growth rate of 0.2 Hz and a current population size of 50",5,.5),
 ("michaelis_menten_natural","An enzyme follows Michaelis-Menten kinetics with a Michaelis constant of 2 mol/m^3 and a maximum reaction rate of 4 mol/m^3/s and a substrate concentration of 2 mol/m^3",2,.5),
 ("single_independent_site_binding","A ligand binds reversibly to one independent site per receptor with an equilibrium dissociation constant of 2 mol/m^3. The free ligand concentration is 6 mol/m^3",.75),
 ("ecological_density_from_area","An ecological survey counts 20 individuals in a sampled area of 5 m^2",4),
 ("diploid_drift_sampling_variance","An ideal diploid Wright-Fisher population of effective size 100 has parental allele frequency 0.5",.00125),
 ("reproductive_mixture_selection","A haploid population consists of two types with an initial frequency 0.4 for the first type and relative fitnesses 2 and 1 respectively",4/7,1.4),
 ("abstract_ecology_two_trophic_transfers","A food chain starts with 100 J of energy at the first trophic level. The next two trophic transfer efficiencies are 0.1 and 0.2 respectively",2),
)

def options(v):
    if v==0:return ("-1","0","1","2")
    return tuple(format(x,'.15g') for x in (.51*v,v,1.27*v,1.71*v))

class NaturalScienceR30(unittest.TestCase):
    def test_registration_and_dimensions(self):
        self.assertEqual(len(RULES),70)
        self.assertEqual({r.name for r in RULES},{v[0] for v in CASES})
        for r in RULES:
            for role in (*r.fields.values(),*(o[0] for o in r.outputs.values())):
                self.assertEqual(physical_unit(role.si).dimensions,role.dimensions)
            for template in r.texts:
                self.assertEqual(set(_body_regex(template).groupindex),set(r.fields))

    def test_all_outputs_forward_reverse_duplicate(self):
        by_name={r.name:r for r in RULES};count=0
        for name,body,*expected in CASES:
            rule=by_name[name]
            self.assertEqual(len(rule.outputs),len(expected),name)
            for key,(role,formula,op),v in [(key,o,v) for (key,o),v in zip(rule.outputs.items(),expected)]:
                q=body+". What is the "+role.names[0]+" in "+role.si+"?"
                cs=options(v);count+=1
                with self.subTest(rule=name,output=key):
                    proof=solve(q,cs)
                    self.assertEqual(len(proof),1,(q,cs,proof))
                    self.assertEqual(proof[0][0],1)
                    self.assertEqual(proof[0][1],f"natural_r30:{name}:{key}")
                    self.assertTrue(math.isclose(proof[0][2],v,rel_tol=1e-9,abs_tol=1e-15))
                    rev=solve(q,cs[::-1])
                    self.assertEqual(rev[0][0],2)
                    self.assertEqual(rev[0][1:],proof[0][1:])
                    self.assertEqual(solve(q,(cs[1],cs[1],cs[2])),())
        self.assertEqual(count,98)

    def test_goal_first_subject_percentage_atomic_units(self):
        cases=(
            ("What is the kinetic energy in J for a body of mass 2 kg moving at 3 m/s?",("9","12")),
            ("A 2-kg block moves at 3 m/s. Find the kinetic energy of the block in SI units.",("9","12")),
            ("A 2-kg block moves at 3 m/s. What is its kinetic energy?",("9 J","12 J")),
            ("A reaction has a theoretical yield of 10 g and an actual yield of 8 g. What is the percent yield?",("80","70")),
            ("An element has two isotopes of masses 10 u and 11 u with a fractional abundance of 0.2 for the first isotope. What is its average atomic mass in u?",("10.8","10.2")),
        )
        for q,cs in cases:
            with self.subTest(q=q):
                self.assertEqual(solve(q,cs)[0][0],0)

    def test_public_route_and_previous_candidate_priority(self):
        from nanodora import 判断
        from nanodora import scientific
        q="A 2-kg block moves at 3 m/s. What is its kinetic energy in J?"
        cs=("9","12")
        def decide(options=cs):
            return 判断({"問い":q,"候補":list(options)},科学モジュール=True)
        on=decide()
        self.assertEqual(on["状態"],"COMMIT")
        self.assertEqual(on["採用"]["本文"],"9")
        self.assertEqual(on["科学計算根拠"]["law"],"natural_r30:classical_translating_body:ke")
        self.assertEqual(decide(cs[::-1])["採用"]["本文"],"9")
        # Inject independent original synthetic proofs, not benchmark data.
        def old_a(question,choices):
            return ((choices.index("9"),"test_prior_a",9.,"J",("old witness a",)),)
        def old_b(question,choices):
            return ((choices.index("12"),"test_prior_b",12.,"J",("old witness b",)),)
        def old_reverse_only(question,choices):
            return old_b(question,choices) if choices==cs[::-1] else ()
        def old_noninvariant(question,choices):
            return ((0,"test_prior_wrong_order",9.,"J",("old witness",)),)
        with patch.object(scientific,"find_scientific_scalar_models_r29",old_a), patch.object(scientific,"find_scientific_question_first_r29",old_b):
            self.assertIsNone(decide().get("科学計算根拠"))
        with patch.object(scientific,"find_scientific_scalar_models_r29",old_reverse_only):
            self.assertIsNone(decide().get("科学計算根拠"))
        with patch.object(scientific,"find_scientific_scalar_models_r29",old_noninvariant):
            self.assertIsNone(decide().get("科学計算根拠"))
        with patch.object(scientific,"find_scientific_scalar_models_r29",old_b):
            result=decide()
            self.assertEqual(result["科学計算根拠"]["law"],"test_prior_b")
            self.assertEqual(result["採用"]["本文"],"12")
        with patch.object(scientific,"_R15",((old_a,"old-a"),(old_b,"old-b"))):
            self.assertIsNone(decide().get("科学計算根拠"))

    def test_reject_extras_missing_change_wrong_subject_multiple_asks_domains(self):
        rows=(
            ("A 2-kg block moves at 3 m/s but has speed 4 m/s instead. What is its kinetic energy in J?",("9","16")),
            ("A 2-kg block moves at 3 kg. What is its kinetic energy in J?",("9","12")),
            ("A block moves at 3 m/s. Find the kinetic energy in J.",("9","12")),
            ("A 2-kg block moves at 3 m/s. Find the kinetic energy of the other body in J.",("9","12")),
            ("A 2-kg block moves at 3 m/s. What is its kinetic energy in J? Find its momentum.",("9","12")),
            ("A 2-kg block moves at 2e8 m/s. What is its kinetic energy in J?",("4e16","8e16")),
            ("A real object is placed 10 cm in front of a thin converging lens of positive focal length 10 cm. What is the signed image distance in m?",("0","1")),
            ("An ideal dilute buffer has an acid pKa of 4.5 and a conjugate base to acid activity ratio of -1. What is its pH?",("4.5","5.5")),
            ("A 2-kg block moves at 3 m/s. What is its kinetic energy?",("9","12")),
            ("A capacitor of capacitance 1 F is charged to 2 V after another capacitor is added. What is its stored energy in J?",("2","1")),
            ("An ecological survey counts 2.5 individuals in a sampled area of 5 m^2. What is the observed population density in m^-2?",(".5","1")),
            ("A reaction has a theoretical yield of 10 g and an actual yield of 11 g. What is the percentage yield?",("110","90")),
        )
        for q,cs in rows:
            with self.subTest(q=q):
                self.assertEqual(solve(q,cs),())

if __name__=="__main__":
    unittest.main()
