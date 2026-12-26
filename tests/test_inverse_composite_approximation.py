# SPDX-License-Identifier: Apache-2.0
"""Synthetic closure, stage typing and relative-error tests."""
import math,unittest
from fractions import Fraction as F
from nanodora.inverse_physical_models import find_inverse_physical_models as inv,_POWERS,_NONLINEAR,_attempt
from nanodora.composite_physical_models import find_composite_physical_models as comp
from nanodora.approximation_regime_models import find_approximation_regime_models as approx
from nanodora.physical_model_registry import SCALAR_MODELS
from nanodora.scientific import _expansion_proof

C=299792458.;K=1.380649e-23;G=6.67430e-11;eps=8.8541878188e-12

class InverseCompositeApproximation(unittest.TestCase):
    def check(self,reader,q,choices,i):
        p=reader(q,choices)
        self.assertEqual(len(p),1,(q,p))
        self.assertEqual(p[0][0],i,(q,p))
        self.assertEqual(reader(q,choices[::-1]),((len(choices)-1-i,*p[0][1:]),))
        self.assertEqual(reader(q,[choices[i],choices[i]]),())
        self.assertIsNotNone(_expansion_proof(q,tuple(choices),readers=((reader,"closure"),),verify_order=True))
    def numeric(self,reader,q,value):
        vals=[value*.6,value,value*1.4] if value else [-1.,0.,1.]
        choices=[f"{x:.9g}" for x in vals]
        self.check(reader,q,choices,1)

    def test_all_homogeneity_certificates_against_original_operations(self):
        # Independent physical states, deliberately away from zero, equal
        # endpoints, singular choices and approximation limits. Ordered in
        # each original model's input declaration.
        fixtures={
          "series_lc_resonance":(0.2,1e-4),
          "double_slit_paraxial":(500e-9,1e-3,1.),
          "spherical_blackbody_flux":(1e8,5000.,1e12),
          "infinite_well_stationary_state":(9.11e-31,1e-9,2.),
          "infinite_well_energy_transition":(9.11e-31,1e-9,1.,2.),
          "laminar_poiseuille_pipe":(1.,1.,.01,100.),
          "one_dimensional_steady_conduction":(.1,2.,30.,.5),
          "steady_fick_plane":(2e-9,.01,1.,100.,10.),
          "unbiased_brownian_diffusion":(2e-9,3.,3.),
          "hookean_axial_rod":(.001,2e11,2.,100.),
          "closed_thin_cylindrical_pressure_vessel":(1e6,.5,.01),
          "ideal_gas_isothermal":(2.,300.,.01,.03),
          "ideal_gas_isochoric":(2.,12.,300.,400.),
          "ideal_gas_isobaric":(2.,12.,300.,400.),
          "dalton_ideal_mixture":(1.,2.,300.,.01),
          "zero_temperature_fermi_gas":(1e25,9.11e-31),
          "equilibrium_photon_gas":(300.,),
          "quantum_harmonic_oscillator_level":(1e12,2.),
          "rayleigh_circular_aperture":(500e-9,.1),
          "thin_film_one_phase_reversal":(1.5,500e-9,2.),
          "thin_film_zero_phase_reversal":(1.5,500e-9,2.),
          "fabry_perot_cavity":(1.5,.1,.8),
          "electron_debye_length":(1e15,300.),
          "cold_electron_plasma":(1e15,),
          "circular_capillary":(1000.,.001,.07,.3,10.),
          "laplace_spherical_droplet":(.001,.07),
          "laplace_spherical_soap_bubble":(.001,.07),
          "isotropic_elastic_waves":(1000.,6e6,3e6),
          "euler_column_buckling":(2e11,1e-8,1.,2.),
          "finite_amplitude_simple_pendulum":(1.,10.,.4),
          "physical_pendulum_small_oscillation":(2.,1.,10.,1.),
          "synchronous_orbital_radius":(5e24,1000.),
          "newtonian_tidal_gradient":(5e24,1e7,1.),
          "rectangular_channel_critical_depth":(10.,10.),
          "gravity_tank_small_orifice":(1.,.01,5.,10.),
          "debye_low_temperature_heat_capacity":(10.,300.,2.),
          "maxwell_boltzmann_distinct_speeds":(300.,5e-26),
          "rutherford_differential_cross_section":(4e-21,1e-18,.7),
          "single_carrier_hall_bar":(1e20,-1e-19,2.,1.,.01),
          "drude_dc_conductivity":(1e20,1e-19,1e-30,1e-12),
          "lossless_line_distributed_parameters":(1e-10,4e-7),
          "quarter_wave_transformer":(50.,200.),
          "skin_effect_good_conductor":(1e6,1.,5.8e7),
          "point_electric_dipole":(1e-9,1.,.4),
          "uniform_parallel_plate_capacitor":(1.,.001,2.,10.),
          "vacuum_plane_wave_intensity":(100.,),
          "normal_incidence_radiation_pressure":(100.,.5),
          "wiedemann_franz_electronic_conduction":(1e6,300.),
          "single_carrier_uniform_drift":(1e20,-1e-19,1.,2.),
          "uniform_field_velocity_selector":(1000.,.1),
        }
        models={m.name:m for m in SCALAR_MODELS}
        self.assertEqual(set(fixtures),set(_POWERS))
        for name,outputs in _POWERS.items():
            model=models[name];state=dict(zip(model.inputs,fixtures[name]))
            for output,rules in outputs.items():
                op=model.outputs[output][2]
                base=float(op(state))
                self.assertTrue(math.isfinite(base) and base!=0,(name,output,base))
                for text in rules.split():
                    key,raw=text.split(":");exponent=F(raw)
                    with self.subTest(model=name,output=output,unknown=key):
                        for factor in (.8,1.25):
                            changed={**state,key:state[key]*factor}
                            z=float(op(changed))
                            self.assertTrue(math.isclose(z/base,factor**float(exponent),rel_tol=1e-10),(name,output,key,z/base,factor**float(exponent)))
                        known=dict(state);original=known.pop(key)
                        recovered=_attempt(model,key,output,known,base,exponent)
                        self.assertIsNotNone(recovered,(name,output,key))
                        self.assertTrue(math.isclose(recovered[0],original,rel_tol=1e-8),(name,output,key,recovered,original))

    def test_inverse_certificates_and_examples(self):
        registry={m.name:m for m in SCALAR_MODELS}
        for name,outputs in _POWERS.items():
            model=registry[name]
            for output,rules in outputs.items():
                self.assertIn(output,model.outputs)
                for text in rules.split():
                    key,power=text.split(":")
                    self.assertIn(key,model.inputs)
                    self.assertIn(model.inputs[key].domain,("positive","nonnegative"))
        for name,outputs in _NONLINEAR.items():
            for output,keys in outputs.items():
                self.assertIn(output,registry[name].outputs)
                self.assertTrue(set(keys)<=registry[name].inputs.keys())
        cases=[
          ("Consider an ideal LC oscillator. The capacitance is 1 uF and observed period is 0.006283185307 s. Find inductance in H.",1.),
          ("Consider a Carnot engine. Its hot temperature is 600 K and efficiency is 0.5. Find cold temperature in K.",300.),
          ("Consider a Carnot heat pump. Cold temperature=300 K and COP=4. Find hot temperature in K.",400.),
          ("Consider an ideal RC circuit charging from zero voltage. It has resistance of 100 ohm, capacitance of 1 mF, voltage of 10 V and observed capacitor voltage of 6.321205588 V. Determine elapsed time in s.",.1),
          ("An ideal RC discharge through a resistor with resistance=100 ohm, initial capacitor voltage=10 V, elapsed time=0.1 s, observed capacitor voltage=3.678794412 V. Find capacitance in F.",.001),
          ("Consider a stationary normal shock in calorically perfect ideal gas. Heat capacity ratio=1.4 and pressure ratio=4.5. Find upstream Mach number.",2.),
          ("A Fermi-Dirac occupation model has chemical potential=0.1 eV, temperature=300 K, occupation=0.5. Find state energy in eV.",.1),
          ("A diffraction limited circular aperture with wavelength=500 nm, angular resolution=6.1e-7 rad. Find aperture diameter in m.",1.),
          ("A one-dimensional steady heat conduction through a homogeneous planar slab has thickness=1 m, thermal conductivity=2 W/m/K, temperature difference=10 K, heat flow rate=40 W. Find area in m^2.",2.),
          ("A cold unmagnetized electron plasma with plasma frequency=8980 Hz. Find electron number density in m^-3.",1e6),
          ("A spherical droplet Laplace pressure with surface tension=0.072 N/m and pressure difference=144 Pa. Find radius in m.",.001),
          ("A lossless quarter wave impedance transformer with Z0=50 ohm, transformer impedance=100 ohm. Find load resistance in ohm.",200.),
          ("A vacuum plane electromagnetic wave intensity model with average intensity=1 W/m^2. Find peak electric field amplitude in V/m.",math.sqrt(2/(eps*C))),
          ("A crossed uniform perpendicular electric magnetic velocity selector with electric field magnitude=1000 V/m, selected speed=10000 m/s. Find magnetic field in T.",.1),
        ]
        # Resolve the exact explicit scope phrases and registry label names.
        cases[8]=(cases[8][0].replace("one-dimensional steady heat conduction through a homogeneous planar slab","homogeneous planar slab in one-dimensional steady heat conduction"),cases[8][1])
        cases[9]=(cases[9][0].replace("8980 Hz",f"{math.sqrt(1e6*(1.602176634e-19)**2/(eps*9.1093837139e-31))/(2*math.pi):.10g} Hz"),cases[9][1])
        cases[12]=(cases[12][0].replace("vacuum plane electromagnetic wave intensity model","sinusoidal plane electromagnetic wave in vacuum"),cases[12][1])
        for q,v in cases:
            with self.subTest(q=q):self.numeric(inv,q,v)

    def test_composite(self):
        q="Consider a composite physical model: Stage A: ideal RC circuit charging from zero voltage with resistance=100 ohm, capacitance=1 mF, elapsed time=0.1 s, voltage=10 V. Stage B: ideal fully dielectric filled parallel plate capacitor with plate area=1 m^2, plate separation=1 mm, relative permittivity=2; voltage comes from stage A's capacitor voltage. Find stage B stored energy in J."
        self.numeric(comp,q,eps*2*(10*(1-math.exp(-1)))**2/(2*.001))
        q2="Consider a chained physical model: Stage A: binary ideal gas mixture with n1=1 mol, n2=1 mol, T=300 K, V=0.01 m^3. Stage B: closed-end thin-walled cylindrical pressure vessel with radius=0.5 m, thickness=1 cm; gauge pressure uses stage A output total pressure. Find stage B hoop stress in Pa."
        self.numeric(comp,q2,2*8.31446261815324*300/.01*.5/.01)
        q3="A composite physical model: Stage A: cold unmagnetized electron plasma with n=1e20 m^-3. Stage B: thermal photon mode with temperature=300 K; frequency comes from stage A's plasma frequency. Stage C: Fermi-Dirac occupation model with chemical potential=0 eV, temperature=300 K; state energy uses stage B output mean thermal energy. Find stage C occupation."
        w=math.sqrt(1e20*(1.602176634e-19)**2/(eps*9.1093837139e-31))/(2*math.pi)
        energy=6.62607015e-34*w/math.expm1(6.62607015e-34*w/(K*300))
        self.numeric(comp,q3,1/(math.exp(energy/(K*300))+1))
        for malformed in (
            q.replace("stage A's capacitor voltage","stage A's stored energy"),
            q.replace("stage A's capacitor voltage","stage B's capacitor voltage"),
            q.replace("voltage comes from","voltage=10 V; voltage comes from"),
            q.replace("Find stage B stored energy","Find stage A stored energy"),
            q.replace("relative permittivity=2","relative permittivity=2 and dielectric loss unknown"),
        ):
            self.assertEqual(comp(malformed,["1","2","3"]),(),malformed)

    def test_approximation_quantitative(self):
        beta=.6;v=beta*C
        cases=[
          ("A small-angle sine approximation with angle=30 deg. Find relative error.",math.pi/3-1),
          ("A paraxial tangent approximation with angle=45 deg. Find relative error.",1-math.pi/4),
          ("A small-angle simple pendulum period approximation with amplitude=90 deg. Find relative error.",1-math.pi/(2*1.8540746773013719)),
          (f"A nonrelativistic kinetic energy approximation with speed={v} m/s. Find relative error.",.28),
          (f"A nonrelativistic momentum approximation with speed={v} m/s. Find relative error.",.2),
          (f"A first-order longitudinal recession Doppler approximation with speed={v} m/s. Find relative error.",.2),
          ("A weak field Schwarzschild photon frequency approximation with M=5e24 kg, r=1 m. Find relative error.",(1-G*5e24/(C*C))/math.sqrt(1-2*G*5e24/(C*C))-1),
          ("A Boltzmann approximation to Fermi Dirac occupation with E=1e-21 J, mu=0 J, T=100 K. Find relative error.",math.exp(-1e-21/(K*100))),
          ("A Boltzmann approximation to Bose Einstein occupation with E=1e-21 J, mu=0 J, T=100 K. Find relative error.",math.exp(-1e-21/(K*100))),
          ("A leading Stirling factorial approximation with n=3. Find relative error.",1-math.sqrt(6*math.pi)*(3/math.e)**3/6),
          ("A Poisson approximation to binomial event probability with n=10, p=0.1, x=1. Find relative error.",abs(math.exp(-1)/(.9**9)-1)),
          ("A far-field axial dipole approximation to two opposite point charges with separation ratio=1. Find relative error.",.4375),
          ("A small-angle Rayleigh angular resolution approximation with wavelength=100 nm, aperture diameter=1 um. Find relative error.",1-.122/math.asin(.122)),
          ("A first-order exponential approximation with argument=1. Find relative error.",1-2/math.e),
          ("A first-order logarithm approximation with argument=1. Find relative error.",1/math.log(2)-1),
          ("A Reynolds number regime check with fluid density=1000 kg/m^3, speed=1 m/s, characteristic length=0.1 m, viscosity=1 Pa s. Find dimensionless number.",100),
          ("A Mach number regime check with speed=100 m/s, sound speed=300 m/s. Find dimensionless number.",1/3),
          ("A Knudsen number regime check with mean free path=1 um, characteristic length=1 mm. Find dimensionless number.",.001),
          ("A Biot number regime check with heat transfer coefficient=10 W/m^2/K, characteristic length=0.01 m, thermal conductivity=1 W/m/K. Find dimensionless number.",.1),
          ("A thermal Peclet number regime check with speed=1 m/s, characteristic length=0.01 m, thermal diffusivity=0.001 m^2/s. Find dimensionless number.",10),
        ]
        for q,v in cases:
            with self.subTest(q=q):self.numeric(approx,q,v)

    def test_qualitative_threshold_and_rejection(self):
        q="Consider a small-angle sine approximation with angle=30 deg, relative error tolerance=5%. Is the approximation within the stated tolerance?"
        self.check(approx,q,["yes","no"],0)
        self.check(approx,q.replace("5%","1%"),["yes","no"],1)
        q="For a Mach number regime check with flow speed=100 m/s, sound speed=300 m/s, threshold=0.3. Is the criterion within the specified threshold?"
        self.check(approx,q,["yes","no"],1)
        for q in (
          "A small-angle sine approximation with angle=30 deg. Is the approximation within tolerance?",
          "A nonrelativistic momentum approximation with speed=4e8 m/s. Find relative error.",
          "A Poisson approximation to binomial event probability with n=10, p=0.1, x=1.5. Find relative error.",
        ):self.assertEqual(approx(q,["yes","no","0.1"]),())
        for q in (
          "A Carnot engine with hot temperature=600 K, efficiency=2. Find cold temperature in K.",
          "A reversible isothermal ideal gas process with T=300 K, V1=10 L, V2=10 L, observed work done by gas=0 J. Find amount of gas in mol.",
          "A diffraction limited circular aperture with wavelength=500 nm, D=1 m, angular resolution=6.1e-7 rad. Find aperture diameter in m.",
          "An ideal RC circuit charging from zero voltage with resistance=100 ohm, capacitance=1 mF, voltage=10 V, capacitor voltage=10 V. Find elapsed time in s.",
        ):self.assertEqual(inv(q,["0","1","2"]),(),q)

if __name__=="__main__":unittest.main()
