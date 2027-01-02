# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic engineering/science observations; no benchmark data."""
import math
import unittest
try:
    from nanodora.scientific_natural_r34 import MODELS, D, find_scientific_natural_r34
except ModuleNotFoundError:
    from scientific_natural_r34 import MODELS, D, find_scientific_natural_r34

pi=math.pi
c=299792458.
h=6.62607015e-34
g=6.67430e-11
k=1.380649e-23
r=8.31446261815324
sigma=5.670374419e-8
eps=8.8541878188e-12
mu=1.25663706212e-6
# Inputs and expected SI values are independent fixtures, not calls to the
# implementation functions. Each model and every registered output is tested.
CASES={
 'torsional_oscillator':(['1 kg m^2','4 N m'],{'period':pi,'frequency':1/pi}),
 'fixed_axis_angular_motion':(['2 rad/s','-1 rad/s^2','3 s'],{'omega':-1,'theta':1.5}),
 'rotational_second_law':(['2 kg m^2','-6 N m'],{'alpha':-3}),
 'rolling_solid_sphere':(['5 kg','2 m/s'],{'energy':14,'rotational':4}),
 'rolling_uniform_disk':(['4 kg','3 m/s'],{'energy':27,'rotational':9}),
 'parallel_axis':(['1 kg m^2','2 kg','50 cm'],{'inertia':1.5}),
 'series_ideal_springs':(['30 N/m','60 N/m'],{'k':20}),
 'parallel_ideal_springs':(['30 N/m','60 N/m'],{'k':90}),
 'static_friction_limit':(['100 N','0.2'],{'f':20}),
 'sliding_flat_friction':(['100 N','25%','2 m'],{'w':-50,'f':25}),
 'projectile_flat_range':(['10 m/s','30 deg','10 m/s^2'],{'x':8.660254037844386,'t':1,'h':1.25}),
 'spherical_body_mean_density':(['8 kg','1 m'],{'density':6/pi}),
 'gravity_two_masses':(['10 kg','20 kg','2 m'],{'force':50*g,'potential':-100*g}),
 'orbital_energy':(['1e22 kg','100 km','12 kg'],{'e':-6e17*g,'k':6e17*g}),
 'geostationary_radius':(['1e20 kg','1000 s'],{'r':(g*1e26/(4*pi*pi))**(1/3)}),
 'small_strain_poisson':(['0.001','0.25'],{'transverse':-0.00025}),
 'linear_elastic_shear':(['10 GPa','-0.002'],{'t':-20e6}),
 'linear_elastic_moduli':(['3 GPa','0.25'],{'shear':1.2e9,'bulk':2e9}),
 'elastic_energy_volume':(['2 GPa','2 MPa','1 m^3'],{'e':1000}),
 'pipe_poiseuille':(['1 Pa s','1 cm','2 m','8 kPa','1000 kg/m^3'],{'q':pi*5e-6,'v':0.05}),
 'darcy_pressure_drop':(['0.02','100 m','0.1 m','1000 kg/m^3','2 m/s'],{'p':40000}),
 'steady_mass_flow':(['1000 kg/m^3','0.02 m^2','3 m/s'],{'q':60,'qv':0.06}),
 'dynamic_to_kinematic_viscosity':(['1 mPa s','1000 kg/m^3'],{'nu':1e-6}),
 'ideal_hydraulic_power':(['200 kPa','2 L/s'],{'w':400}),
 'laminar_couette':(['0.8 Pa s','2 m/s','20 cm'],{'tau':8}),
 'capillary_rise':(['0.05 N/m','60 deg','1000 kg/m^3','1 mm','10 m/s^2'],{'h':0.005}),
 'young_laplace_drop':(['0.05 N/m','1 cm'],{'p':10}),
 'young_laplace_bubble':(['0.05 N/m','1 cm'],{'p':20}),
 'plane_wall_conduction':(['2 W/(m K)','5 m^2','0.2 m','10 K'],{'w':500,'resistance':.02}),
 'cylindrical_wall_conduction':(['1 W/(m K)','2 m','1 cm','2 cm','20 K'],{'w':80*pi/math.log(2),'resistance':math.log(2)/(4*pi)}),
 'newton_steady_convection':(['5 W/(m^2 K)','2 m^2','-10 K'],{'w':-100}),
 'lumped_cooling':(['100 J/K','5 W/(m^2 K)','2 m^2','400 K','300 K','10 s'],{'temp':300+100/math.e,'tau':10}),
 'gray_surface_net_radiation':(['0.5','2 m^2','400 K','300 K'],{'w':sigma*17.5e9}),
 'latent_energy':(['2 kg','100 kJ/kg'],{'q':200000}),
 'ideal_gas_molecular_speed':(['300 K','30 g/mol'],{'vrms':math.sqrt(30000*r),'mean':math.sqrt(80000*r/pi),'mode':math.sqrt(20000*r)}),
 'thermal_diffusivity':(['2 W/(m K)','1000 kg/m^3','2 kJ/kg/K'],{'diff':1e-6}),
 'uniform_wire_resistance':(['2e-8 Ω m','10 m','2 mm^2'],{'r':0.1}),
 'voltage_divider':(['12 V','2 Ω','4 Ω'],{'out':8,'current':2}),
 'thevenin_load':(['12 V','2 ohm','4 ohm'],{'i':2,'v':8,'p':16}),
 'maximum_power_transfer':(['12 V','3 ohm'],{'p':12}),
 'ideal_transformer_voltage':(['100','25','120 V'],{'u':30}),
 'ideal_transformer_current':(['100','25','2 A'],{'i':8}),
 'ideal_rl_step':(['10 V','5 Ω','2 H','0.4 s'],{'i':2*(1-1/math.e),'tau':.4}),
 'ideal_rl_decay':(['4 A','5 Ω','2 H','0.4 s'],{'current':4/math.e,'e':16/math.e**2}),
 'capacitor_current':(['2 m^2','1 mm'],{'c':2000*eps}),
 'capacitor_dielectric':(['3','2 m^2','1 mm'],{'c':6000*eps}),
 'solenoid_inductance':(['100','1 m^2','10 m'],{'l':1000*mu}),
 'uniform_field_flux':(['2 T','3 m^2','60 deg'],{'f':3}),
 'faraday_uniform_rate':(['20','1 Wb','2 Wb','4 s'],{'v':-5,'magnitude':5}),
 'coulomb_point_pair':(['2 nC','-3 nC','1 m'],{'f':6e-18/(4*pi*eps),'u':-6e-18/(4*pi*eps)}),
 'point_charge_field':(['-1 nC','2 m'],{'v':-0.5e-9/(4*pi*eps),'e':-0.25e-9/(4*pi*eps)}),
 'magnetic_dipole_loop':(['2 A','3 m^2','1 T','30 deg'],{'torque':3,'energy':-3*math.sqrt(3)}),
 'stretched_string_wave':(['10 N','0.1 kg/m'],{'v':10}),
 'closed_pipe_harmonic':(['2 m','320 m/s','3'],{'f':120}),
 'open_pipe_harmonic':(['2 m','320 m/s','3'],{'f':240}),
 'beat_frequency':(['100 Hz','102 Hz'],{'f':2}),
 'snell_refraction':(['1','2','30 deg'],{'theta':math.asin(.25)}),
 'normal_fresnel':(['1','2'],{'reflection':1/9,'transmission':8/9}),
 'brewster_angle':(['1','2'],{'theta':math.atan(2)}),
 'polarizer_malus':(['40 W/m^2','60 deg'],{'i':10}),
 'diffraction_grating_order':(['2 um','500 nm','2'],{'a':pi/6}),
 'double_slit_small_angle':(['500 nm','1 mm','2 m'],{'s':.001}),
 'rayleigh_limit':(['500 nm','0.05 m'],{'a':1.22e-5}),
 'optical_wavelength_medium':(['500 THz','1.5'],{'w':c/(750e12),'v':c/1.5}),
 'wien_peak':(['5000 K'],{'l':2.897771955e-3/5000}),
 'stellar_bolometric_flux':(['100 W','2 m'],{'f':100/(16*pi)}),
 'stellar_radius_blackbody':(['1000 W','300 K'],{'r':math.sqrt(1000/(4*pi*sigma*300**4))}),
 'annual_parallax':(['1 arcsec'],{'d':149597870700*648000/pi}),
 'astronomical_magnitude':(['100 W/m^2','1 W/m^2'],{'dm':-5}),
 'special_relativity_time':(['179875474.8 m/s','4 s'],{'t':5}),
 'special_relativity_energy':(['2 kg','179875474.8 m/s'],{'energy':2.5*c*c,'kinetic':.5*c*c}),
 'photoelectric_maximum_energy':(['1e15 Hz','1e-19 J'],{'k':5.62607015e-19}),
 'ideal_particle_box':(['1e-30 kg','1 nm','1'],{'e':h*h/(8e-48)}),
 'boltzmann_two_levels':(['0 J','300 K'],{'ratio':1,'probability':.5}),
 'ideal_electrolytic_charge_balance':(['192970.66424662002 C','2'],{'n':1}),
 'two_solutes_concentration':(['2 mol','3 mol','5 L'],{'c':1000}),
 'molar_mass_from_density':(['1 kg/m^3','300 K','100 kPa'],{'m':.003*r}),
 'gas_molar_heat_cv':(['2 mol','10 K'],{'u':30*r}),
 'adiabatic_gas_ideal':(['100 kPa','300 K','4 L','1 L','1.5'],{'p':800000,'temp':600}),
 'standard_error':(['6','9'],{'se':2}),
 'normal_probability':(['10','2','10'],{'upper':.5,'lower':.5}),
 'binomial_point_probability':(['4','.5','2'],{'p':.375}),
 'independent_or_probability':(['3','.5'],{'p':.875}),
 'bayes_binary_abstract':(['.25','.8','.2'],{'post':4/7}),
 'expected_binary_payoff':(['.25','10','2'],{'mean':4,'var':12}),
 'mixture_mean_variance':(['.5','3','5','1','2'],{'mean':4,'var':2.5}),
 'binary_markov_stationary':(['.2','.6'],{'first':.75,'second':.25}),
 'finite_population_one_step':(['10','20','3','5'],{'first':12,'second':18}),
}

D_MAP={m.name:m for m in MODELS}

def choices(value,u):
    a=value*1.7 if value else -1.3
    b=value*0.6 if value else 0.7
    return tuple(f'{v:.14g} {u}' for v in (a,value,b))

class ScienceR44Regression(unittest.TestCase):
    def test_model_inventory(self):
        self.assertEqual(set(CASES),set(D_MAP))
        self.assertEqual(len(D_MAP),len(MODELS))
        for m in MODELS:
            v,e=CASES[m.name]
            self.assertEqual(len(v),len(m.fields),m.name)
            self.assertEqual(set(e),set(m.outputs),m.name)

# Use individual test methods per output for a visible count and regression
# isolation; each tests question-first ordering, body-first ordering, field
# reorder, reversed answer order and exact independently expected quantity.
def make_output_test(name,key,expected):
    model=D_MAP[name]; values=CASES[name][0]
    unit=D[model.outputs[key].role.dimension].si
    alias=model.outputs[key].role.names[0]
    clauses=[f'{role.names[0]} is {value}' for role,value in zip(model.fields.values(),values)]
    def fn(self):
        options=choices(expected,unit)
        question=f'A {model.domains[0]} has '+', '.join(clauses)+f'. Calculate {alias} in {unit}.'
        hit=find_scientific_natural_r34(question,options)
        self.assertTrue(hit,question)
        i,law,derived,u,trace=hit[0]
        self.assertEqual(i,1,question)
        self.assertEqual(law,'natural_r34:'+name+':'+key)
        self.assertEqual(u,unit)
        self.assertTrue(math.isclose(derived,expected,rel_tol=1e-8,abs_tol=0.0) if expected else abs(derived)<1e-10,(law,derived,expected))
        rotated=(options[1],options[2],options[0])
        self.assertEqual(find_scientific_natural_r34(question,rotated),((0,law,derived,u,trace),))
        back=f'What is {alias} in {unit} for a {model.domains[0]} with '+ ' and '.join(reversed(clauses))+'?'
        self.assertEqual(find_scientific_natural_r34(back,options)[0][:4],(1,law,derived,u))
    return fn

for name,(_,outputs) in CASES.items():
    for key,expected in outputs.items():
        setattr(ScienceR44Regression,'test_'+name+'_'+key,make_output_test(name,key,expected))

# Two extra independent judgments for each computed role: numeric sign and
# strict comparison to an explicitly given compatible threshold.
def make_relation_test(name,key,expected,kind):
    model=D_MAP[name]; values=CASES[name][0]
    unit=D[model.outputs[key].role.dimension].si
    alias=model.outputs[key].role.names[0]
    clauses=[f'{role.names[0]} of {value}' for role,value in zip(model.fields.values(),values)]
    def fn(self):
        body=f'A {model.domains[0]} has '+', '.join(clauses)+'. '
        if kind=='sign':
            goal=f'Determine the sign of {alias}.'
            options=('positive','negative','zero')
            expected_index=0 if expected>0 else 1 if expected<0 else 2
        else:
            threshold=2*expected if expected else 1
            goal=f'Determine the relation of {alias} to {threshold:.14g} {unit}.'
            options=('greater than','less than','equal to')
            expected_index=0 if expected>threshold else 1
        hit=find_scientific_natural_r34(body+goal,options)
        self.assertTrue(hit,body+goal)
        i,law,derived,u,trace=hit[0]
        self.assertEqual(i,expected_index,goal)
        self.assertEqual(law,'natural_r34:'+name+':'+key+':relation')
        self.assertEqual(u,'relation')
        self.assertEqual(find_scientific_natural_r34(body+goal,tuple(reversed(options))),((2-i,law,derived,u,trace),))
    return fn
for _name,(_,outputs) in CASES.items():
    for _key,_expected in outputs.items():
        for _kind in ('sign','threshold'):
            setattr(ScienceR44Regression,'test_relation_'+_kind+'_'+_name+'_'+_key,make_relation_test(_name,_key,_expected,_kind))

class ScienceR44GuardTests(unittest.TestCase):
    def test_relation_boolean(self):
        q='An unloaded voltage divider made of two series ideal resistors has input voltage 12 V, upper resistance 2 Ω, lower resistance 4 Ω. Determine whether output voltage is at least 8 V.'
        hit=find_scientific_natural_r34(q,('yes','no'))
        self.assertEqual(hit[0][0],0)
        self.assertEqual(hit[0][2:4],('true','relation'))
    def test_relation_near_equality_abstains(self):
        q='An unloaded voltage divider made of two series ideal resistors has input voltage 12 V, upper resistance 2 Ω, lower resistance 4 Ω. Determine the relation of output voltage to 8.0000000000001 V.'
        self.assertEqual(find_scientific_natural_r34(q,('less than','greater than','equal')),())
    def test_relation_wrong_dimension(self):
        q='An unloaded voltage divider made of two series ideal resistors has input voltage 12 V, upper resistance 2 Ω, lower resistance 4 Ω. Determine whether output voltage is at least 8 A.'
        self.assertEqual(find_scientific_natural_r34(q,('yes','no')),())
    def test_exact_zero_trig(self):
        q='A planar loop in a spatially uniform magnetic field has magnetic flux density 2 T, loop area 1 m^2, angle between field and area normal 90 deg. Determine the sign of magnetic flux.'
        self.assertEqual(find_scientific_natural_r34(q,('positive','zero','negative'))[0][0],1)
    def test_units_with_mixed_display(self):
        question='A steady one dimensional conduction through a homogeneous plane wall has thermal conductivity of 2 W/(m K), wall area of 5 m^2, wall thickness of 20 cm and temperature difference of 10 K. What is heat transfer rate in kW?'
        hit=find_scientific_natural_r34(question,('0.3','0.5','0.7'))
        self.assertEqual(hit[0][0],1)
    def test_statement_and_field_order(self):
        question='Consider a linear thevenin equivalent source connected to a resistive load. Load resistance = 4 Ω; open circuit voltage = 12 V; internal resistance = 2 Ω. What is load power?'
        self.assertEqual(find_scientific_natural_r34(question,('16 W','6 W','32 W'))[0][0],0)
    def test_affine_temperature(self):
        question='A lumped thermal mass with constant ambient temperature and thermal conductance has thermal capacitance 100 J/K, areal heat transfer coefficient 5 W/(m^2 K), surface area 2 m^2, initial temperature 100 °C, ambient temperature 25 °C and elapsed time 0 s. What is final temperature in °C?'
        self.assertEqual(find_scientific_natural_r34(question,('95','100','105'))[0][0],1)
    def test_unicode_and_si_prefix(self):
        question='A uniform ohmic wire at fixed temperature has electrical resistivity of 2e-8 Ω·m, wire length 10 m, cross-sectional area 2 mm². Compute wire resistance.'
        self.assertEqual(find_scientific_natural_r34(question,('100 mΩ','50 mΩ','200 mΩ'))[0][0],0)
    def test_missing_role(self):
        self.assertEqual(find_scientific_natural_r34('A voltage divider made of two series ideal resistors has input voltage 10 V. Find output voltage.',('5 V','10 V')),())
    def test_wrong_dimension(self):
        self.assertEqual(find_scientific_natural_r34('A uniform ohmic wire at fixed temperature has electrical resistivity 2e-8 Ω m, wire length 1 s, cross sectional area 2 mm^2. Find resistance.',('0.01 Ω','1 Ω')),())
    def test_unknown_condition(self):
        self.assertEqual(find_scientific_natural_r34('A uniform ohmic wire at fixed temperature has electrical resistivity 2e-8 Ω m, wire length 1 m, cross sectional area 2 mm^2, temperature changes drastically. Find resistance.',('0.01 Ω','1 Ω')),())
    def test_duplicate_role(self):
        self.assertEqual(find_scientific_natural_r34('A uniform ohmic wire at fixed temperature has electrical resistivity 2e-8 Ω m, wire length 1 m, wire length 2 m, cross sectional area 2 mm^2. Find resistance.',('0.01 Ω','1 Ω')),())
    def test_ambiguous_choices(self):
        self.assertEqual(find_scientific_natural_r34('A uniform ohmic wire at fixed temperature has electrical resistivity 2e-8 Ω m, wire length 10 m, cross sectional area 2 mm^2. Find resistance.',('0.1 Ω','100 mΩ','1 Ω')),())
    def test_absent_required_display_units(self):
        self.assertEqual(find_scientific_natural_r34('A uniform ohmic wire at fixed temperature has electrical resistivity 2e-8 Ω m, wire length 10 m, cross sectional area 2 mm^2. Find resistance.',('0.1','0.2','1')),())
    def test_turbulent_scope(self):
        self.assertEqual(find_scientific_natural_r34('A steady fully developed laminar newtonian flow in a circular pipe has dynamic viscosity 0.001 Pa s, internal radius 1 m, pipe length 1 m, pressure drop 8 kPa and mass density 1000 kg/m^3. Find mean flow speed.',('1 m/s','2 m/s')),())
    def test_odd_harmonic_guard(self):
        self.assertEqual(find_scientific_natural_r34('An ideal pipe open at one end and closed at the other has pipe length 2 m and speed of sound 320 m/s and harmonic number 2. Find harmonic frequency.',('80 Hz','160 Hz')),())
    def test_impossible_geometry(self):
        self.assertEqual(find_scientific_natural_r34('A steady radial conduction through a homogeneous hollow cylinder has thermal conductivity 2 W/(m K), cylinder length 1 m, inner radius 3 cm, outer radius 2 cm, temperature difference 5 K. Find thermal resistance.',('1 K/W','2 K/W')),())
    def test_total_internal_reflection(self):
        self.assertEqual(find_scientific_natural_r34('A planar interface between two homogeneous lossless optical media has incident refractive index 2, transmitted refractive index 1 and incidence angle 60 deg. Find refraction angle.',('30 deg','60 deg')),())
    def test_invalid_probability(self):
        self.assertEqual(find_scientific_natural_r34('A binomial distribution with independent identical bernoulli trials has number of trials 4, success probability 1.5, specified number of successes 2. Find point probability.',('0.2','0.5')),())
    def test_empty_prior(self):
        self.assertEqual(find_scientific_natural_r34('An abstract binary observation problem with known prior and conditional probabilities has prior probability of first state .5, observation probability given first state 0, observation probability given second state 0. Find posterior probability of first state.',('0.2','0.5')),())
    def test_superluminal_invalid(self):
        self.assertEqual(find_scientific_natural_r34('An inertial clock moving relative to an inertial observer in flat spacetime has relative speed 400000 km/s and proper time interval 4 s. Find observer time interval.',('4 s','10 s')),())
    def test_noninteger_count(self):
        self.assertEqual(find_scientific_natural_r34('An ideal transformer with sinusoidal steady state excitation has primary turns 2.2, secondary turns 1, primary rms voltage 10 V. Find secondary rms voltage.',('5 V','10 V')),())
    def test_malformed_choice(self):
        self.assertEqual(find_scientific_natural_r34('An unloaded voltage divider made of two series ideal resistors has input voltage 12 V, upper resistance 2 ohm, lower resistance 4 ohm. Find output voltage.',('8 V','possibly 4 V')),())
    def test_unstated_subject(self):
        self.assertEqual(find_scientific_natural_r34('A wall has thermal conductivity 2 W/(m K), wall area 5 m^2, wall thickness 20 cm and temperature difference 10 K. Find heat transfer rate.',('500 W','250 W')),())

if __name__=='__main__':unittest.main()
