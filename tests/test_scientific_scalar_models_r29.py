# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic coverage for every r29 scalar output."""
import math
import unittest

from nanodora.physics_model_support import physical_unit
from nanodora.scientific_scalar_models_r29 import (
    MODELS, PHYSICS, CHEMISTRY, BIOLOGY, find_scientific_scalar_models_r29 as solve,
)

pi=math.pi
h=6.62607015e-34
hb=h/(2*pi)
k=1.380649e-23
e=1.602176634e-19
F=96485.33212
R=8.31446261815324
eps=8.8541878188e-12
G=6.67430e-11
c=299792458.

CASES=(
 ("deep_gravity_capillary_dispersion","g=10 m/s^2, k=2 m^-1, gamma=3 N/m, rho=6 kg/m^3",math.sqrt(24)/(2*pi),math.sqrt(6),8/math.sqrt(24)),
 ("finite_depth_gravity_dispersion","g=10 m/s^2, k=2 m^-1, h=0.5 m",math.sqrt(20*math.tanh(1))/(2*pi),math.sqrt(5*math.tanh(1)),5*(math.tanh(1)+1/math.cosh(1)**2)/math.sqrt(20*math.tanh(1))),
 ("steady_pure_quadratic_drag","F=100 N, rho=2 kg/m^3, Cd=0.5, A=2 m^2",10),
 ("plane_couette_no_slip","eta=2 Pa s, v=3 m/s, h=2 m, A=4 m^2",3,36),
 ("spherical_shell_radial_conduction","a=1 m, b=2 m, k=1 W/m/K, Ti=400 K, To=300 K",1/(8*pi),800*pi),
 ("thick_annular_cylinder_axial_inertia","m=2 kg, a=1 m, b=2 m",5),
 ("conical_pendulum_period","L=1 m, g=10 m/s^2, theta=60 deg",pi/math.sqrt(5),math.sqrt(15)),
 ("fixed_circular_membrane_fundamental","r=1 m, s=4 N/m, rho=1 kg/m^2",2.404825557695773/pi),
 ("brillouin_zone_boundary_1d","a=2 nm",pi*1e9,pi*5e8),
 ("two_dimensional_rectangular_quantum_well","m=1e-30 kg, a=1 nm, b=2 nm, nx=1, ny=2",h*h*2e18/(8e-30)),
 ("two_dimensional_zero_temperature_fermi_gas","n=1e18 m^-2, m=1e-30 kg",math.sqrt(2*pi*1e18),pi*hb*hb*1e48),
 ("intrinsic_non_degenerate_semiconductor","Nc=1e20 m^-3, Nv=4e20 m^-3, Eg=0.2 eV, T=300 K",2e20*math.exp(-e/(3000*k))),
 ("weak_field_two_carrier_hall","n=1e20 m^-3, p=2e20 m^-3, un=0.1 m^2/V/s, up=0.2 m^2/V/s",e*5e19,7e18/(e*2.5e39)),
 ("dimensionless_thermoelectric_merit","S=0.001 V/K, sigma=1000 A/V/m, k=2 W/m/K, T=300 K",.15),
 ("josephson_voltage_frequency","V=1 mV",.002*e/h),
 ("oblique_reflection_radiation_pressure","I=200 W/m^2, theta=60 deg",100/c),
 ("fluid_roche_limit_approximation","R=1e6 m, rhoP=8000 kg/m^3, rhoS=1000 kg/m^3",4.88e6),
 ("virial_uniform_spherical_system","r=1e9 m, s=1000 m/s",5e15/G),
 ("second_virial_dilute_gas","B=0.01 m^3/mol, v=1 m^3/mol, T=300 K",1.01,303*R),
 ("van_der_waals_critical_point","a=27 Pa m^6/mol^2, b=1 m^3/mol",8/R,1,3),
 ("kelvin_convex_liquid_surface","gamma=1 N/m, v=0.0001 m^3/mol, r=1 um, T=300 K",math.exp(2/(3*R))),
 ("two_phase_mass_fraction_lever_rule","x=0.4, xa=0.2, xb=0.6",.5,.5),
 ("constant_relative_volatility_binary","alpha=3, x=0.25",.5),
 ("symmetric_monovalent_electrolyte_screening","er=80, T=300 K, c=1 mol/m^3",math.sqrt(eps*80*R*300/(2*F**2))),
 ("independent_diffusive_ionic_conductivity","z=2, D=1e-9 m^2/s, c=1 mol/m^3, T=300 K",F*F*4e-9/(300*R)),
 ("normalized_butler_volmer_relation","alpha=0.5, x=2",math.e-1/math.e),
 ("van_deemter_height_model","A=1 m, B=4 m^2/s, C=1 s, u=4 m/s",6,2,5),
 ("perrin_fluorescence_anisotropy","r0=0.4, t=2 ns, phi=2 ns",.2),
 ("nuclear_spin_thermal_polarization","f=1e12 Hz, T=300 K",math.tanh(h*1e12/(600*k)),math.exp(-h*1e12/(300*k))),
 ("ideal_inversion_recovery_magnetization","t=1 s, T1=2 s",1-2*math.exp(-.5)),
 ("pure_transverse_spin_echo_decay","t=2 s, T2=1 s",math.exp(-2)),
 ("freely_jointed_chain_end_to_end","n=4, b=2 nm",4e-9,16e-18),
 ("wormlike_chain_end_to_end","L=10 nm, p=2 nm", (40-8*(1-math.exp(-5)))*1e-18, math.sqrt(40-8*(1-math.exp(-5)))*1e-9),
 ("ideal_step_growth_conversion","p=0.8",5),
 ("ideal_binary_lattice_mixing_entropy","x=0.5",R*math.log(2)),
 ("classical_permanent_dipole_orientation","x=2",1/math.tanh(2)-.5),
 ("two_way_mutation_stationary_fraction","u=0.1, v=0.3",.75,.25),
 ("haploid_viability_selection_frequency","p=0.4, w1=2, w2=1",4/7,1.4),
 ("one_way_migrant_pool_mixture","p=0.2, q=0.8, m=0.5",.5),
 ("harmonic_effective_size_two_generations","N1=20, N2=60",30),
 ("neutral_diploid_pair_coalescence","Ne=100",.005,200),
 ("infinite_alleles_mutation_drift_approx","Ne=100, mu=0.0025",.5,.5),
 ("jukes_cantor_pair_distance","p=0.375",.75*math.log(2)),
 ("kimura_two_parameter_substitution_distance","P=0.1, Q=0.2",-.75*math.log(.6)),
 ("strict_two_lineage_clock","d=0.4, r=0.1 Hz",2),
 ("chao1_bias_corrected_richness","S=20, f1=5, f2=4",22),
 ("chapman_closed_population_estimator","M=9, n=9, k=4",19),
 ("rarefaction_species_presence_probability","N=10, c=2, k=3",8/15),
 ("whittaker_multiplicative_beta_diversity","gamma=30, alpha=10",3),
 ("two_stage_ecological_energy_transfer","E0=100 J, e1=0.5, e2=0.2",10,.1),
 ("binary_branching_lineage_extinction","p=0.75",1/3,1.5),
 ("two_site_mwc_equilibrium_occupancy","a=1, c=0.5, L=2",7/17,8/17),
 ("ideal_two_step_molecular_motor","d=4 nm, k1=2 Hz, k2=6 Hz",1.5,6e-9),
 ("geometric_independent_site_occupancy","n=4, p=0.5",.0625,.9375,1),
)

def options(value):
    if not value:return ("-1","0","1")
    return tuple(format(x,".15g") for x in (.63*value,value,1.37*value,1.8*value))

class ScienceR29(unittest.TestCase):
    def test_independent_model_coverage_and_declared_dimensions(self):
        by_name={m.name:m for m in MODELS}
        self.assertEqual(len(MODELS),54)
        self.assertEqual((len(PHYSICS),len(CHEMISTRY),len(BIOLOGY)),(18,18,18))
        self.assertEqual(set(by_name),{r[0] for r in CASES})
        self.assertEqual(len(by_name),len(CASES))
        for m in MODELS:
            for role in (*m.inputs.values(),*(o[0] for o in m.outputs.values())):
                with self.subTest(model=m.name,role=role.names[0]):
                    unit=physical_unit(role.si)
                    self.assertIsNotNone(unit)
                    self.assertEqual(unit.dimensions,role.dimensions)

    def test_all_outputs_and_candidate_independence(self):
        table={m.name:m for m in MODELS}
        count=0
        for name,given,*expected in CASES:
            m=table[name]
            self.assertEqual(len(m.outputs),len(expected),name)
            for (out,(role,_,_)),value in zip(m.outputs.items(),expected):
                count+=1
                query=m.headers[0]+" with "+given+". Find "+role.names[0]+" in "+role.si+"."
                cs=options(value)
                with self.subTest(model=name,output=out):
                    proof=solve(query,cs)
                    self.assertEqual(len(proof),1,(query,cs,proof))
                    self.assertEqual(proof[0][0],1)
                    self.assertTrue(math.isclose(proof[0][2],value,rel_tol=1e-9,abs_tol=0),proof)
                    rev=solve(query,cs[::-1])
                    self.assertEqual(rev[0][0],len(cs)-2)
                    self.assertEqual(rev[0][2:],proof[0][2:])
                    self.assertEqual(solve(query,(cs[1],cs[1],cs[2])),())
        self.assertEqual(count,83)

    def test_invalid_scope_units_sign_support_duplicate_and_ambiguity(self):
        rows=(
            ("uniform annular cylinder moment of inertia about central symmetry axis with m=2 kg, a=2 m, b=1 m. Find axial moment of inertia in kg m^2.",("5","10")),
            ("ideal conical pendulum uniform rotation with angle measured from vertical with L=1 m, g=10 m/s^2, theta=100 deg. Find rotation period in s.",("1","2")),
            ("steady plane Couette Newtonian fluid with zero pressure gradient and one moving wall with eta=2 Pa s, v=3 m/s, h=2 kg, A=4 m^2. Find shear stress magnitude in Pa.",("3","2")),
            ("steady plane Couette Newtonian fluid with zero pressure gradient and one moving wall with eta=2 Pa s, v=3 m/s, h=2 m, A=4 m^2, A=4 m^2. Find shear stress magnitude in Pa.",("3","2")),
            ("steady plane Couette Newtonian fluid with zero pressure gradient and one moving wall with eta=2 Pa s, v=3 m/s, h=2 m. Find shear stress magnitude in Pa.",("3","2")),
            ("plane Couette fluid with eta=2 Pa s, v=3 m/s, h=2 m, A=4 m^2. Find shear stress magnitude in Pa.",("3","2")),
            ("ideal concerted Monod Wyman Changeux two equivalent sites with dimensionless ligand activities with a=1, c=0.5, L=2, x=9. Find mean fractional ligand occupancy.",("0.4","0.5")),
            ("binary equilibrium two phase region with composition measured in mass fractions with x=0.8, xa=0.2, xb=0.6. Find phase beta mass fraction.",("0.5","1.5")),
            ("ideal stoichiometrically balanced bifunctional step growth chain number average model without cyclization with p=1. Find number average degree of polymerization.",("5","10")),
            ("ideal dilute symmetric monovalent electrolyte Debye screening with equal concentrations of each ion with er=0, T=300 K, c=1 mol/m^3. Find Debye screening length in m.",("1e-9","2e-9")),
            ("abundance based bias corrected Chao1 species richness estimate with S=20, f1=15, f2=10. Find estimated total species richness.",("22","30")),
            ("closed population two occasion Chapman capture recapture estimator with equal detection with M=9, n=9, k=10. Find estimated population size.",("8","10")),
            ("Kimura two parameter nucleotide substitution distance with equal base frequencies with P=0.6, Q=0.2. Find corrected substitutions per site.",("0.5","1")),
            ("uniform sampling without replacement from finite assemblage with one focal species with N=10, c=2.5, k=3. Find probability focal species is represented.",("0.5","1")),
            ("neutral deterministic two allele population with bidirectional mutation each generation with u=0, v=0. Find stationary first allele frequency.",("0","1")),
            ("ideal single lifetime Perrin fluorescence anisotropy with isotropic rotational diffusion with r0=-0.3, t=2 ns, phi=2 ns. Find observed steady state anisotropy.",("-0.15","0.15")),
            ("multiplicative Whittaker beta diversity from pooled and mean local richness with gamma=30.5, alpha=10. Find multiplicative beta diversity.",("3.05","3")),
            ("independent spin one half magnetic two state thermal equilibrium with specified positive splitting frequency with f=1e15 Hz, T=1 K. Find higher to lower state occupation ratio.",("0","1")),
            ("abstract chain of independent equally occupied molecular sites with fixed count with n=10000, p=0.1. Find probability all sites occupied.",("0","1")),
        )
        for query,choices in rows:
            with self.subTest(query=query):
                self.assertEqual(solve(query,choices),())

    def test_question_first_and_scientific_composition(self):
        from nanodora.scientific_model_routes_r29 import (
            find_scientific_question_first_r29 as natural,
            find_composite_scientific_r29 as chain,
        )
        natural_rows=(
            ("What is the terminal speed in m/s for a steady opposing quadratic fluid drag with positive net driving force with net driving force of 100 N and fluid density of 2 kg/m^3 and drag coefficient of 0.5 and frontal area of 2 m^2?",10),
            ("What is the phase beta mass fraction for a binary equilibrium two phase region with composition measured in mass fractions with overall solute mass fraction of 0.4 and phase alpha solute mass fraction of 0.2 and phase beta solute mass fraction of 0.6?",.5),
        )
        for q,v in natural_rows:
            with self.subTest(query=q):
                cs=options(v)
                self.assertEqual(natural(q,cs)[0][0],1)
                self.assertEqual(natural(q,cs[::-1])[0][0],2)
                self.assertEqual(natural(q[:-1]+" and an unrelated observation?",cs),())
        q=("Chained physical model: stage A: abstract chain of independent equally occupied molecular sites with fixed count with n=4,p=0.5; "
           "stage B: two sequential ecological trophic transitions with fixed fractional transfer efficiencies with first transfer efficiency = stage A output probability at least one occupied site; "
           "E0=100 J,e2=0.5. Find stage B final trophic energy in J.")
        cs=options(46.875)
        self.assertEqual(chain(q,cs)[0][0],1)
        self.assertEqual(chain(q,cs[::-1])[0][0],2)
        self.assertEqual(chain(q.replace("first transfer efficiency =","initial trophic energy ="),cs),())

    def test_valid_boundary_conditions(self):
        rows=(
            ("random ideal binary lattice substitution with independent occupations with x=1. Find molar configurational entropy of mixing in J/mol/K.",0),
            ("abstract independent generation branching lineage with either zero or two descendants with p=0.5. Find eventual lineage extinction probability.",1),
            ("classical independent permanent electric dipoles in a uniform field with dimensionless field energy with x=0. Find mean orientation cosine.",0),
            ("uniform sampling without replacement from finite assemblage with one focal species with N=10, c=3, k=10. Find probability focal species is represented.",1),
            ("binary equilibrium two phase region with composition measured in mass fractions with x=0.3, xa=0.8, xb=0.2. Find phase beta mass fraction.",5/6),
            ("ideal single lifetime Perrin fluorescence anisotropy with isotropic rotational diffusion with r0=-0.2, t=2 ns, phi=2 ns. Find observed steady state anisotropy.",-0.1),
            ("plane light wave incident on perfect mirror with angle from surface normal with I=200 W/m^2, theta=90 deg. Find normal radiation pressure in Pa.",0),
            ("binary vapor liquid equilibrium with composition independent relative volatility of component one to two with alpha=1e-70, x=1. Find component one vapor mole fraction.",1),
            ("deterministic haploid two type viability selection before reproduction with p=0.4, w1=0, w2=1. Find post selection type A frequency.",0),
            ("abstract chain of independent equally occupied molecular sites with fixed count with n=100, p=1e-20. Find probability at least one occupied site.",1e-18),
        )
        for q,v in rows:
            with self.subTest(query=q):
                cs=options(v)
                proof=solve(q,cs)
                self.assertEqual(proof[0][0],1)
                self.assertTrue(math.isclose(proof[0][2],v,rel_tol=1e-12,abs_tol=0))

if __name__=="__main__":
    unittest.main()
