"""Independent synthetic R46 relational science cases. No benchmark data."""
import math
import unittest
from nanodora import scientific_natural_r36 as sci
CASES={
    'specific_impulse_momentum': [4, 12, 3],
    'work_constant_aligned': [36, 12, 3],
    'work_constant_angle': [10, 10, 2, 1.0471975511965976],
    'parallel_force_component': [5, 10, 1.0471975511965976],
    'transverse_force_component': [5, 10, 0.5235987755982988],
    'two_force_resultant': [5, 3, 4, 1.5707963267948966],
    'specific_momentum_flow': [12, 3, 4],
    'two_body_elastic_collision_first': [-2, 1, 3, 4, 0],
    'two_body_inelastic_energy_loss': [8, 2, 2, 4, 0],
    'restitution_from_speeds': [0.5, 3, 6],
    'two_particle_cm_kinetic': [8, 2, 2, 3, 1],
    'uniform_rod_end_inertia': [4, 3, 2],
    'solid_sphere_diameter_inertia': [8, 5, 2],
    'thin_ring_central_inertia': [18, 2, 3],
    'rotation_transverse_disk': [9, 4, 3],
    'flat_plate_centroid_inertia_axis': [4, 12, 2],
    'solid_cylinder_transverse_inertia': [21, 12, 2, 3],
    'rolling_ring_kinetic': [18, 2, 3],
    'rolling_cylinder_kinetic': [27, 4, 3],
    'rotation_kinetic_difference': [16, 2, 3, 5],
    'simple_pendulum_small_amplitude': [3.141592653589793, 1, 4],
    'conical_pendulum_fixed_angle': [6.283185307179586, 4, 4],
    'spring_oscillator_energy_amplitude': [36, 8, 3],
    'spring_oscillator_velocity_at_position': [12, 9, 1, 5, 3],
    'physical_pendulum_period': [12.566370614359172, 16, 2, 2, 1],
    'two_spring_parallel_osc_period': [6.283185307179586, 4, 1, 3],
    'axial_bar_elongation': [0.002, 100, 2, 100000, 1],
    'axial_rod_linear_stiffness': [500, 1000, 2, 4],
    'cantilever_tip_stiffness': [0.75, 1000, 0.002, 2],
    'shear_strain_from_displacement': [0.001, 0.01, 10],
    'plane_stress_von_mises': [30, 30, 0, 0],
    'isotropic_3d_volume_strain': [0.003, 10000, 0.25, 10, 20, 30],
    'rectangular_section_first_moment': [18, 4, 3],
    'composite_symmetric_area_inertia': [100, 2, 3, 4],
    'rect_beam_max_shear': [6, 8, 2],
    'circular_beam_max_shear': [6, 9, 2],
    'torsion_solid_shaft_stress_radius': [0.3183098861837907, 4, 2],
    'grain_size_hall_petch': [120, 100, 40, 4],
    'engineering_true_strain': [0.6931471805599453, 1],
    'engineering_true_stress_before_necking': [120, 100, 0.2],
    'indentation_hardness_force_area': [20, 40, 2],
    'mixture_iso_strain_modulus': [170, 100, 200, 0.3],
    'mixture_iso_stress_modulus': [133.33333333333334, 100, 200, 0.5],
    'solid_void_fraction_density': [0.6, 1000, 2500],
    'solid_specific_modulus': [100, 1000, 10],
    'solid_longitudinal_rod_wave': [4, 1600, 100],
    'solid_shear_wave_speed': [3, 900, 100],
    'solid_p_wave_isotropic': [3, 500, 300, 100],
    'grain_boundary_area_specific': [300, 0.01],
    'surface_specific_sphere_powder': [6, 1000, 0.001],
    'surface_energy_creation': [6, 2, 3],
    'crystal_cubic_planar_spacing': [0.2, 0.4, 2],
    'crystal_cubic_miller_spacing': [1, 3, 1, 2, 2],
    'crystal_fcc_radius_lattice': [1.4142135623730951, 4],
    'crystal_bcc_radius_lattice': [1.7320508075688772, 4],
    'crystal_sc_density': [100, 0.0602214076, 1e-09],
    'crystal_bcc_density': [200, 0.0602214076, 1e-09],
    'crystal_fcc_density': [400, 0.0602214076, 1e-09],
    'binary_solid_rule_lever': [0.5, 0.4, 0.2, 0.6],
    'buoyancy_archimedes': [200, 1000, 10, 0.02],
    'floating_fraction': [0.5, 500, 1000],
    'steady_incompressible_continuity': [6, 3, 2],
    'coastline_mass_balance': [0.1, 0.001, 0.0005, 200],
    'stationary_water_column_loading': [200, 1000, 0.2],
    'river_discharge_width_depth': [30, 5, 2, 3],
    'darcy_groundwater_discharge': [0.1, 0.01, 100, 0.1],
    'darcy_intrinsic_conductivity': [1e-05, 1e-12, 1000, 10, 0.001],
    'groundwater_seepage_speed': [0.04, 0.01, 0.25],
    'water_table_transmissivity': [0.2, 0.01, 20],
    'hydrologic_residence_time': [50, 100, 2],
    'rainfall_volume': [2, 0.01, 200],
    'soil_water_volumetric_content': [0.2, 1.2, 1, 1000, 0.001],
    'soil_gravimetric_water_content': [0.2, 12, 10],
    'soil_degree_saturation': [0.6, 0.3, 0.5],
    'soil_bulk_mass_density': [1500, 3, 0.002],
    'soil_void_ratio': [0.6666666666666666, 0.4],
    'rock_strain_rate_observed': [0.0005, 0.001, 2],
    'geologic_stratum_pressure': [2500000, 2500, 10, 100],
    'isothermal_atmosphere_density_ratio': [0.9048374180359595, 10, 1000, 250, 400],
    'atmosphere_scale_height': [10000, 250, 400, 10],
    'geostrophic_wind_magnitude': [10, 0.001, 1, 0.0001],
    'coriolis_parameter_latitude': [0.0001, 0.0001, 0.5235987755982988],
    'rossby_number': [1, 10, 0.0001, 100000],
    'shallow_water_wave_speed': [10, 10, 10],
    'storm_water_area_runoff': [1, 0.5, 0.001, 2000],
    'seismic_time_distance': [20000, 4000, 5],
    'seismic_vp_vs_ratio_poisson': [0.1, 3, 2],
    'seismic_impedance': [2000, 1000, 2],
    'geodetic_area_spherical_patch': [2, 1000, 0.001, 0.002],
    'ocean_hydrostatic_mass': [1000, 10000, 10],
    'ocean_salinity_mass_mix': [0.035, 2, 0.03, 2, 0.04],
    'ocean_surface_fetch_time': [100, 1000, 10],
    'ideal_gas_mixture_partial_pressure': [40000, 100000, 2, 5],
    'ideal_gas_average_translational_energy': [6.2129205e-21, 300],
    'ideal_gas_monomolecular_energy_density': [300000, 200000],
    'ideal_gas_internal_energy_polyatomic': [12471.69392722986, 5, 2, 300],
    'intensive_extensive_heat_capacity': [800, 2, 400],
    'isobaric_energy_and_work': [500, 100, 200, 2],
    'ideal_gas_isothermal_work': [1728.9438964931937, 1, 300, 1, 2],
    'entropy_isothermal_reversible': [2, 600, 300],
    'entropy_gas_isothermal': [11.526292643287958, 2, 1, 2],
    'entropy_mixing_heat_capacities': [350, 1, 200, 3, 400],
    'free_energy_enthalpy_entropy': [400, 1000, 300, 2],
    'helmholtz_energy': [400, 1000, 300, 2],
    'enthalpy_state_definition': [400, 300, 20, 5],
    'closed_system_first_law': [6, 10, 4],
    'carnot_heat_engine_efficiency': [0.25, 400, 300],
    'carnot_refrigeration_cop': [3, 400, 300],
    'carnot_heat_pump_cop': [4, 400, 300],
    'heat_engine_rejected_heat': [60, 100, 0.4],
    'steady_radiant_power_emitter': [459.300327939, 0.5, 2, 300],
    'thermal_effusivity': [100, 2, 50, 100],
    'thermal_penetration_scale': [0.02, 0.0001, 4],
    'convective_time_constant': [10, 1, 400, 20, 2],
    'planck_radiance_rj_low_freq': [9.217075123442234e-26, 300, 1000000.0],
    'thermal_radiative_flux_balance': [992.315523325, 400, 300],
    'heat_exchange_series_layers': [1, 1, 2, 3, 2, 2],
    'mass_diffusion_length_scale': [0.02, 0.0001, 2],
    'mass_diffusion_rms_3d': [0.06, 0.0001, 6],
    'membrane_diffusive_resistance': [100, 0.01, 0.0001],
    'membrane_permeability_velocity': [0.02, 0.0001, 2, 0.01],
    'steady_molar_flux_gradient': [0.01, 0.001, 10],
    'chemical_beer_lambert_absorbance': [1, 2, 0.1, 5],
    'chemical_solution_mixing': [17.5, 10, 1, 20, 3],
    'amount_from_mass_molarmass': [2, 0.1, 0.05],
    'solute_particle_count': [6.02214076e+17, 1e-06],
    'mole_fraction_binary': [0.4, 2, 3],
    'binary_mixture_average_molar_mass': [0.03, 0.02, 0.04, 0.5],
    'ideal_solution_total_vapor_pressure': [160, 100, 200, 0.4],
    'ideal_solution_vapor_composition': [0.3333333333333333, 100, 200, 0.5],
    'ideal_dilute_osmotic_pressure': [24943.38785445972, 10, 300],
    'ideal_dilute_relative_vapor_lowering': [0.1, 100, 90],
    'equilibrium_constants_product': [15, 3, 5],
    'equilibrium_reversal': [0.25, 4],
    'equilibrium_gibbs_standard': [-1728.9438964931937, 300, 2],
    'reaction_gibbs_nonstandard': [1828.9438964931937, 100, 300, 2],
    'standard_reaction_enthalpy_entropy': [400, 1000, 2, 300],
    'reaction_equilibrium_at_equal_stoichiometry': [0.75, 3],
    'two_state_boltzmann_degeneracy': [0.7357588823428847, 2, 4.141947e-21, 300],
    'canonical_two_level_population': [0.2689414213699951, 4.141947e-21, 300],
    'ideal_equilibrium_number_density': [4.828647010693281e+21, 0.2, 100, 300],
    'partition_function_two_state': [1.3678794411714423, 4.141947e-21, 300],
    'canonical_f_energy': [-2.870978885078724e-21, 300, 2],
    'entropy_two_state_shannon': [9.569929616929079e-24, 0.5],
    'ideal_gas_mean_free_path': [0.0022507907903927655, 1e-09, 1e+20],
    'mean_free_path_knudsen': [0.1, 0.001, 0.01],
    'electric_series_wire_sheet_resistance': [10, 0.001, 0.0001],
    'electric_wire_slab_resistance': [25, 10, 5, 2],
    'power_resistive_heating': [40, 2, 10],
    'resistor_total_energy': [60, 2, 5, 3],
    'electric_charge_current_integral': [12, 3, 4],
    'electric_elementary_charge_count': [1.602176634e-13, 1000000.0],
    'capacitor_charge_voltage': [0.05, 0.01, 5],
    'capacitor_energy_charge': [0.05, 0.01, 0.001],
    'inductor_energy_current': [9, 2, 3],
    'inductor_voltage_derivative': [10, 2, 5],
    'capacitor_current_derivative': [0.01, 0.002, 5],
    'capacitor_areal_charge': [0.05, 0.01, 5],
    'capacitor_series_two': [1, 2, 2],
    'resistor_parallel_two': [2, 6, 3],
    'resistor_series_two': [9, 6, 3],
    'inductor_parallel_uncoupled_pair': [2, 6, 3],
    'rc_time_constant_linear': [0.2, 200, 0.001],
    'rc_discharge_voltage': [3.6787944117144233, 10, 100, 0.01, 1],
    'rc_charge_voltage': [6.321205588285577, 10, 100, 0.01, 1],
    'lc_resonant_frequency': [1.5915494309189535, 1, 0.01],
    'rcl_critical_damping': [20, 1, 0.01],
    'rlc_damped_frequency': [1.5182413931464207, 6, 1, 0.01],
    'passive_lossless_resonant_impedance_ratio': [15, 3, 5],
    'sine_rms_from_peak': [7.071067811865475, 10],
    'rms_current_from_peak': [7.071067811865475, 10],
    'impedance_series_resistance_reactance': [5, 3, 4],
    'impedance_phase_signed': [0.9272952180016122, 3, 4],
    'electric_flux_gauss_enclosed': [1, 8.8541878128e-12],
    'electric_field_single_sheet': [0.5, 8.8541878128e-12],
    'electric_field_line_charge': [0.5, 5.563250277239352e-11, 2],
    'potential_point_charge': [0.5, 1.1126500554478704e-10, 2],
    'electric_potential_energy_two_charges': [2, 1.1126500554478704e-10, 4, 2],
    'electric_potential_work': [-6, 2, -3],
    'electric_particle_acceleration': [6, 2, 3, 1],
    'magnetic_lorentz_perpendicular': [1.2, 2, 3, 0.2],
    'magnetic_circular_orbit_radius': [2, 1, 4, 2, 1],
    'cyclotron_frequency': [2, 6.283185307179586, 4, 2],
    'magnetic_wire_field': [4.000000002177503e-07, 2, 1],
    'magnetic_loop_center_field': [1.25663706212e-06, 2, 1],
    'magnetic_field_long_solenoid': [6.2831853106e-05, 100, 1, 2],
    'magnetic_toroidal_field': [1.0000000005443756e-05, 100, 1, 2],
    'magnetic_parallel_wires_force': [1.2000000006532508e-06, 2, 3, 1],
    'magnetic_field_magnetization_susceptibility': [10, 0.1, 100],
    'magnetic_flux_density_linear_material': [0.001, 1e-06, 1000],
    'plane_em_wave_field_ratio': [299.792458, 1e-06],
    'plane_em_wave_intensity': [13.272093639925355, 100],
    'radiation_pressure_absorbing': [1, 299792458],
    'radiation_pressure_reflecting': [1, 149896229],
    'photonic_momentum': [6.62607015e-28, 1e-06],
    'de_broglie_wavelength': [1e-06, 6.62607015e-28],
    'electron_volt_kinetic_change': [44721.359549995796, 1e-19, 10, 1e-27],
    'mirror_spherical_image': [3, 2, 6],
    'lens_real_image_magnification': [0.5, 3, 6],
    'image_height_magnification': [0.3, 3, 0.1],
    'optic_microscope_total_magnification': [200, 20, 10],
    'telescope_exit_pupil': [0.005, 0.1, 20],
    'telescope_light_gathering_ratio': [4, 0.4, 0.2],
    'critical_angle_total_internal_reflection': [0.5235987755982988, 2, 1],
    'wavelength_frequency_vacuum': [1, 299792458],
    'phase_velocity_period': [4, 2, 0.5],
    'optical_wavenumber_vacuum': [1000000.0, 1e-06],
    'frequency_shift_moving_reflector_slow': [6, 299792458, 3],
    'bragg_angle_first_order': [0.5235987755982988, 1e-10, 1e-10],
    'film_constructive_reflection_one_phase_flip': [1e-07, 4e-07, 1, 0],
    'double_slit_angular_fringe_scale': [0.0004, 4e-07, 0.001],
    'interference_intensity_two_equal': [6, 2, 1.0471975511965976],
    'interference_visibility': [0.6, 8, 2],
    'light_radiance_power_geometry': [0.002, 20, 0.1, 0.001],
    'luminous_flux_uniform_cone': [20, 100, 0.2],
    'luminous_efficacy_definition': [100, 1000, 10],
    'photometric_exposure': [1000, 200, 5],
    'small_angular_diameter_star': [0.0002, 1000000.0, 10000000000.0],
    'solar_equilibrium_temperature': [300, 1837.201311756, 0.0],
    'stellar_surface_gravity': [0.66743, 1000000000000.0, 10],
    'circular_orbit_speed_newtonian': [0.8169638914909275, 1000000000000.0, 100],
    'synchronous_spin_speed': [31.41592653589793, 10, 2],
    'orbital_elliptic_eccentricity_apsides': [0.5, 3, 1],
    'longitude_local_solar_time_difference': [7200, 0.5235987755982988, 86400],
    'spherical_horizon_distance': [6.6332495807108, 10, 2],
    'isotope_delta_definition': [20, 0.102, 0.1],
    'isotope_mixture_fraction': [0.5, 0.15, 0.2, 0.1],
    'hardy_weinberg_heterozygote': [0.375, 0.25],
    'hardy_weinberg_homozygote': [0.09, 0.3],
    'allele_frequency_diploid_counts': [0.5, 20, 60, 20],
    'heterozygote_observed_frequency': [0.3, 30, 100],
    'inbreeding_from_heterozygosity': [0.5, 0.2, 0.4],
    'genetic_variance_additive_heritability': [0.4, 2, 5],
    'ecological_shannon_binary': [0.6931471805599453, 0.5],
    'ecological_simpson_dominance_binary': [0.625, 0.25],
    'ecological_population_density': [2, 20, 10],
    'population_balance_demography': [107, 100, 10, 5, 3, 1],
    'population_relative_change': [-0.2, 100, 80],
    'population_intrinsic_rate_log_observed': [0.006931471805599453, 100, 200, 100],
    'population_continuous_exponential': [271.8281828459045, 100, 0.001, 1000],
    'population_logistic_state': [47.536688641867165, 25, 100, 0.001, 1000],
    'population_logistic_derivative': [0.5, 50, 100, 0.02],
    'population_exponential_doubling_interval': [69.31471805599453, 0.01],
    'basic_mark_recapture_lincoln_index': [100, 20, 25, 5],
    'mark_recapture_chapman': [99, 19, 29, 5],
    'sample_species_richness_density': [2, 10, 5],
    'biomass_density_observed': [2, 4, 2],
    'biomass_balance_net_primary_production': [0.0006, 0.001, 0.0004],
    'ecosystem_net_production': [0.0002, 0.001, 0.0008],
    'trophic_transfer_efficiency': [0.1, 0.0001, 0.001],
    'leaf_area_index_definition': [3, 15, 5],
    'canopy_light_attenuation': [0.36787944117144233, 2, 0.5],
    'respiration_quotient_observed': [0.8, 0.008, 0.01],
    'molecular_mass_from_reference_count': [0.0602214076, 1e-25],
    'microscopic_field_of_view_scale': [0.0001, 0.01, 100],
    'ecological_water_mass_fraction': [0.8, 5, 1],
    'mean_speed_two_unequal_segments': [4.5, 6, 3, 12, 6],
    'constant_accel_speed_displacement': [4, 2, 3, 2],
    'one_dimensional_displacement_from_velocity': [15, 2, 4, 5],
    'constant_velocity_relative_position': [-2, 10, 2, 5, 4],
    'circular_motion_accel_components': [5, 3, 4],
    'centripetal_rotation_frequency': [19.739208802178716, 2, 0.5],
    'centripetal_force_angular_speed': [96, 2, 3, 4],
    'torsion_strain_energy': [1, 10, 0.2],
    'spring_two_mass_frequency_reduced': [0.6366197723675814, 16, 2, 2],
    'stress_strain_axial_sign': [-200, 200000, -0.001],
    'plate_bending_flexural_rigidity_simple': [0.1, 1200, 0.1, 1],
    'beam_deflection_superposition': [0.007, 0.01, -0.003],
    'orifice_flow_ideal_composite': [1, 0.1, 10, 5],
    'series_porosity_mass_balance': [0.08, 0.1, 0.2],
    'incompressible_kinetic_head_pressure': [12, 10000, 1000, 2],
    'pressure_force_flat_area': [2000, 1000, 2],
    'viscous_shear_plane_motion': [4, 0.5, 8],
    'hydraulic_diameter_definition': [1.3333333333333333, 2, 6],
    'flow_kinetic_energy_rate': [25, 2, 5],
    'viscous_power_density': [18, 2, 3],
    'bulk_modulus_small_density_change': [1000, 1000000.0, 0.001],
    'thermal_heat_capacity_mix_components': [160, 2, 100, 3, 200],
    'enthalpy_sensible_latent_combined': [1400, 2, 100, 3, 400],
    'polytropic_pressure_state': [400, 100, 2, 1, 2],
    'thermal_radiation_entropy_flux': [2.04133479084, 300],
    'aqueous_electrolyte_ionic_strength_one_one': [10, 10, 10],
    'abstract_ionic_strength_three': [3, 1, 1, 2, 1, 3, -1],
    'ideal_gas_binary_mixture_density': [0.03, 0.02, 0.04, 0.5, 2494.338785445972, 300],
    'equilibrium_extent_isomerization': [3, 4, 3],
    'spectral_absorbance_mixture': [0.5, 0.2, 0.3],
    'electric_field_gradient_voltage_drop': [2, 100, 0.02],
    'inductance_energy_density_volume': [2, 200, 0.01],
    'charge_per_area_from_particle_density': [1.602176634e-07, 1000000000000.0],
    'drude_conductivity_single_carrier': [0.1, 1e+20, 1e-19, 0.01],
    'dielectric_relative_permittivity': [2, 1.77083756256e-11],
    'magnetic_relative_permeability': [2, 2.51327412424e-06],
    'dielectric_effective_series_layers': [2.6666666666666665e-11, 1, 2e-11, 1, 4e-11],
    'dielectric_effective_parallel_layers': [3.5e-11, 2e-11, 4e-11, 0.25],
    'magnetic_coenergy_linear_circuit': [3, 2, 3],
    'dielectric_loss_power': [0.3141592653589793, 50, 0.001, 10, 0.01],
    'light_transit_time_medium': [2, 299792458, 2],
    'optical_depth_transmission': [0.36787944117144233, 1],
    'effective_optical_depth_series': [3, 1, 2],
    'wave_group_delay': [5, 6, 3, 12, 4],
    'quantum_energy_difference_photon': [2, 1.987821045e-33, 6.62607015e-34],
    'quantum_free_nonrel_momentum_energy': [4, 2, 4],
    'mean_lifetime_exponential_observed': [14.426950408889635, 10],
    'doubly_observed_geologic_average_rate': [0.2, 100, 120, 100],
    'surface_albedo_from_measurements': [0.3, 100, 30],
    'net_radiation_four_components': [40, 100, 30, 20, 50],
    'surface_latent_energy_flux': [200, 2000000.0, 0.0001],
    'landscape_area_weighted_albedo': [0.34, 0.3, 0.2, 0.4],
    'atmospheric_virtual_temperature': [301.83, 300, 0.01],
    'thermodynamic_lapse_rate_observed': [0.01, 300, 290, 1000],
    'dry_adiabatic_lapse_rate': [0.01, 10, 1000],
    'fractional_cloud_cover_weighted_flux': [200, 0.5, 100, 300],
    'hydrology_simple_storage_change': [40, 100, 20, 30, 50],
    'hydrograph_two_flow_mean': [15, 2, 4, 5],
    'ocean_freshwater_equivalent': [2.5, 10, 0.03, 0.04],
}

def fmt(v,r):return f"{v:.12g} {sci.D[r.dimension].si}"

class R46ScienceRelations(unittest.TestCase):
    def test_registry_distinct_laws(self):
        self.assertEqual(len(sci.LAWS),len(CASES))
        self.assertEqual(len({l.name for l in sci.LAWS}),len(CASES))
        self.assertGreaterEqual(len(CASES),300)
        self.assertGreaterEqual(sum(len(l.routes) for l in sci.LAWS),600)

    def test_integers_not_fractional_inverse(self):
        # Positive measured carrier count is discrete. A charge of 1.5
        # elementary units cannot imply an integer count.
        q="A collection of elementary charge carriers of same sign with total charge magnitude is 2.403264951e-19 C. Calculate carrier count in 1."
        self.assertEqual(sci.find_scientific_natural_r36(q,("1","2")),())

    def test_nonsi_and_semantic_relation(self):
        q="A submerged body in static uniform fluid where displaced fluid volume is 20 L, fluid density is 1 g/cm^3 and gravity magnitude is 10 m/s^2. Determine buoyancy magnitude in kN."
        got=sci.find_scientific_natural_r36(q,("0.2","0.4"))
        self.assertEqual(len(got),1)
        self.assertEqual(got[0][0],0)
        q=q.split(". Determine")[0]+". Determine whether buoyancy magnitude is at least 100 N."
        self.assertEqual(sci.find_scientific_natural_r36(q,("yes","no"))[0][0],0)

    def test_invalid_domains_after_observation(self):
        cases=(
            ("A reversible heat engine between two fixed thermal reservoirs with hot reservoir temperature is 200 K, cold reservoir temperature is 300 K. Calculate thermal efficiency in 1.",("0.5","0.25")),
            ("A porous solid with negligible void mass with bulk density is 2000 kg/m^3, solid skeleton density is 1000 kg/m^3. Calculate void volume fraction in 1.",("0.5","0.25")),
            ("A two phase coexistence with composition along straight tie line with overall composition is 0.9, alpha composition is 0.2, beta composition is 0.6. Calculate fraction of beta phase in 1.",("0.5","0.25")),
            ("A first order monochromatic bragg reflection from periodic planes with x ray wavelength is 4e-10 m, plane spacing is 1e-10 m. Calculate bragg glancing angle in rad.",("0.5","0.25")),
            ("A fixed population of entities whose count is unknown. Determine net charge.",("1 C","2 C"))
        )
        for q,c in cases:
            with self.subTest(q=q):
                self.assertEqual(sci.find_scientific_natural_r36(q,c),())

def attach(law,rt):
    def test(self):
        vals=CASES[law.name];key=rt.target;role=law.roles[key]
        expected=vals[key]
        obs={i:v for i,v in enumerate(vals) if i!=key}
        actual=rt.evaluate(*(obs[i] for i in rt.given))
        self.assertTrue(math.isclose(actual,expected,rel_tol=1e-7,abs_tol=1e-99),(expected,actual))
        self.assertIsNotNone(sci.complete(law,obs,key))
        domain=law.domains[0]
        target=role.names[0]+" in "+sci.D[role.dimension].si
        pieces=tuple(law.roles[i].names[0]+" is "+fmt(v,law.roles[i]) for i,v in obs.items())
        body=domain+" with "+", ".join(pieces)
        q=body+". Calculate "+target+"."
        correct=fmt(expected,role)
        wrong=fmt(expected+(abs(expected) or 1),role)
        choices=(correct,wrong)
        result=sci.find_scientific_natural_r36(q,choices)
        self.assertEqual(len(result),1,(q,choices))
        self.assertEqual(result[0][0],0)
        self.assertEqual(sci.find_scientific_natural_r36(q,choices[::-1]),((1,*result[0][1:]),))
        q2="What is "+target+" for a "+domain+" where "+", ".join(pieces[::-1])+"?"
        self.assertEqual(sci.find_scientific_natural_r36(q2,choices),result)
        q3=domain+" with "+", ".join(pieces[1:])+". Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r36(q3,choices),())
        q4=body+", unrecognized condition is 2 nonsense. Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r36(q4,choices),())
        q5=body+", "+role.names[0]+" is "+wrong+". Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r36(q5,choices),())
        q6=body+". Determine comparison of "+role.names[0]+" to "+wrong+"."
        proof=sci.find_scientific_natural_r36(q6,("less than","equal to","greater than"))
        self.assertEqual(len(proof),1,q6)
        self.assertEqual(proof[0][0],0)
        self.assertEqual(sci.find_scientific_natural_r36(q6,("greater than","equal to","less than")),((2,*proof[0][1:]),))
        self.assertEqual(sci.find_scientific_natural_r36(q,(correct,correct)),())
        self.assertEqual(sci.find_scientific_natural_r36(q,(correct,"unknown unit")),())
        first=next(iter(obs))
        bad=law.roles[first].names[0]+" is 12 impossible-unit"
        q7=domain+" with "+", ".join((bad,*pieces[1:]))+". Calculate "+target+"."
        self.assertEqual(sci.find_scientific_natural_r36(q7,choices),())
    setattr(R46ScienceRelations,"test_"+law.name+"_route_"+str(rt.target),test)

for l in sci.LAWS:
    for r in l.routes:attach(l,r)

if __name__=="__main__":unittest.main()
