# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic scientific relation witnesses; no evaluation data."""
import math
import unittest
from unittest.mock import patch

from nanodora.physics_model_support import physical_unit
from nanodora.scientific_natural_r30 import _body_regex
from nanodora.scientific_natural_r31 import (
    RULES, PHYSICS, CHEMISTRY, BIOLOGY, find_scientific_natural_r31 as solve,
)

CASES=(
 ("solid_uniform_sphere_inertia","A uniform solid sphere of mass 5 kg and radius 2 m rotates about a diameter",8),
 ("end_axis_uniform_rod_inertia","A uniform thin rod of mass 3 kg and length 2 m rotates about an axis through one end perpendicular to its length",4),
 ("rotating_thin_hoop_energy","A thin uniform hoop of mass 2 kg and radius 4 m rotates about its central symmetry axis at an angular speed of 3 rad/s",144),
 ("constant_deceleration_stopping_distance","A cart initially moving at 6 m/s slows to rest along its path at a constant deceleration magnitude of 3 m/s^2",6,2),
 ("normal_incidence_absorption_pressure","A perfectly absorbing surface receives a normally incident beam of electromagnetic radiation with an intensity of 299792458 W/m^2 in vacuum",1),
 ("normal_incidence_reflection_pressure","A perfectly reflecting stationary mirror receives a normally incident beam of electromagnetic radiation with an intensity of 299792458 W/m^2 in vacuum",2),
 ("total_internal_reflection_critical_angle","Light travels from a transparent medium with refractive index 2 toward a medium of refractive index 1",math.pi/6),
 ("paraxial_apparent_depth","An object is at a real depth of 4 m in a transparent medium of refractive index 2 and viewed normally through a flat interface into air",2),
 ("approaching_sound_source_stationary_observer","A sound source with emitted frequency 240 Hz moves directly toward a stationary observer at speed 10 m/s and the speed of sound is 250 m/s in stationary air",250),
 ("receding_sound_observer_stationary_source","A stationary sound source emits at frequency 300 Hz and an observer moves directly away from it at speed 20 m/s while the speed of sound is 300 m/s in stationary air",280),
 ("linear_inductor_energy_storage","An ideal linear inductor of inductance 3 H carries a current of 2 A",6),
 ("two_series_capacitors","Two ideal capacitors of capacitances 3 uF and 6 uF are connected in series",2e-6),
 ("two_parallel_capacitors","Two ideal capacitors of capacitances 3 uF and 6 uF are connected in parallel",9e-6),
 ("unbounded_one_dimensional_diffusion","An unbiased particle diffuses freely in one dimension with a diffusion coefficient of 3 m^2/s for 6 s",6),
 ("stokes_terminal_sphere","A heavy rigid sphere of radius 0.1 mm and density 1900 kg/m^3 settles at low Reynolds number in a fluid of density 1000 kg/m^3 and dynamic viscosity 1 Pa s under gravitational acceleration 10 m/s^2",2e-5),
 ("fluid_reynolds_number","A fluid of density 2 kg/m^3 and dynamic viscosity 0.5 Pa s flows with a characteristic speed of 4 m/s and characteristic length 3 m",48),
 ("constant_linear_thermal_expansion","A free unconstrained rod of initial length 2 m has a constant linear expansion coefficient of 0.0001 K^-1 and undergoes a temperature increase of 100 K",.02,2.02),
 ("uniform_circular_arc_tangential_acceleration","A particle moves along a circular arc of radius 2 m at instantaneous speed 4 m/s and increasing speed with tangential acceleration magnitude 6 m/s^2",10),
 ("ideal_additive_same_solute_mixing","Two nonreacting ideal solutions of the same solute with volumes 1 L and 3 L and molar concentrations 2 M and 4 M respectively are mixed with additive volumes",3500,14),
 ("single_reactant_extent_fraction","A closed reacting system initially contains 5 mol of reactant and retains 2 mol of that reactant after reaction",.6,3),
 ("ideal_osmotic_pressure_dissociation_factor","An ideal dilute solution has analytical molar concentration 2 mol/m^3 and effective van't Hoff factor 2 at absolute temperature 300 K",1200*8.31446261815324),
 ("parallel_first_order_decay_channels","A species undergoes two independent irreversible first order loss channels with rate constants 2 Hz and 3 Hz",5,math.log(2)/5,.4),
 ("constant_volume_second_order_decay","A single reactant in a constant volume obeys the second order disappearance law with initial concentration 4 mol/m^3 and rate constant 0.5 m^3/mol/s for elapsed time 2 s",.8,.5),
 ("nonstandard_reaction_free_energy_quotient","A reaction at absolute temperature 300 K has standard molar Gibbs free energy change 2 kJ/mol and dimensionless reaction quotient 3",2000+8.31446261815324*300*math.log(3)),
 ("ideal_nondissociating_freezing_depression","An ideal dilute solution of a nonvolatile nondissociating solute has molality 0.3 mol/kg and a solvent cryoscopic constant of 2 K kg/mol",.6),
 ("ideal_nondissociating_boiling_elevation","An ideal dilute solution of a nonvolatile nondissociating solute has molality 0.4 mol/kg and a solvent ebullioscopic constant of 1.5 K kg/mol",.6),
 ("reversible_electrochemical_molar_free_energy","A reversible electrochemical cell reaction transfers 2 electrons per reaction event and has a cell potential of 0.5 V",-96485.3321233100184),
 ("ideal_electrode_concentration_cell","A reversible concentration cell with identical electrodes has dilute ion activities 0.01 and 0.1 in the lower and higher activity half cells respectively at absolute temperature 298 K with 1 electron transferred per ion and negligible liquid junction potential",8.31446261815324*298*math.log(10)/96485.3321233100184),
 ("binary_ionic_strength_given_species","An electroneutral solution contains cations of charge number 2 and concentration 3 mol/m^3 and anions of charge number magnitude 1 and concentration 6 mol/m^3 with no other ions",9),
 ("molar_product_from_limiting_reagent","A complete reaction consumes a limiting reagent in a stoichiometric coefficient of 3 to produce a product with stoichiometric coefficient 2 and the initial limiting reagent amount is 6 mol",4),
 ("two_component_ideal_gas_mole_fraction","An ideal gas mixture contains amounts 2 mol of component A and 3 mol of component B with no other components",.4),
 ("constant_heat_capacity_isolated_two_body_mixing","Two bodies of masses 1 kg and 3 kg have constant specific heat capacities 2 J/kg/K and 2 J/kg/K and initial absolute temperatures 200 K and 400 K respectively and reach thermal equilibrium in isolation without phase changes",350),
 ("ideal_raoult_binary_liquid","An ideal binary liquid solution in equilibrium with an ideal vapor has mole fraction 0.2 of component A and the pure component vapor pressures are 600 Pa for A and 100 Pa for B",200,.6),
 ("binary_gas_effusion_rate_ratio","Two ideal gases A and B effuse at equal absolute temperatures and equal pressures through identical small apertures with molar masses 4 g/mol and 36 g/mol respectively",3),
 ("two_allele_mutation_only_stationary_frequency","A neutral haploid population has two alleles A and B with mutation probabilities per generation 0.02 from A to B and 0.06 from B to A and no other evolutionary forces",.75),
 ("diploid_census_allele_frequency_from_genotype_counts","A diploid population consists of 2 AA individuals and 4 Aa individuals and 4 aa individuals",.4,.4),
 ("observed_recombination_fraction","An abstract two locus linkage observation has 5 recombinant outcomes among 25 total offspring",.2),
 ("conditional_sequential_survival","An abstract cohort has conditional survival probability 0.8 through the first life stage and 0.5 through the second life stage given survival of the first",.4),
 ("two_age_class_net_reproduction","An abstract population has survivorships 0.8 and 0.4 to two reproductive age classes and mean female offspring counts 2 and 3 per surviving female in those two classes respectively",2.8),
 ("closed_population_mark_recapture_estimate","A closed well mixed ecological population has 20 marked individuals after an initial sample and a subsequent random sample of 30 individuals includes 5 marked individuals",120),
 ("two_species_shannon_diversity","An ecological community has exactly two species with a relative abundance of 0.25 for the first species",-.25*math.log(.25)-.75*math.log(.75)),
 ("two_species_gini_simpson_diversity","An ecological community with exactly two species has a relative abundance of 0.25 for one species",.375),
 ("species_area_constant_exponent_scaling","A species area power law with unchanged coefficient has exponent 0.5 and species richness 10 at habitat area 4 m^2 before changing to area 16 m^2",20),
 ("discrete_density_independent_survival_and_reproduction","An abstract population of size 50 has individual survival probability 0.8 and produces a mean of 0.4 new individuals per original individual over one census interval with no migration or density dependence",60,1.2),
 ("constant_q10_abstract_thermal_rate_ratio","An abstract temperature dependent process has constant Q10 coefficient 2 over a temperature increase of 20 K",4),
 ("effective_hill_binding_fraction","A reversible binding system follows the Hill equation with Hill coefficient 2 and half saturation concentration 3 mol/m^3 and free ligand concentration 6 mol/m^3",.8),
 ("diploid_inbreeding_heterozygote_frequency","A diploid two allele population with allele A frequency 0.4 has an inbreeding coefficient of 0.5",.24),
 ("double_stranded_complement_base_composition","A fully Watson-Crick paired double stranded DNA molecule has a fraction 0.2 of all nucleotides as adenine and contains only the four standard bases",.3,.6),
 ("binary_biological_classifier_abstract_positive_predictive_value","An abstract binary biological classifier has sensitivity 0.8 and specificity 0.9 in a population with true positive class prevalence 0.2",2/3),
 ("two_source_frequency_admixture","A new abstract gene pool is formed solely from source A at allele contribution fraction 0.2 and source B with allele X frequencies 0.1 and 0.6 in the two sources respectively",.5),
 ("constant_environment_exponential_population_decline","An abstract population of original size 100 decreases exponentially with a constant per capita loss rate of 0.2 Hz and no births or migration for 5 s",100/math.e),
)

def choices(x):
    if x==0:
        return ("-1","0","1","2")
    return tuple(format(x*n,'.15g') for n in (.52,1,1.31,1.9))

class ScientificNaturalR31(unittest.TestCase):
    def test_registry_domain_and_dimensions(self):
        self.assertEqual((len(PHYSICS),len(CHEMISTRY),len(BIOLOGY)),(18,16,17))
        self.assertEqual(len(CASES),len(RULES))
        self.assertEqual({c[0] for c in CASES},{r.name for r in RULES})
        for model in RULES:
            for t in model.texts:
                self.assertEqual(set(_body_regex(t).groupindex),set(model.fields),model.name)
            for role in (*model.fields.values(),*(out[0] for out in model.outputs.values())):
                with self.subTest(model=model.name,unit=role.si):
                    unit=physical_unit(role.si)
                    self.assertIsNotNone(unit)
                    self.assertEqual(unit.dimensions,role.dimensions)
    def test_all_outputs_and_reverse_duplicate(self):
        models={r.name:r for r in RULES}
        self.assertEqual(len(models),51)
        count=0
        for name,body,*values in CASES:
            model=models[name]
            self.assertEqual(len(values),len(model.outputs),name)
            for (key,(role,formula,_)),expected in zip(model.outputs.items(),values):
                with self.subTest(name=name,key=key):
                    q=body+". What is the "+role.names[0]+" in "+role.si+"?"
                    c=choices(expected)
                    proof=solve(q,c)
                    self.assertEqual(len(proof),1,(q,c,proof))
                    self.assertEqual(proof[0][0],1)
                    self.assertEqual(proof[0][1],f"natural_r31:{name}:{key}")
                    self.assertTrue(math.isclose(proof[0][2],expected,rel_tol=1e-9,abs_tol=1e-15))
                    rev=solve(q,c[::-1])
                    self.assertEqual(rev[0][0],2)
                    self.assertEqual(rev[0][1:],proof[0][1:])
                    self.assertEqual(solve(q,(c[1],c[1],c[3])),())
                    count+=1
        self.assertEqual(count,sum(len(m.outputs) for m in RULES))
    def test_public_api_prior_r30_precedence_and_order_invariance(self):
        from nanodora import 判断, scientific
        q="A uniform solid sphere of mass 5 kg and radius 2 m rotates about a diameter. What is the moment of inertia in kg m^2?"
        original=("8","9")
        def decide(cs=original):
            return 判断({"問い":q,"候補":list(cs)},科学モジュール=True)
        baseline=decide()
        self.assertEqual(baseline["状態"],"COMMIT")
        self.assertEqual(baseline["採用"]["本文"],"8")
        self.assertEqual(baseline["科学計算根拠"]["law"],"natural_r31:solid_uniform_sphere_inertia:i")
        self.assertEqual(decide(original[::-1])["採用"]["本文"],"8")
        def earlier(_,cs):
            return ((cs.index("9"),"synthetic_prior_r30",9.,"kg m^2",("independent prior witness",)),)
        with patch.object(scientific,"find_scientific_natural_r30",earlier):
            self.assertEqual(decide()["科学計算根拠"]["law"],"synthetic_prior_r30")
            self.assertEqual(decide()["採用"]["本文"],"9")
        def reverse_only(question,cs):
            return earlier(question,cs) if cs==original[::-1] else ()
        def noninvariant(_,cs):
            return ((0,"synthetic_prior_noninvariant",9.,"kg m^2",("prior witness",)),)
        def forward_exception(_,cs):
            if cs==original:
                raise ValueError("synthetic prior failure")
            return ()
        for prior in (reverse_only,noninvariant,forward_exception):
            with patch.object(scientific,"find_scientific_natural_r30",prior):
                self.assertIsNone(decide().get("科学計算根拠"))

    def test_goal_first_unit_conversion_and_rejections(self):
        q="Find the equivalent capacitance in uF for two ideal capacitors of capacitances 3 uF and 6 uF connected in parallel."
        self.assertEqual(solve(q,("2","9"))[0][0],1)
        self.assertEqual(solve("A uniform solid sphere of mass 5000 g and radius 200 cm rotates about its diameter. What is its moment of inertia?",("8 kg m^2","9 kg m^2"))[0][0],0)
        rows=(
          ("A uniform solid sphere of mass 5 kg and radius 2 kg rotates about a diameter. What is the moment of inertia in kg m^2?",("8","9")),
          ("A uniform solid sphere of mass 5 kg and radius 2 m rotates about a diameter but has radius 4 m. What is the moment of inertia in kg m^2?",("8","32")),
          ("A uniform solid sphere of mass 5 kg and radius 2 m rotates about a diameter. What is the moment of inertia of another sphere in kg m^2?",("8","32")),
          ("A uniform solid sphere of mass 5 kg and radius 2 m rotates about a diameter. What is the moment of inertia in kg m^2? Find its volume.",("8","32")),
          ("Light travels from a transparent medium with refractive index 1 toward a medium of refractive index 2. What is the critical angle in rad?",("1","2")),
          ("A sound source with emitted frequency 240 Hz moves directly toward a stationary observer at speed 300 m/s and the speed of sound is 250 m/s in stationary air. What is the observed frequency in Hz?",("250","310")),
          ("A closed reacting system initially contains 5 mol of reactant and retains 7 mol of that reactant after reaction. What is fractional reactant conversion in 1?",("0.4","0.5")),
          ("An electroneutral solution contains cations of charge number 2 and concentration 3 mol/m^3 and anions of charge number magnitude 1 and concentration 7 mol/m^3 with no other ions. What is ionic strength in mol/m^3?",("9.5","10")),
          ("A diploid population consists of 2.5 AA individuals and 4 Aa individuals and 4 aa individuals. What is observed heterozygote frequency in 1?",("0.38","0.4")),
          ("A diploid population consists of 2 AA individuals and 4 Aa individuals and 4 aa individuals. What is the frequency of allele a in 1?",("0.4","0.6")),
          ("A diploid population consists of 2 aa individuals and 4 Aa individuals and 4 AA individuals. What is observed heterozygote frequency in 1?",("0.38","0.4")),
          ("A fully Watson-Crick paired double stranded DNA molecule has a fraction 0.8 of all nucleotides as adenine and contains only the four standard bases. What is GC fraction in 1?",("0.1","0.2")),
          ("A heavy rigid sphere of radius 1 m and density 2000 kg/m^3 settles at low Reynolds number in a fluid of density 1000 kg/m^3 and dynamic viscosity 1 Pa s under gravitational acceleration 10 m/s^2. What is terminal settling speed in m/s?",("2222","1")),
          ("An abstract binary biological classifier has sensitivity 0 and specificity 1 in a population with true positive class prevalence 0.2. What is positive predictive value in 1?",("0","1")),
          ("An abstract two locus linkage observation has 30 recombinant outcomes among 25 total offspring. What is observed recombination fraction in 1?",("0.2","1")),
        )
        for q,c in rows:
            with self.subTest(q=q):
                self.assertEqual(solve(q,c),())
if __name__=="__main__":
    unittest.main()
