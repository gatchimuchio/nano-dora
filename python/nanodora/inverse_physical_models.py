# SPDX-License-Identifier: Apache-2.0
"""Invert prior scalar models only under registered uniqueness conditions.

A power certificate is homogeneity in one positive unknown, with other
observations fixed. For nonlinear inverses, an explicit known monotonic interval
is derived from the other observations. The same existing forward operation
must reproduce the observed result before candidate matching.
"""
import math
import re
from dataclasses import replace
from fractions import Fraction as F
from .physical_model_registry import SCALAR_MODELS, EXTENDED_SCALAR_MODELS
from .electromagnetic_material_models import _conductivity_notation
from .physics_model_support import Model,admissible,exact_choice,target_request
from .scientific_prose_adapter import _ASK,_compile,_request
from .extended_physical_support import _scope

# (model, output, inverse variable exponent). Only mathematically homogeneous
# one-variable relations, rather than guessed numerical slopes.
_POWERS={
 "series_lc_resonance":{"f":"l:-1/2 c:-1/2","w":"l:-1/2 c:-1/2","t":"l:1/2 c:1/2"},
 "double_slit_paraxial":{"spacing":"lambda:1 s:-1 l:1"},
 "spherical_blackbody_flux":{"l":"r:2 t:4","f":"r:2 t:4 d:-2"},
 "infinite_well_stationary_state":{"e":"m:-1 l:-2","lambda":"l:1","p":"l:-1"},
 "infinite_well_energy_transition":{"e":"m:-1 l:-2","f":"m:-1 l:-2","lambda":"m:1 l:2"},
 "laminar_poiseuille_pipe":{"q":"mu:-1 l:-1 r:4","avg":"mu:-1 l:-1 r:2","max":"mu:-1 l:-1 r:2","res":"mu:1 l:1 r:-4"},
 "one_dimensional_steady_conduction":{"q":"l:-1 a:1 k:1","res":"l:1 a:-1 k:-1","flux":"l:-1 k:1"},
 "steady_fick_plane":{"j":"diff:1 l:-1","n":"diff:1 l:-1 a:1"},
 "unbiased_brownian_diffusion":{"msd":"diff:1 t:1","rms":"diff:1/2 t:1/2"},
 "hookean_axial_rod":{"stress":"a:-1","strain":"a:-1 e:-1","dl":"a:-1 e:-1 l:1","stiffness":"a:1 e:1 l:-1","energy":"a:-1 e:-1 l:1"},
 "closed_thin_cylindrical_pressure_vessel":{"hoop":"p:1 r:1 thickness:-1","axial":"p:1 r:1 thickness:-1"},
 "ideal_gas_isothermal":{"work":"n:1 T:1","heat":"n:1 T:1","entropy":"n:1"},
 "ideal_gas_isochoric":{"heat":"n:1 cv:1","internal_energy":"n:1 cv:1","entropy":"n:1 cv:1"},
 "ideal_gas_isobaric":{"work":"n:1","internal_energy":"n:1 cv:1","heat":"n:1","entropy":"n:1"},
 "dalton_ideal_mixture":{"first_pressure":"n1:1 T:1 V:-1","second_pressure":"n2:1 T:1 V:-1","total_pressure":"T:1 V:-1"},
 "zero_temperature_fermi_gas":{"fermi_energy":"n:2/3 m:-1","fermi_momentum":"n:1/3","fermi_temperature":"n:2/3 m:-1","mean_energy":"n:2/3 m:-1","pressure":"n:5/3 m:-1"},
 "equilibrium_photon_gas":{"energy_density":"T:4","pressure":"T:4","entropy_density":"T:3"},
 "quantum_harmonic_oscillator_level":{"energy":"f:1"},
 "rayleigh_circular_aperture":{"angular_resolution":"lambda:1 D:-1"},
 "thin_film_one_phase_reversal":{"constructive_thickness":"n:-1 lambda:1","destructive_thickness":"n:-1 lambda:1"},
 "thin_film_zero_phase_reversal":{"constructive_thickness":"n:-1 lambda:1","destructive_thickness":"n:-1 lambda:1"},
 "fabry_perot_cavity":{"fsr":"n:-1 L:-1","linewidth":"n:-1 L:-1"},
 "electron_debye_length":{"debye_length":"n:-1/2 T:1/2"},
 "cold_electron_plasma":{"angular_frequency":"n:1/2","frequency":"n:1/2","cutoff_wavelength":"n:-1/2"},
 "circular_capillary":{"height":"rho:-1 r:-1 gamma:1 g:-1"},
 "laplace_spherical_droplet":{"overpressure":"r:-1 gamma:1"},
 "laplace_spherical_soap_bubble":{"overpressure":"r:-1 gamma:1"},
 "isotropic_elastic_waves":{"longitudinal_speed":"rho:-1/2","transverse_speed":"rho:-1/2 G:1/2"},
 "euler_column_buckling":{"critical_load":"E:1 I:1 K:-2 L:-2"},
 "finite_amplitude_simple_pendulum":{"period":"L:1/2 g:-1/2","speed":"L:1/2 g:1/2"},
 "physical_pendulum_small_oscillation":{"period":"I:1/2 m:-1/2 g:-1/2 d:-1/2"},
 "synchronous_orbital_radius":{"radius":"M:1/3 T:2/3"},
 "newtonian_tidal_gradient":{"differential_acceleration":"M:1 r:-3 ell:1"},
 "rectangular_channel_critical_depth":{"depth":"q:2/3 g:-1/3","specific_energy":"q:2/3 g:-1/3"},
 "gravity_tank_small_orifice":{"drain_time":"A:1 a:-1 h:1/2 g:-1/2"},
 "debye_low_temperature_heat_capacity":{"heat_capacity":"T:3 TD:-3 n:1"},
 "maxwell_boltzmann_distinct_speeds":{"most_probable_speed":"T:1/2 m:-1/2","mean_speed":"T:1/2 m:-1/2","rms_speed":"T:1/2 m:-1/2"},
 "rutherford_differential_cross_section":{"cross_section":"coupling:2 E:-2"},
 "single_carrier_hall_bar":{"hall_voltage":"n:-1 t:-1","hall_coefficient":"n:-1"},
 "drude_dc_conductivity":{"conductivity":"n:1 m:-1 tau:1","resistivity":"n:-1 m:1 tau:-1","mobility":"m:-1 tau:1"},
 "lossless_line_distributed_parameters":{"phase_speed":"C:-1/2 L:-1/2","characteristic_impedance":"C:-1/2 L:1/2"},
 "quarter_wave_transformer":{"transformer_impedance":"Z0:1/2 ZL:1/2"},
 "skin_effect_good_conductor":{"skin_depth":"f:-1/2 mu:-1/2 sigma:-1/2","surface_resistance":"f:1/2 mu:1/2 sigma:-1/2"},
 "point_electric_dipole":{"potential":"p:1 r:-2","field_magnitude":"p:1 r:-3"},
 "uniform_parallel_plate_capacitor":{"capacitance":"A:1 d:-1 eps:1","energy":"A:1 d:-1 eps:1 V:2","charge":"A:1 d:-1 eps:1 V:1","electric_field":"d:-1 V:1"},
 "vacuum_plane_wave_intensity":{"intensity":"E:2","magnetic_amplitude":"E:1","energy_density":"E:2"},
 "normal_incidence_radiation_pressure":{"pressure":"I:1"},
 "wiedemann_franz_electronic_conduction":{"thermal_conductivity":"sigma:1 T:1"},
 "single_carrier_uniform_drift":{"drift":"n:-1 A:-1"},
 "uniform_field_velocity_selector":{"velocity":"E:1 B:-1"},
}
def _bounds(name,key,d):
    if name.startswith("rc_"):
        scale=d["r"]*d["c"] if key=="t" else d["t"]/d["c"] if key=="r" else d["t"]/d["r"]
        if scale<=0 or d["v"]<=0:raise ValueError("degenerate transient")
        return (0.,scale*80) if key=="t" else (scale*1e-12,scale*1e12)
    if name.startswith("carnot_"):
        if key=="Tc":return d["Th"]*1e-12,d["Th"]*(1-1e-12)
        return d["Tc"]*(1+1e-12),d["Tc"]*1e12
    if name=="normal_ideal_gas_shock":return 1+1e-9,1e6
    if name=="compton_photon_scattering":return 0.,math.pi
    if name=="fermi_dirac_occupation":
        center=d["mu"] if key=="E" else d["E"]
        kT=1.380649e-23*d["T"]
        return center-30*kT,center+30*kT
    raise ValueError("uncertified inverse")
_NONLINEAR={
 "rc_charging":{"vc":("t","r","c")},"rc_discharging":{"vc":("t","r","c")},
 "carnot_engine":{"efficiency":("Th","Tc")},"carnot_refrigerator":{"cop":("Th","Tc")},
 "carnot_heat_pump":{"cop":("Th","Tc")},"normal_ideal_gas_shock":{"pressure_ratio":("M",),"density_ratio":("M",),"temperature_ratio":("M",),"mach":("M",)},
 "compton_photon_scattering":{"scattered_wavelength":("theta",),"scattered_energy":("theta",)},
 "fermi_dirac_occupation":{"occupation":("E","mu")},
}
def _attempt(model,unknown,outkey,known,target,power):
    role=model.inputs[unknown];_,formula,operation=model.outputs[outkey]
    def at(x):
        if not math.isfinite(x) or not admissible(x,role.domain):raise ValueError("domain")
        value=float(operation({**known,unknown:x}))
        if not math.isfinite(value):raise ValueError("undefined forward")
        return value
    if power is not None:
        # Known homogeneity: choose a valid reference amplitude independent
        # of alternatives, and invert its one-dimensional scale.
        if target==0.:
            if power<=0:return None
            root=0.;reference=at(root)
            if reference!=0:return None
            nonzero=False
            for scale in (1.,1e-3,1e3,1e-6,1e6):
                try:
                    if at(scale)!=0:nonzero=True;break
                except (ArithmeticError,ValueError,TypeError):continue
            if not nonzero:return None
            proof="nondegenerate positive homogeneous zero limit"
        else:
            root=None
            for scale in (1.,1e-3,1e3,1e-6,1e6,1e-9,1e9,1e-12,1e12,1e-18,1e18,1e-24,1e24,1e-30,1e30,*[abs(v) for v in known.values()]):
                if scale<=0:continue
                try:
                    f0=at(scale)
                    ratio=target/f0
                    if ratio<=0 or not math.isfinite(ratio):continue
                    x=scale*math.exp(math.log(ratio)/float(power))
                    if x<=0:continue
                    check=at(x)
                    if math.isclose(check,target,rel_tol=1e-8,abs_tol=0):
                        root=x;proof=f"certified power {power}; reference ({scale:.17g},{f0:.17g})";break
                except (ArithmeticError,ValueError,TypeError):continue
            if root is None:return None
    else:
        lo,hi=_bounds(model.name,unknown,known)
        flo,fhi=at(lo),at(hi)
        if flo==fhi or not min(flo,fhi)<target<max(flo,fhi):
            # Unique finite endpoints for angle zero/pi and RC time zero,
            # but not saturation boundaries of ratio or thermal occupations.
            if model.name=="compton_photon_scattering" and target==flo:root=lo
            elif model.name=="compton_photon_scattering" and target==fhi:root=hi
            elif model.name.startswith("rc_") and unknown=="t" and target==flo:root=lo
            else:return None
        else:
            inc=fhi>flo
            for _ in range(220):
                mid=lo+(hi-lo)/2
                if mid==lo or mid==hi:break
                fm=at(mid)
                if (fm<target)==inc:lo=mid
                else:hi=mid
            root=min((lo,hi),key=lambda x:abs(at(x)-target))
        proof="certified monotone physical interval; bracketed numeric inversion"
    check=at(root)
    if not math.isclose(check,target,rel_tol=1e-8,abs_tol=0):return None
    return root,(formula,proof,f"forward closure={check:.17g}; observed={target:.17g}")

def find_inverse_physical_models(question,choices,*,registry=SCALAR_MODELS,powers=_POWERS):
    if not isinstance(question,str) or not 8<=len(question)<=2800:return ()
    text=" ".join(_conductivity_notation(question).split());ask=tuple(_ASK.finditer(text))
    if len(ask)!=1:return ()
    given=text[:ask[0].start()].strip().rstrip(" .?!;,");request=text[ask[0].end():]
    compiled=[]
    for model in registry:
        scope=_scope(model.headers).match(given)
        if scope is None:continue
        body=given[scope.end():].strip(" .;:,");power_rules=powers.get(model.name,{})
        for outkey in set(power_rules)|set(_NONLINEAR.get(model.name,{})):
            rules=[(r.split(":")[0],F(r.split(":")[1])) for r in power_rules.get(outkey,"").split()]
            rules.extend((key,None) for key in _NONLINEAR.get(model.name,{}).get(outkey,()))
            for unknown,power in rules:
                if unknown not in model.inputs or outkey not in model.outputs:continue
                role=model.inputs[unknown];out=model.outputs[outkey][0]
                if role.domain=="count":continue
                out=replace(out,names=(*out.names,*("observed "+name for name in out.names)))
                inputs={k:r for k,r in model.inputs.items() if k!=unknown};inputs["witness_result"]=out
                inverse=Model(model.name,model.headers,inputs,{unknown:(role,"",None)})
                wanted=_request(request,inverse)
                if wanted is None:continue
                observed=_compile(body,inverse)
                if observed is None:continue
                target=target_request(wanted,{unknown:role})
                if target is None:continue
                vals={k:v for k,_,v in observed};observed_y=vals.pop("witness_result")
                try:answer=_attempt(model,unknown,outkey,vals,observed_y,power)
                except (ArithmeticError,ValueError,TypeError,KeyError):continue
                if answer is not None:compiled.append((model,unknown,outkey,role,target[2],answer,observed))
    if len(compiled)!=1:return ()
    model,key,outkey,role,display,(value,proof),observed=compiled[0]
    if any(not isinstance(c,str) for c in choices):return ()
    index=exact_choice(tuple(_conductivity_notation(c) for c in choices),value,role,display)
    if index is None:return ()
    return ((index,"inverse:"+model.name+":"+outkey+"->"+key,value,role.si,
             (f"explicit source={given}",*(f"observed {k}={raw}" for k,raw,_ in observed),*proof)),)

# Each inverse is an explicitly known homogeneous quantity relation. No
# numerical slope guesses are used to license an inverse.
_R28_POWERS={
    "rc_low_pass":{"corner":"R:-1 C:-1"},
    "series_rlc_bandwidth":{"bandwidth":"R:1 L:-1","quality":"R:-1 L:1/2 C:-1/2"},
    "thermal_noise_available_power":{"power":"T:1 B:1"},
    "cantilever_tip_force":{"displacement":"E:-1 I:-1 L:3","moment":"L:1"},
    "simply_supported_center_load":{"deflection":"E:-1 I:-1 L:3","moment":"L:1"},
    "elastic_beam_bending_stress":{"stress":"I:-1 c:1"},
    "solid_circular_shaft_torsion":{"stress":"r:-3","twist":"r:-4 L:1 G:-1"},
    "hydraulic_power_head":{"power":"rho:1 g:1 h:1 Q:1"},
    "pump_efficiency":{"power":"rho:1 g:1 h:1 Q:1 eta:-1"},
    "darcy_weisbach":{"head":"f:1 L:1 D:-1 v:2 g:-1"},
    "malus_law":{"intensity":"I:1"},
    "paraxial_gaussian_beam":{"rayleigh":"w0:2 lam:-1","divergence":"w0:-1 lam:1"},
    "plane_acoustic_rms_intensity":{"I":"p:2 rho:-1 c:-1"},
    "diffuse_room_reverberation":{"T":"V:1 A:-1 c:-1"},
    "michelson_optics_mirror_displacement":{"N":"x:1 lam:-1","phase":"x:1 lam:-1"},
    "schwarzschild_innermost_stable_circular_orbit":{"r":"M:1","f":"M:-1"},
    "uniform_isothermal_jeans_model":{"lambda":"cs:1 rho:-1/2","M":"cs:3 rho:-1/2"},
    "concentric_dielectric_spherical_capacitor":{"C":"er:1"},
    "ideal_thin_toroid_field":{"B":"r:-1 mur:1"},
    "ideal_parallel_plate_casimir_pressure":{"P":"a:-4"},
    "poisson_charge_shot_noise":{"i":"I:1/2 B:1/2"},
    "thermal_diffusion_dimensionless_time":{"Fo":"a:1 L:-2 t:1","tau":"a:-1 L:2"},
    "dilute_solution_freezing_point":{"dT":"k:1 m:1 i:1"},
    "dilute_solution_boiling_point":{"dT":"k:1 m:1 i:1"},
    "ideal_dilute_osmotic_solution":{"Pi":"c:1 T:1 i:1"},
    "henry_pressure_mole_fraction":{"p":"H:1 x:1"},
    "activity_chemical_potential_difference":{"mu":"T:1"},
    "ideal_concentration_cell_cation":{"E":"T:1"},
    "normalized_graham_effusion_rate_ratio":{"ratio":"M1:-1/2 M2:1/2"},
    "diffusive_mobility_einstein":{"mu":"D:1 T:-1"},
    "born_dielectric_solvation_sphere":{"G":"r:-1"},
    "ideal_distinct_gas_mixing":{"G":"T:1"},
    "lotka_volterra_positive_coexistence":{"x":"c:1 e:-1","y":"a:1 b:-1","w":"a:1/2 c:1/2"},
    "abstract_allometric_scaling_comparison":{},
    "single_compartment_constitutive_molecular_turnover":{"n":"s:1 k:-1","tau":"k:-1"},
}

def find_inverse_scientific_r28(question,choices):
    return find_inverse_physical_models(question,choices,registry=EXTENDED_SCALAR_MODELS[len(SCALAR_MODELS):],powers=_R28_POWERS)
