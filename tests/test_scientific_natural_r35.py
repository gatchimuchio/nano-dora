"""Independent synthetic R45 science contracts, without evaluation data."""
import math
import unittest
from nanodora import scientific_natural_r35 as sci
CASES={
    'angular_impulse': ([12, 3],36),
    'linear_impulse_uniform': ([-4, 3],-12),
    'angular_momentum_rigid': ([3, -4],-12),
    'angular_momentum_conserved': ([4, 2, 3],6),
    'uniform_rod_center_inertia': ([3, 4],4),
    'uniform_rectangular_plate_inertia': ([12, 3, 4],25),
    'solid_cylinder_axial_inertia': ([2, 3],9),
    'hollow_sphere_inertia': ([3, 2],8),
    'center_mass_two_point_axis': ([2, -1, 1, 2],0),
    'reduced_mass_two': ([3, 6],2),
    'instantaneous_rotary_power': ([4, 5],20),
    'balanced_lever_load': ([30, 4, 2],60),
    'moment_couple': ([20, 0.3],6),
    'mechanical_efficiency_work': ([200, 120],0.6),
    'body_accel_plane': ([10, 0.5235987755982988],5),
    'body_accel_slide': ([10, 0, 0.2],-2),
    'banked_turn_speed': ([4, 10, 0],0),
    'friction_horizontal_turn': ([10, 10, 0.25],5),
    'accelerated_elevator_apparent_weight': ([5, 10, -2],40),
    'atwood_ideal': ([3, 1, 10],5),
    'symmetric_two_support_beam_reaction': ([4, 10, 1],7.5),
    'spring_series_mass_period': ([2, 4, 4],6.283185307179586),
    'damped_oscillation_critical': ([4, 9],12),
    'viscous_oscillator_ratio': ([4, 9, 6],0.5),
    'underdamped_frequency': ([10, 0.6],8),
    'underdamped_amplitude_ratio': ([2, 0.5],0.36787944117144233),
    'quality_factor_damped': ([10, 1],62.83185307179586),
    'resonance_bandwidth': ([500, 5],100),
    'rect_section_second_moment': ([0.02, 0.06],3.6e-07),
    'circle_section_second_moment': ([0.1],4.908738521234052e-06),
    'annular_section_second_moment': ([0.12, 0.08],8.168140899333462e-06),
    'rect_section_modulus': ([0.2, 0.3],0.003),
    'beam_pure_bending_stress': ([100, 0.01, 1e-06],1000000.0),
    'bending_radius': ([200000000000.0, 1e-05, 2000],1000),
    'cantilever_end_deflection': ([100, 2, 200000000000.0, 1e-05],0.00013333333333333334),
    'cantilever_uniform_deflection': ([100, 2, 200000000000.0, 1e-05],5e-05),
    'simply_supported_center_deflection': ([100, 2, 200000000000.0, 1e-05],8.333333333333334e-06),
    'simply_supported_uniform_deflection': ([100, 2, 200000000000.0, 1e-05],5.208333333333334e-06),
    'beam_center_moment': ([100, 4],100),
    'beam_uniform_moment': ([100, 4],50),
    'circular_shaft_torsion_angle': ([100, 2, 80000000000.0, 1e-06],0.0025),
    'circular_shaft_torsion_stress': ([100, 0.05, 1e-06],5000000.0),
    'shaft_polar_moment': ([0.1],9.817477042468103e-06),
    'elastic_euler_buckling': ([200000000000.0, 1e-06, 2],493480.2200544679),
    'radius_gyration_section': ([0.01, 4e-06],0.02),
    'volumetric_bulk_strain': ([1000000000.0, 1000000.0],0.001),
    'uniaxial_strain_energy_density': ([200000000000.0, 0.001],100000.0),
    'safety_factor_static': ([250000000.0, 125000000.0],2),
    'thin_hoop_stress_abstract': ([1000, 1, 0.01],100000),
    'rotor_angular_work': ([10, -2],-20),
    'bernoulli_elevation_change': ([100000, 1000, 4, 2, 10, 1],96000),
    'pitot_speed': ([105000, 100000, 1000],3.1622776601683795),
    'dynamic_pressure': ([1000, 3],4500),
    'kinetic_energy_fluid_head': ([10, 10],5),
    'pressure_fluid_head': ([20000, 1000, 10],2),
    'torricelli_efflux': ([5, 10],10),
    'minor_loss_head': ([2, 5, 10],2.5),
    'pump_shaft_power': ([1000, 0.02, 10, 20, 0.8],5000),
    'hydraulic_turbine_power': ([1000, 0.02, 10, 20, 0.8],3200),
    'laminar_fanning_factor': ([1000],0.064),
    'fluid_froude': ([10, 10, 2.5],2),
    'fluid_mach': ([300, 340],0.8823529411764706),
    'fluid_weber': ([1000, 2, 0.001, 0.05],80),
    'prandtl_number': ([1e-06, 2e-07],5),
    'peclet_thermal': ([0.2, 0.01, 1e-06],2000),
    'schmidt_number': ([1e-06, 2e-09],500),
    'nusselt_number': ([100, 0.02, 0.5],4),
    'biot_number': ([50, 0.01, 5],0.1),
    'fourier_number': ([1e-06, 100, 0.01],1),
    'grashof_number_thermal': ([10, 0.001, 20, 0.1, 1e-05],2000000.0),
    'rayleigh_number': ([2000000.0, 0.7],1400000.0),
    'stefan_number': ([2000, 10, 200000.0],0.1),
    'thermal_resistance_series': ([0.2, 0.3],0.5),
    'thermal_resistance_parallel': ([2, 3],1.2),
    'thermal_flux_wall': ([2, -10, 0.1],-200),
    'spherical_thermal_resistance': ([2, 0.1, 0.2],0.1989436788648692),
    'thermal_contact_layer': ([0.002, 0.1],0.02),
    'convective_film_resistance': ([50, 0.2],0.1),
    'heat_exchanger_lmtd': ([40, 20],28.85390081777927),
    'heat_exchange_capacity_rate': ([0.2, 4200],840),
    'heat_exchanger_effectiveness': ([2000, 100, 40],0.5),
    'mass_specific_gas_constant': ([0.028],296.94509350547315),
    'gas_mayer_cv': ([1000, 280],720),
    'gas_ratio_specific_heats': ([1000, 800],1.25),
    'ideal_gas_speed_of_sound': ([1.4, 300, 300],354.96478698597696),
    'isentropic_stagnation_temp': ([300, 200, 1000],320),
    'isentropic_stagnation_pressure': ([100000.0, 1, 1.4],189292.91587378542),
    'gas_specific_internal_energy_change': ([2, 700, -20],-28000),
    'gas_enthalpy_change': ([2, 1000, 20],40000),
    'polytropic_boundary_work': ([100000, 0.01, 400000, 0.005, 2],-1000),
    'ideal_gas_entropy_state': ([1, 700, 300, 300, 600, 0.1, 0.1],485.2030263919617),
    'incompressible_entropy_change': ([2, 1000, 300, 600],1386.2943611198905),
    'entropy_generation_reservoirs': ([1200, 600, 300],2),
    'entropy_isolated_mixing_two': ([100, 300, 100, 600],11.77830356563835),
    'isothermal_compressibility': ([2000000000.0],5e-10),
    'thermal_expansion_volume': ([0.001, 0.0003, 20],6e-06),
    'thermally_restrained_axial_stress': ([200000000000.0, 1e-05, 50],-100000000.0),
    'compression_ratio_otto': ([4, 1.5],0.5),
    'brayton_ideal_efficiency': ([4, 2],0.5),
    'diesel_ideal_efficiency': ([4, 2, 2],0.625),
    'inductive_reactance': ([0.01, 100],6.283185307179586),
    'capacitive_reactance': ([0.001, 100],1.5915494309189535),
    'series_rl_phase': ([3, 3],0.7853981633974483),
    'series_rc_phase': ([3, 3],-0.7853981633974483),
    'series_rlc_power_factor': ([3, 6, 2],0.6),
    'series_rlc_current_rms': ([10, 3, 6, 2],2),
    'series_rlc_resonance_q': ([2, 0.04, 0.01],1),
    'series_rlc_bandwidth': ([2, 0.1],3.183098861837907),
    'ac_real_power': ([100, 5, 0.8],400),
    'ac_apparent_power': ([100, 5],500),
    'ac_reactive_power': ([100, 5, 0.5235987755982988],250),
    'three_phase_balanced_power': ([100, 10, 1],1732.0508075688772),
    'three_phase_star_voltage': ([400],230.94010767585033),
    'three_phase_delta_current': ([10],17.32050807568877),
    'power_factor_from_power': ([80, 100],0.8),
    'parallel_rl_impedance': ([3, 4],2.4),
    'parallel_rc_impedance': ([6, 8],4.8),
    'parallel_rlc_admittance': ([3, 6, 2],5),
    'dc_current_divider': ([6, 2, 4],4),
    'dc_internal_terminal_voltage': ([12, 0.2, 5],11),
    'internal_loss_power': ([0.2, 5],5),
    'wheatstone_bridge_ratio': ([2, 3, 4],6),
    'capacitor_parallel_energy': ([0.001, 0.002, 10],0.15),
    'capacitor_series_total_voltage': ([0.001, 0.002, 0.01],15),
    'equalization_capacitors': ([0.001, 12, 0.002, 3],6),
    'equalization_energy_loss': ([0.001, 12, 0.002, 3],0.027),
    'rc_step_current': ([10, 1000, 0.001, 1],0.0036787944117144234),
    'rc_energy_remaining': ([10, 1000, 0.001, 0.5],0.018393972058572117),
    'rl_step_voltage': ([12, 3, 3, 1],4.414553294057308),
    'mutual_inductance_coupled': ([0.004, 0.009, 0.5],0.003),
    'coupled_series_aiding': ([0.004, 0.009, 0.003],0.019),
    'coupled_series_opposing': ([0.004, 0.009, 0.003],0.007),
    'magnetic_reluctance_linear': ([0.1, 0.001, 0.01],10000),
    'magnetic_flux_circuit': ([100, 2, 10000],0.02),
    'magnetic_energy_density': ([0.2, 0.001],20),
    'electric_energy_density': ([2e-11, 100000],0.1),
    'dielectric_displacement': ([2e-11, 50000],1e-06),
    'parallel_plate_field_uniform': ([20, 0.01],2000),
    'current_density_wire': ([2, 2e-06],1000000.0),
    'ohmic_current_density': ([2000, -4],-8000),
    'electric_drift_speed': ([100, 1e+20, 1e-19],10),
    'mobility_drift': ([0.002, 500],1),
    'hall_voltage_single_carrier': ([2, 0.1, 1e+20, 1e-19, 0.01],2),
    'electric_dipole_torque': ([2e-08, 1000, 1.5707963267948966],2e-05),
    'electric_dipole_energy': ([2e-08, 1000, 0],-2e-05),
    'magnetic_dipole_energy': ([0.4, 0.5, 0],-0.2),
    'standing_string_mode': ([20, 2, 3],15),
    'string_linear_mass_density': ([40, 20],0.1),
    'wave_angular_frequency': ([2],12.566370614359172),
    'wave_wavenumber': ([2],3.141592653589793),
    'group_velocity_linear_dispersion': ([20, 4],5),
    'phase_difference_path': ([0.25, 1],1.5707963267948966),
    'power_wave_string': ([0.1, 10, 0.01, 20],0.01),
    'acoustic_intensity_plane': ([2, 1.2, 340],0.00980392156862745),
    'acoustic_pressure_level': ([0.02, 2e-05],60),
    'acoustic_intensity_level': ([1e-06, 1e-12],60),
    'sound_level_incoherent_sum': ([60, 60],63.01029995663981),
    'normal_acoustic_reflection': ([1, 3],0.25),
    'sound_echo_distance': ([340, 0.1],17),
    'doppler_approaching_both': ([400, 340, 40, 20],480),
    'doppler_separating_both': ([400, 340, 40, 20],336.8421052631579),
    'transmission_line_wave_velocity': ([4e-07, 1e-10],158113883.00841898),
    'transmission_line_characteristic_impedance': ([4e-07, 1e-10],63.245553203367585),
    'transmission_line_load_reflect': ([50, 100],0.3333333333333333),
    'waveguide_standing_ratio': ([0.5],3),
    'paraxial_mirror_focal_length': ([0.4],0.2),
    'thin_lens_optical_power': ([0.5],2),
    'thin_lensmaker_symmetric': ([1.5, 0.2],0.2),
    'thin_lenses_contact': ([2, -1],1),
    'separated_thin_lenses_power': ([2, 3, 0.1],4.4),
    'telescope_angular_magnification': ([1, 0.05],20),
    'microscope_objective_magnification': ([0.01, 0.15],-15),
    'prism_thin_deflection': ([1.5, 0.02],0.01),
    'prism_minimum_deviation': ([1.5, 0.2],0.1006310863017168),
    'fiber_numerical_aperture': ([1.5, 1.4],0.5385164807134504),
    'fiber_v_number': ([2e-06, 0.1, 1e-06],1.2566370614359172),
    'converging_focal_ratio': ([0.2, 0.05],4),
    'airy_disk_detector_radius': ([5e-07, 4],2.44e-06),
    'optical_resolution_grating': ([2, 600],1200),
    'fabry_perot_fsr': ([0.5, 1],299792458),
    'optical_path_length': ([1.5, 0.2],0.3),
    'photometry_point_illuminance': ([100, 2, 0],25),
    'escape_speed_newtonian': ([1e+20, 1000000.0],115.53614153155712),
    'kepler_period_elliptical': ([1e+20, 1000000.0],76908.97201971823),
    'elliptical_orbit_vis_viva': ([1e+20, 1000000.0, 1000000.0],81.69638914909275),
    'elliptical_orbit_apsides': ([10, 0.2],8),
    'orbital_specific_angular_momentum': ([100, 4, 0],20),
    'weak_field_grav_redshift': ([1e+24, 10000000.0],7.426160269945883e-11),
    'astronomical_hubble_local': ([2.3e-18, 3e+23],690000),
    'cosmological_redshift_wavelength': ([5e-07, 1],1e-06),
    'astronomical_redshift_ratio': ([6e-07, 5e-07],0.2),
    'luminosity_ratio_from_magnitude': ([-2.5],10),
    'stellar_brightness_total_flux': ([0, 0],-0.752574989159953),
    'blackbody_planck_frequency_peak': ([300],17636777270592.14),
    'blackbody_radiation_energy_density': ([300],6.128243933088758e-06),
    'photon_number_from_beam': ([1e-06, 100000000000000.0],15091901796421.52),
    'compton_scattered_wavelength': ([1e-10, 1.5707963267948966],1.0242631023858e-10),
    'hydrogen_bohr_level': ([2],-5.449680902758868e-19),
    'hydrogen_bohr_transition': ([2, 1],1.6349042708276604e-18),
    'quantum_harmonic_energy': ([100000000000000.0, 2],2.636429542489995e-20),
    'quantum_harmonic_level_spacing': ([100000000000000.0],1.0545718176461565e-20),
    'heisenberg_minimum_momentum_uncertainty': ([1e-09],5.272859088230782e-26),
    'relativistic_momentum': ([2, 179875474.8],449688687),
    'relativistic_rest_energy': ([1e-06],89875517873.68176),
    'relativistic_length_contraction': ([10, 179875474.8],8),
    'relativistic_velocity_collinear': ([149896229, 149896229],239833966.4),
    'relativistic_doppler_longitudinal': ([100000000000000.0, 179875474.8],50000000000000.0),
    'composition_mass_fraction': ([2, 3],0.4),
    'composition_molality': ([0.2, 0.5],0.4),
    'composition_mass_concentration': ([0.001, 0.002],0.5),
    'molarity_from_mass_fraction': ([0.1, 1000, 0.05],2000),
    'molality_from_mass_fraction': ([0.2, 0.05],5),
    'ideal_gas_number_density': ([100000.0, 300],2.41432350534664e+25),
    'van_der_waals_compressibility': ([100000.0, 0.02, 300],0.8018157002848402),
    'two_state_equilibrium_vanthoff': ([2, 300, 600, 0],2),
    'reaction_delta_cp_enthalpy': ([10000, 20, 300, 500],14000),
    'chemical_activity_idealized': ([100, 0.8, 1000],0.08),
    'chemical_potential_activity': ([1000, 300, 1],1000),
    'nernst_abstract_cell': ([0.5, 300, 2, 1],0.5),
    'standard_cell_k': ([0, 300, 2],1),
    'binding_two_state_kd': ([100, 0.2],400),
    'abstract_partition_mass_balance': ([1, 0.002, 0.001, 2],0.5),
    'gibbs_phase_rule': ([2, 3],1),
    'thermo_mixture_ideal_entropy': ([1, 1],11.526292643287958),
    'spectroscopy_transmittance_absorbance': ([0.01, 1],2),
    'spectroscopy_absorbance_transmittance': ([2],0.01),
    'radiometry_integrating_dose': ([2, 100],200),
    'fick_steady_flux': ([1e-09, 20, 0.01],-2e-06),
    'mass_transfer_steady_flux': ([0.0001, 20],0.002),
    'first_order_efolding_time': ([0.2],5),
    'first_order_fraction_elapsed_time': ([0.2, 1],0),
    'catalyst_turnover_number_observed': ([2, 0.001],2000),
    'catalyst_turnover_frequency_observed': ([0.001, 0.0002],5),
    'calibration_affine_readout': ([4, 2, -1],7),
    'uncorrelated_sum_uncertainty': ([3, 4],5),
    'correlated_difference_uncertainty': ([3, 4, 0.5],3.605551275463989),
    'uncertainty_product_relative': ([0.03, 0.04],0.05),
    'quantization_uniform_uncertainty': ([1],0.2886751345948129),
    'expanded_uncertainty': ([0.5, 2],1),
    'inverse_variance_estimator': ([10, 1, 20, 2],12),
    'inverse_variance_standard_error': ([3, 4],2.4),
}

def fmt(x,dim):
    return f"{x:.12g} {sci.D[dim].si}"

def scenario(m,vals):
    roles=tuple(m.fields.values())
    pieces=tuple(r.names[0]+" is "+fmt(v,r.dimension) for r,v in zip(roles,vals))
    out=m.outputs['result'].role
    domain=m.domains[0]
    return roles,pieces,out,domain

class SyntheticScienceR35(unittest.TestCase):
    def test_unique_model_registry(self):
        self.assertEqual(len(sci.MODELS),len(CASES))
        self.assertEqual(len({m.name for m in sci.MODELS}),len(CASES))
        self.assertGreaterEqual(len(CASES),200)

    def test_cross_role_consistency(self):
        failures=(
            ("A thin cylindrical membrane under small specified pressure difference with no longitudinal load calculation with pressure difference is 1 Pa, mean radius is 1 m, membrane thickness is 1 m. Calculate circumferential membrane stress in Pa.",("1 Pa","10 Pa")),
            ("A homogeneous hollow spherical shell in steady radial conduction with thermal conductivity is 10 W/(m K), inner radius is 2 m, outer radius is 1 m. Calculate thermal resistance in K/W.",("1 K/W","2 K/W")),
            ("An ideal nonrelativistic hydrogen atom in bohr energy model undergoing downward bound transition with initial principal quantum number is 1 1, final principal quantum number is 2 1. Calculate emitted photon energy in J.",("1e-18 J","2e-18 J")),
            ("A reversible ideal electrochemical cell with dimensionless reaction quotient with standard cell potential is 1 V, absolute temperature is 300 K, electron count is 0 1, reaction quotient is 1 1. Calculate reversible cell potential in V.",("1 V","2 V")),
            ("A closed ideal gas under quasistatic polytropic process with constant nonunity exponent with initial pressure is 100 Pa, initial volume is 2 m^3, final pressure is 10 Pa, final volume is 1 m^3, polytropic exponent is 2 1. Calculate work done by gas in J.",("180 J","190 J")),
            ("A system of two different hypotheses. Calculate a random goal.",("1 J","2 J")),
        )
        for i,(query,choices) in enumerate(failures):
            with self.subTest(query=query):
                if i<len(failures)-1:
                    matched=[]
                    for body,goal in sci.base.views(sci.base.norm(query).strip(' .?!')):
                        for m in sci.MODELS:
                            obs=sci.observed(body,m)
                            if obs is not None and sci.target(goal,m) is not None:
                                matched.append((m,obs))
                    self.assertEqual(len(matched),1)
                    m,obs=matched[0]
                    with self.assertRaises(ValueError):
                        m.outputs['result'].evaluate(obs[0])
                self.assertEqual(sci.find_scientific_natural_r35(query,choices),())

    def test_non_si_units_and_sign(self):
        # The exact recognized domain and role spellings are used below in
        # a separate model with SI-equivalent alternate units.
        m=next(m for m in sci.MODELS if m.name=='center_mass_two_point_axis')
        q="A "+m.domains[0]+" with first mass is 2000 g, first coordinate is -100 cm, second mass is 1000 g, second coordinate is 100 cm. Calculate center of mass coordinate in cm."
        got=sci.find_scientific_natural_r35(q,("-33.3333333333","33.3333333333"))
        self.assertEqual(len(got),1)
        self.assertEqual(got[0][0],0)
        q=q.split(". Calculate")[0]+". Determine sign of center of mass coordinate."
        got=sci.find_scientific_natural_r35(q,("positive","zero","negative"))
        self.assertEqual(len(got),1)
        self.assertEqual(got[0][0],2)


def register_case(m):
    def case(self):
        vals,want=CASES[m.name]
        roles,pieces,out,domain=scenario(m,vals)
        name=out.names[0]
        target=name+" in "+sci.D[out.dimension].si
        body=domain+" with "+", ".join(pieces)
        query=body+". Calculate "+target+"."
        ans=fmt(want,out.dimension)
        distract=fmt(want+(abs(want) or 1),out.dimension)
        choices=(ans,distract)
        got=m.outputs['result'].evaluate(dict(zip(m.fields,vals)))
        self.assertTrue(math.isclose(got,want,rel_tol=1e-7,abs_tol=1e-99),(got,want))
        proof=sci.find_scientific_natural_r35(query,choices)
        self.assertEqual(len(proof),1,(query,choices))
        self.assertEqual(proof[0][0],0)
        self.assertEqual(sci.find_scientific_natural_r35(query,choices[::-1]),((1,*proof[0][1:]),))
        # Question-first and observation-first input-order invariance.
        q2="What is "+target+" for a "+domain+" with "+", ".join(pieces[::-1])+"?"
        self.assertEqual(sci.find_scientific_natural_r35(q2,choices),proof)
        self.assertEqual(sci.find_scientific_natural_r35(query,(ans,ans)),())
        # A missing input, extraneous input, broken units and unparseable choice
        # must never be inferred using the answer candidates.
        q3=domain+" with "+", ".join(pieces[1:])+". Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r35(q3,choices),())
        q4=body+", unknown quantity is 5 impossible-unit. Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r35(q4,choices),())
        wrong=(roles[0].names[0]+" is 1 impossible-unit",*pieces[1:])
        q5=domain+" with "+", ".join(wrong)+". Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r35(q5,choices),())
        self.assertEqual(sci.find_scientific_natural_r35(query,(ans,"not a numerical answer")),())
        # Qualitative comparison produced from the computation independent of labels.
        reference=fmt(want+(abs(want) or 1),out.dimension)
        q6=body+". Determine the relation of "+name+" to "+reference+"."
        decision=sci.find_scientific_natural_r35(q6,('less than','greater than','equal to'))
        self.assertEqual(len(decision),1,q6)
        self.assertEqual(decision[0][0],0)
        self.assertEqual(sci.find_scientific_natural_r35(q6,('equal to','greater than','less than')),((2,*decision[0][1:]),))
    setattr(SyntheticScienceR35,'test_'+m.name,case)

for _model in sci.MODELS:register_case(_model)

if __name__=='__main__':unittest.main()
