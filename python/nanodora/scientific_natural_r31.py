# SPDX-License-Identifier: Apache-2.0
"""Independent natural-language scientific relation models, wave 31.

Every model requires an explicit physical/abstract domain and complete
observation grammar. Values and requested quantity are derived before inspecting
choices. The existing R30 bounded grammar/units are reused, not reinterpreted.
The biological models concern abstract populations/classifiers and classical
genetics only; no experimental procedures or organism-specific intervention.
"""
import math
import re

from .scientific_natural_r30 import (
    rule, r, check, classical, _views, _target, _body_regex, _observed, _choice,
    P, NN, Q, CNT, M, L, L0, AREA, VOL, V, V0, A, T, T0, TEMP,
    ENERGY, ENP, FREQ, ANG, PRESS, DENS, VOLT, CUR, CAP, MOL, MOL0,
    CONC, CONC0, MOLEN, HC, C, RG,
)
from .physics_model_support import ANGULAR_RATE, admissible

INERTIA = r((1,2,0,0,0,0), "kg m^2", "positive")
ANGVEL = r(ANGULAR_RATE, "rad/s", "positive")
INTENSITY = r((1,0,-3,0,0,0), "W/m^2", "positive")
DIFF = r((0,2,-1,0,0,0), "m^2/s", "positive")
VISC = r((1,-1,-1,0,0,0), "Pa s", "positive")
IND = r((1,2,-2,0,0,-2), "H", "positive")
THERMEXP = r((0,0,0,-1,0,0), "K^-1", "positive")
MOLAL = r((-1,0,0,0,1,0), "mol/kg", "nonnegative")
COLLIG = r((1,0,0,1,-1,0), "K kg/mol", "positive")
K2 = r((0,3,-1,0,-1,0), "m^3/mol/s", "positive")
VOLT_SIGNED = r((1,2,-3,0,0,-1), "V")
NONNEG_TEMPERATURE = r((0,0,0,1,0,0), "K", "nonnegative")
FARADAY = 96485.3321233100184

def fraction(n,d):
    return check(d > 0 and 0 <= n <= d, n/d)

def nonrel_brake(d):
    return check(classical(d["v"]),d["v"]**2/(2*d["a"]))

def snell_critical(d):
    return check(d["n1"]>d["n2"]>=1, math.asin(min(1, d["n2"]/d["n1"])))

def stokes(d):
    v=check(d["p"]>d["f"],2*d["r"]**2*d["g"]*(d["p"]-d["f"])/(9*d["eta"]))
    reynolds=2*d["r"]*v*d["f"]/d["eta"]
    return check(reynolds<=0.1,v)

def mixing(d):
    return (d["c1"]*d["v1"]+d["c2"]*d["v2"])/(d["v1"]+d["v2"])

def equilibrium_mutation(d):
    return check(d["u"]+d["v"]>0,d["v"]/(d["u"]+d["v"]))

def binary_entropy(p):
    return -sum(v*math.log(v) for v in (p,1-p) if v)

def bayes_positive(d):
    joint=d["p"]*d["s"]
    denom=joint+(1-d["p"])*(1-d["c"])
    return joint/denom

def exact_counts(values):
    return all(v.is_integer() and 0<=v<=2**53-1 for v in values)

def alleles(d):
    total=d["h"]+d["a"]+d["b"]
    return (2*d["a"]+d["h"])/(2*total)

def finite_capture(d):
    return check(d["m"]>=d["c"] and d["n"]>=d["c"],d["m"]*d["n"]/d["c"])

def pair_counts(d):
    return check(d["r"]<=d["n"], d["r"]/d["n"])

# Geometry, dynamical and transport relations. Domain words such as "uniform",
# "thin", "steady", "near normal", and "low Reynolds" are mandatory witnesses.
PHYSICS=(
rule("solid_uniform_sphere_inertia",
     r"(?:a |the )?uniform solid sphere of mass @m@ and radius @r@ rotates about (?:a |its )?diameter",
     {"m":M,"r":L},
     ("i",INERTIA,"moment of inertia about the diameter|moment of inertia",
      "I=2 m r^2/5",lambda d:2*d["m"]*d["r"]**2/5),subjects=("sphere",)),
rule("end_axis_uniform_rod_inertia",
     r"(?:a |the )?uniform thin rod of mass @m@ and length @l@ rotates about an axis through one end perpendicular to (?:the |its )?length",
     {"m":M,"l":L},
     ("i",INERTIA,"moment of inertia about the end axis|moment of inertia",
      "I=m L^2/3",lambda d:d["m"]*d["l"]**2/3),subjects=("rod",)),
rule("rotating_thin_hoop_energy",
     r"(?:a |the )?thin uniform hoop of mass @m@ and radius @r@ rotates about its central symmetry axis at an angular speed of @w@",
     {"m":M,"r":L,"w":ANGVEL},
     ("e",ENP,"rotational kinetic energy","K=m r^2 omega^2/2",
      lambda d:check(classical(d["r"]*d["w"]),d["m"]*d["r"]**2*d["w"]**2/2)),subjects=("hoop",)),
rule("constant_deceleration_stopping_distance",
     r"(?:a |the )?(?:cart|body|block|vehicle) initially moving at @v@ slows to rest along its path at a constant deceleration magnitude of @a@",
     {"v":V0,"a":A},
     ("s",L0,"stopping distance|distance travelled before stopping|braking distance",
      "s=v0^2/(2 a)",nonrel_brake),
     ("t",T0,"stopping time|time until rest","t=v0/a",lambda d:check(classical(d["v"]),d["v"]/d["a"]))),
rule("normal_incidence_absorption_pressure",
     r"(?:a |the )?perfectly absorbing surface receives a normally incident beam of electromagnetic radiation with an intensity of @i@ in vacuum",
     {"i":INTENSITY},
     ("p",PRESS,"radiation pressure","p=I/c",lambda d:d["i"]/C)),
rule("normal_incidence_reflection_pressure",
     r"(?:a |the )?perfectly reflecting stationary mirror receives a normally incident beam of electromagnetic radiation with an intensity of @i@ in vacuum",
     {"i":INTENSITY},
     ("p",PRESS,"radiation pressure","p=2 I/c",lambda d:2*d["i"]/C)),
rule("total_internal_reflection_critical_angle",
     r"light travels from a transparent medium with refractive index @n1@ toward a medium of refractive index @n2@",
     {"n1":P,"n2":P},
     ("a",ANG,"critical angle for total internal reflection|critical angle",
      "theta_c=asin(n2/n1)",snell_critical)),
rule("paraxial_apparent_depth",
     r"(?:an? |the )?object is at a real depth of @d@ in a transparent medium of refractive index @n@ and viewed normally through a flat interface into air",
     {"d":L,"n":P},
     ("d",L,"apparent depth","d_app=d/n",lambda d:check(d["n"]>=1,d["d"]/d["n"]))),
rule("approaching_sound_source_stationary_observer",
     r"(?:a |the )?sound source with emitted frequency @f@ moves directly toward a stationary observer at speed @u@ and the speed of sound is @v@ in stationary air",
     {"f":FREQ,"u":V0,"v":V},
     ("f",FREQ,"observed frequency|received frequency","f'=fv/(v-u)",
      lambda d:check(d["u"]<d["v"],d["f"]*d["v"]/(d["v"]-d["u"])))),
rule("receding_sound_observer_stationary_source",
     r"(?:a |the )?stationary sound source emits at frequency @f@ and an observer moves directly away from it at speed @u@ while the speed of sound is @v@ in stationary air",
     {"f":FREQ,"u":V0,"v":V},
     ("f",FREQ,"observed frequency|received frequency","f'=f(v-u)/v",
      lambda d:check(d["u"]<d["v"],d["f"]*(d["v"]-d["u"])/d["v"]))),
rule("linear_inductor_energy_storage",
     r"(?:an? |the )?ideal linear inductor of inductance @l@ carries a current of @i@",
     {"l":IND,"i":CUR},
     ("e",ENERGY,"stored magnetic energy|magnetic energy|stored energy","U=L I^2/2",
      lambda d:d["l"]*d["i"]**2/2),subjects=("inductor",)),
rule("two_series_capacitors",
     (r"(?:two )?ideal capacitors of capacitances @c1@ and @c2@ (?:are )?connected in series",
      r"(?:an? |the )?@c1@ ideal capacitor and (?:an? |the )?@c2@ ideal capacitor (?:are )?connected in series"),
     {"c1":CAP,"c2":CAP},
     ("c",CAP,"equivalent capacitance|total capacitance","C=C1 C2/(C1+C2)",
      lambda d:d["c1"]*d["c2"]/(d["c1"]+d["c2"]))),
rule("two_parallel_capacitors",
     (r"(?:two )?ideal capacitors of capacitances @c1@ and @c2@ (?:are )?connected in parallel",
      r"(?:an? |the )?@c1@ ideal capacitor and (?:an? |the )?@c2@ ideal capacitor (?:are )?connected in parallel"),
     {"c1":CAP,"c2":CAP},
     ("c",CAP,"equivalent capacitance|total capacitance","C=C1+C2",
      lambda d:d["c1"]+d["c2"])),
rule("unbounded_one_dimensional_diffusion",
     r"(?:an? |the )?unbiased particle diffuses freely in one dimension with a diffusion coefficient of @d@ for @t@",
     {"d":DIFF,"t":T0},
     ("x",L0,"root mean square displacement|RMS displacement","x_rms=sqrt(2Dt)",
      lambda d:math.sqrt(2*d["d"]*d["t"]))),
rule("stokes_terminal_sphere",
     r"(?:a |the )?heavy rigid sphere of radius @r@ and density @p@ settles at low Reynolds number in a fluid of density @f@ and dynamic viscosity @eta@ under gravitational acceleration @g@",
     {"r":L,"p":DENS,"f":DENS,"eta":VISC,"g":A},
     ("v",V,"terminal settling speed|terminal velocity magnitude","v=2 r^2 (rho_p-rho_f)g/(9 eta)",stokes)),
rule("fluid_reynolds_number",
     r"(?:a |the )?fluid of density @rho@ and dynamic viscosity @eta@ flows with a characteristic speed of @v@ and characteristic length @l@",
     {"rho":DENS,"eta":VISC,"v":V0,"l":L},
     ("re",NN,"Reynolds number","Re=rho v L/eta",lambda d:d["rho"]*d["v"]*d["l"]/d["eta"])),
rule("constant_linear_thermal_expansion",
     r"(?:a |the )?free unconstrained rod of initial length @l@ has a constant linear expansion coefficient of @a@ and undergoes a temperature increase of @dt@",
     {"l":L,"a":THERMEXP,"dt":NONNEG_TEMPERATURE},
     ("dl",L0,"increase in length|linear expansion","Delta L=L0 alpha Delta T",
      lambda d:check(abs(d["a"]*d["dt"])<=.1,d["l"]*d["a"]*d["dt"])),
     ("l",L,"final length","Lf=L0(1+alpha Delta T)",
      lambda d:check(abs(d["a"]*d["dt"])<=.1,d["l"]*(1+d["a"]*d["dt"])))),
rule("uniform_circular_arc_tangential_acceleration",
     r"(?:a |the )?particle moves along a circular arc of radius @r@ at instantaneous speed @v@ and increasing speed with tangential acceleration magnitude @a@",
     {"r":L,"v":V0,"a":A},
     ("a",A,"total acceleration magnitude|net acceleration magnitude","a=sqrt(at^2+(v^2/r)^2)",
      lambda d:check(classical(d["v"]),math.hypot(d["a"],d["v"]**2/d["r"])))),
)
CHEMISTRY=(
rule("ideal_additive_same_solute_mixing",
     r"two nonreacting ideal solutions of the same solute with volumes @v1@ and @v2@ and molar concentrations @c1@ and @c2@ respectively are mixed with additive volumes",
     {"v1":VOL,"v2":VOL,"c1":CONC0,"c2":CONC0},
     ("c",CONC0,"final molar concentration|mixed solution concentration","c=(c1 V1+c2 V2)/(V1+V2)",mixing),
     ("n",MOL0,"total solute amount","n=c1 V1+c2 V2",lambda d:d["c1"]*d["v1"]+d["c2"]*d["v2"])),
rule("single_reactant_extent_fraction",
     r"(?:a |the )?closed reacting system initially contains @n0@ of reactant and retains @n@ of that reactant after reaction",
     {"n0":MOL,"n":MOL0},
     ("x",Q,"fractional reactant conversion|reactant conversion fraction","X=(n0-n)/n0",
      lambda d:1-fraction(d["n"],d["n0"])),
     ("n",MOL0,"amount of reactant consumed","n_consumed=n0-n",
      lambda d:check(d["n"]<=d["n0"],d["n0"]-d["n"]))),
rule("ideal_osmotic_pressure_dissociation_factor",
     r"(?:an? |the )?ideal dilute solution has analytical molar concentration @c@ and effective van(?:'|’)?t Hoff factor @i@ at absolute temperature @t@",
     {"c":CONC0,"i":P,"t":TEMP},
     ("p",PRESS,"osmotic pressure","Pi=i c R T",
      lambda d:check(d["c"]>0,d["i"]*d["c"]*RG*d["t"]))),
rule("parallel_first_order_decay_channels",
     r"(?:a |the )?species undergoes two independent irreversible first order loss channels with rate constants @k1@ and @k2@",
     {"k1":FREQ,"k2":FREQ},
     ("k",FREQ,"total loss rate constant|total first order rate constant","kt=k1+k2",lambda d:d["k1"]+d["k2"]),
     ("t",T,"overall half life|overall half-life","t_half=ln(2)/(k1+k2)",lambda d:math.log(2)/(d["k1"]+d["k2"])),
     ("p",Q,"branching fraction for the first channel|first channel branching fraction","f1=k1/(k1+k2)",
      lambda d:d["k1"]/(d["k1"]+d["k2"]))),
rule("constant_volume_second_order_decay",
     r"(?:a |the )?single reactant in a constant volume obeys the second order disappearance law with initial concentration @c0@ and rate constant @k@ for elapsed time @t@",
     {"c0":CONC,"k":K2,"t":T0},
     ("c",CONC,"remaining concentration|final concentration","c=1/(1/c0+kt)",lambda d:1/(1/d["c0"]+d["k"]*d["t"])),
     ("t",T,"half life|half-life","t_half=1/(k c0)",lambda d:1/(d["k"]*d["c0"]))),
rule("nonstandard_reaction_free_energy_quotient",
     r"(?:a |the )?reaction at absolute temperature @t@ has standard molar Gibbs free energy change @g@ and dimensionless reaction quotient @q@",
     {"t":TEMP,"g":MOLEN,"q":P},
     ("g",MOLEN,"nonstandard molar Gibbs free energy change|actual molar Gibbs free energy change",
      "Delta G=Delta G0+RT ln Q",lambda d:d["g"]+RG*d["t"]*math.log(d["q"]))),
rule("ideal_nondissociating_freezing_depression",
     r"(?:an? |the )?ideal dilute solution of a nonvolatile nondissociating solute has molality @m@ and a solvent cryoscopic constant of @k@",
     {"m":MOLAL,"k":COLLIG},
     ("t",NONNEG_TEMPERATURE,"freezing point depression","Delta Tf=Kf m",lambda d:d["k"]*d["m"])),
rule("ideal_nondissociating_boiling_elevation",
     r"(?:an? |the )?ideal dilute solution of a nonvolatile nondissociating solute has molality @m@ and a solvent ebullioscopic constant of @k@",
     {"m":MOLAL,"k":COLLIG},
     ("t",NONNEG_TEMPERATURE,"boiling point elevation","Delta Tb=Kb m",lambda d:d["k"]*d["m"])),
rule("reversible_electrochemical_molar_free_energy",
     r"(?:a |the )?reversible electrochemical cell reaction transfers @n@ electrons per reaction event and has a cell potential of @e@",
     {"n":CNT,"e":VOLT_SIGNED},
     ("g",MOLEN,"molar Gibbs free energy change|reaction molar Gibbs free energy change",
      "Delta G=-n F E",lambda d:-d["n"]*FARADAY*d["e"])),
rule("ideal_electrode_concentration_cell",
     r"(?:a |the )?reversible concentration cell with identical electrodes has dilute ion activities @lo@ and @hi@ in the lower and higher activity half cells respectively at absolute temperature @t@ with @z@ electrons? transferred per ion and negligible liquid junction potential",
     {"lo":P,"hi":P,"t":TEMP,"z":CNT},
     ("e",VOLT,"positive cell voltage|cell potential magnitude","E=(RT/zF)ln(a_hi/a_lo)",
      lambda d:check(d["hi"]>d["lo"],RG*d["t"]*math.log(d["hi"]/d["lo"])/(d["z"]*FARADAY)))),
rule("binary_ionic_strength_given_species",
     r"(?:an? |the )?electroneutral solution contains cations of charge number @z1@ and concentration @c1@ and anions of charge number magnitude @z2@ and concentration @c2@ with no other ions",
     {"z1":CNT,"c1":CONC,"z2":CNT,"c2":CONC},
     ("i",CONC,"ionic strength","I=(c1 z1^2+c2 z2^2)/2",
      lambda d:check(math.isclose(d["c1"]*d["z1"],d["c2"]*d["z2"],rel_tol=1e-9),
                     (d["c1"]*d["z1"]**2+d["c2"]*d["z2"]**2)/2))),
rule("molar_product_from_limiting_reagent",
     r"(?:a |the )?complete reaction consumes a limiting reagent in a stoichiometric coefficient of @a@ to produce a product with stoichiometric coefficient @b@ and the initial limiting reagent amount is @n@",
     {"a":CNT,"b":CNT,"n":MOL},
     ("p",MOL,"theoretical amount of product|theoretical product amount","nP=nA b/a",
      lambda d:d["n"]*d["b"]/d["a"])),
rule("two_component_ideal_gas_mole_fraction",
     r"(?:an? |the )?ideal gas mixture contains amounts @a@ of component A and @b@ of component B with no other components",
     {"a":MOL0,"b":MOL0},
     ("y",Q,"mole fraction of component A|mole fraction of A","xA=nA/(nA+nB)",lambda d:d["a"]/(d["a"]+d["b"]))),
rule("constant_heat_capacity_isolated_two_body_mixing",
     r"two bodies of masses @m1@ and @m2@ have constant specific heat capacities @c1@ and @c2@ and initial absolute temperatures @t1@ and @t2@ respectively and reach thermal equilibrium in isolation without phase changes",
     {"m1":M,"m2":M,"c1":HC,"c2":HC,"t1":TEMP,"t2":TEMP},
     ("t",TEMP,"final equilibrium temperature|equilibrium temperature","Tf=(m1 c1 T1+m2 c2 T2)/(m1 c1+m2 c2)",
      lambda d:(d["m1"]*d["c1"]*d["t1"]+d["m2"]*d["c2"]*d["t2"])/(d["m1"]*d["c1"]+d["m2"]*d["c2"]))),
rule("ideal_raoult_binary_liquid",
     r"(?:an? |the )?ideal binary liquid solution in equilibrium with an ideal vapor has mole fraction @x@ of component A and the pure component vapor pressures are @pa@ for A and @pb@ for B",
     {"x":Q,"pa":PRESS,"pb":PRESS},
     ("p",PRESS,"total equilibrium vapor pressure|total vapor pressure","P=xA PA*+(1-xA) PB*",lambda d:d["x"]*d["pa"]+(1-d["x"])*d["pb"]),
     ("y",Q,"vapor mole fraction of component A|vapor mole fraction of A","yA=xA PA*/P",
      lambda d:d["x"]*d["pa"]/(d["x"]*d["pa"]+(1-d["x"])*d["pb"]))),
rule("binary_gas_effusion_rate_ratio",
     r"two ideal gases A and B effuse at equal absolute temperatures and equal pressures through identical small apertures with molar masses @ma@ and @mb@ respectively",
     {"ma":r((1,0,0,0,-1,0),"kg/mol","positive"),"mb":r((1,0,0,0,-1,0),"kg/mol","positive")},
     ("r",P,"molar effusion rate ratio of A to B|effusion rate ratio of A to B","rA/rB=sqrt(MB/MA)",
      lambda d:math.sqrt(d["mb"]/d["ma"]))),
)
BIOLOGY=(
rule("two_allele_mutation_only_stationary_frequency",
     r"(?:a |the )?neutral haploid population has two alleles A and B with mutation probabilities per generation @u@ from A to B and @v@ from B to A and no other evolutionary forces",
     {"u":Q,"v":Q},
     ("p",Q,"stationary frequency of allele A|equilibrium frequency of allele A","pA=v/(u+v)",equilibrium_mutation)),
rule("diploid_census_allele_frequency_from_genotype_counts",
     r"(?:a |the )?diploid population consists of @a@ (?-i:AA) individuals and @h@ (?-i:Aa) individuals and @b@ (?-i:aa) individuals",
     {"a":NN,"h":NN,"b":NN},
     ("p",Q,"frequency of allele A","p=(2NAA+NAa)/(2N)",lambda d:check(exact_counts(d.values()),alleles(d))),
     ("h",Q,"observed heterozygote frequency","H=NAa/N",
      lambda d:check(exact_counts(d.values()),d["h"]/(d["a"]+d["h"]+d["b"])))),
rule("observed_recombination_fraction",
     r"(?:an? |the )?abstract two locus linkage observation has @r@ recombinant outcomes among @n@ total offspring",
     {"r":NN,"n":CNT},
     ("f",Q,"observed recombination fraction|recombinant fraction","r=Nr/N",
      lambda d:check(exact_counts((d["r"],)),pair_counts(d)))),
rule("conditional_sequential_survival",
     r"(?:an? |the )?abstract cohort has conditional survival probability @a@ through the first life stage and @b@ through the second life stage given survival of the first",
     {"a":Q,"b":Q},
     ("p",Q,"probability of surviving both stages|overall survival probability","P(S1,S2)=P(S1)P(S2|S1)",lambda d:d["a"]*d["b"])),
rule("two_age_class_net_reproduction",
     r"(?:an? |the )?abstract population has survivorships @l1@ and @l2@ to two reproductive age classes and mean female offspring counts @m1@ and @m2@ per surviving female in those two classes respectively",
     {"l1":Q,"l2":Q,"m1":NN,"m2":NN},
     ("r",NN,"net reproductive rate|net reproductive number","R0=l1 m1+l2 m2",
      lambda d:check(d["l2"]<=d["l1"],d["l1"]*d["m1"]+d["l2"]*d["m2"]))),
rule("closed_population_mark_recapture_estimate",
     r"(?:a |the )?closed well mixed ecological population has @m@ marked individuals after an initial sample and a subsequent random sample of @n@ individuals includes @c@ marked individuals",
     {"m":CNT,"n":CNT,"c":CNT},
     ("n",P,"Lincoln Petersen population estimate|estimated population size by Lincoln Petersen method",
      "Nhat=M n/m",finite_capture)),
rule("two_species_shannon_diversity",
     r"(?:an? |the )?ecological community has exactly two species with a relative abundance of @p@ for the first species",
     {"p":Q},
     ("h",NN,"Shannon diversity index using natural logarithms|Shannon entropy in nats","H=-p ln p-(1-p) ln(1-p)",lambda d:binary_entropy(d["p"]))),
rule("two_species_gini_simpson_diversity",
     r"(?:an? |the )?ecological community with exactly two species has a relative abundance of @p@ for one species",
     {"p":Q},
     ("d",Q,"Gini Simpson diversity index|probability that two independent sampled individuals differ in species","D=1-p^2-(1-p)^2",lambda d:2*d["p"]*(1-d["p"]))),
rule("species_area_constant_exponent_scaling",
     r"(?:a |the )?species area power law with unchanged coefficient has exponent @z@ and species richness @s@ at habitat area @a1@ before changing to area @a2@",
     {"z":P,"s":P,"a1":AREA,"a2":AREA},
     ("s",P,"predicted species richness at the new area|new predicted species richness","S2=S1(A2/A1)^z",
      lambda d:d["s"]*(d["a2"]/d["a1"])**d["z"])),
rule("discrete_density_independent_survival_and_reproduction",
     r"(?:an? |the )?abstract population of size @n@ has individual survival probability @s@ and produces a mean of @b@ new individuals per original individual over one census interval with no migration or density dependence",
     {"n":CNT,"s":Q,"b":NN},
     ("n",NN,"expected population size at the next census|expected next census size","E[Nnext]=N(s+b)",lambda d:d["n"]*(d["s"]+d["b"])),
     ("l",NN,"finite population growth factor|finite growth factor","lambda=s+b",lambda d:d["s"]+d["b"])),
rule("constant_q10_abstract_thermal_rate_ratio",
     r"(?:an? |the )?abstract temperature dependent process has constant Q10 coefficient @q@ over a temperature increase of @dt@",
     {"q":P,"dt":NONNEG_TEMPERATURE},
     ("r",P,"rate multiplier|final to initial rate ratio","rate ratio=Q10^(Delta T/10 K)",lambda d:d["q"]**(d["dt"]/10))),
rule("effective_hill_binding_fraction",
     r"(?:a |the )?reversible binding system follows the Hill equation with Hill coefficient @h@ and half saturation concentration @k@ and free ligand concentration @l@",
     {"h":P,"k":CONC,"l":CONC0},
     ("f",Q,"fractional saturation|fractional occupancy","theta=L^h/(Khalf^h+L^h)",
      lambda d:0.0 if d["l"]==0 else 1/(1+(d["k"]/d["l"])**d["h"]))),
rule("diploid_inbreeding_heterozygote_frequency",
     r"(?:a |the )?diploid two allele population with allele A frequency @p@ has an inbreeding coefficient of @f@",
     {"p":Q,"f":Q},
     ("h",Q,"expected heterozygote frequency under the inbreeding model|expected heterozygote frequency",
      "H=2 p(1-p)(1-F)",lambda d:2*d["p"]*(1-d["p"])*(1-d["f"]))),
rule("double_stranded_complement_base_composition",
     r"(?:a |the )?fully Watson[- ]Crick paired double stranded DNA molecule has a fraction @a@ of all nucleotides as adenine and contains only the four standard bases",
     {"a":Q},
     ("g",Q,"guanine fraction|fraction of all nucleotides as guanine","A=T, G=C, G=(1-2A)/2",
      lambda d:check(d["a"]<=.5,.5-d["a"])),
     ("gc",Q,"GC fraction|GC content","G+C=1-2A",lambda d:check(d["a"]<=.5,1-2*d["a"]))),
rule("binary_biological_classifier_abstract_positive_predictive_value",
     r"(?:an? |the )?abstract binary biological classifier has sensitivity @s@ and specificity @c@ in a population with true positive class prevalence @p@",
     {"s":Q,"c":Q,"p":Q},
     ("v",Q,"positive predictive value|probability of the positive class given a positive classifier result",
      "PPV=s p/[s p+(1-c)(1-p)]",bayes_positive)),
rule("two_source_frequency_admixture",
     r"(?:a |the )?new abstract gene pool is formed solely from source A at allele contribution fraction @w@ and source B with allele X frequencies @a@ and @b@ in the two sources respectively",
     {"w":Q,"a":Q,"b":Q},
     ("p",Q,"initial frequency of allele X in the mixture|mixture allele X frequency","p=w pA+(1-w)pB",
      lambda d:d["w"]*d["a"]+(1-d["w"])*d["b"])),
rule("constant_environment_exponential_population_decline",
     r"(?:an? |the )?abstract population of original size @n@ decreases exponentially with a constant per capita loss rate of @k@ and no births or migration for @t@",
     {"n":CNT,"k":FREQ,"t":T0},
     ("n",NN,"expected final population size|expected remaining population size","N=N0 exp(-kt)",lambda d:d["n"]*math.exp(-d["k"]*d["t"]))),
)
RULES=(*PHYSICS,*CHEMISTRY,*BIOLOGY)

def find_scientific_natural_r31(question,choices):
    """Return one auditable five-field proposal, or an explicit empty result."""
    if not isinstance(question,str) or not 12<=len(question)<=3200:
        return ()
    q=" ".join(question.replace("−","-").split()).rstrip(" .?!")
    q=re.sub(r"(?<=\d)-(?=[A-Za-zµμΩ]+(?:\b|/))"," ",q)
    interpretations={}
    for body,goal in _views(q):
        for model in RULES:
            out=_target(goal,model)
            if out is None:
                continue
            key,display=out
            role,law,op=model.outputs[key]
            # Model symbols in the request are identity-bearing (allele A
            # is not allele a). Common nouns can still match case-folded.
            symbols={m.group() for label in role.names for m in re.finditer(r"(?<=\b)(?:A|B|X)(?=\b)",label)}
            if any(re.search(r"\b"+sym.lower()+r"\b",goal) and not re.search(r"\b"+sym+r"\b",goal) for sym in symbols):
                continue
            for template in model.texts:
                match=_body_regex(template).fullmatch(body)
                if match is None:
                    continue
                values={}; witness=[]
                for name,raw in match.groupdict().items():
                    field=model.fields[name]
                    observation=_observed(raw.strip(),field)
                    if observation is None:
                        break
                    text,value=observation
                    # Keep R31 bounded independently of individual readers.
                    # Negative as well as positive finite values must satisfy
                    # the shared role's domain before proceeding.
                    if (not math.isfinite(value) or abs(value)>=1e90
                            or (field.domain=="count" and value>2**53-1)):
                        break
                    values[name]=value
                    witness.append((name,text,value,field.si))
                if set(values)!=set(model.fields):
                    continue
                identity=(model.name,key,display,tuple(sorted(values.items())))
                interpretations[identity]=(role,law,op,values,tuple(sorted(witness)))
    if len(interpretations)!=1:
        return ()
    (name,key,display,_),(role,law,op,values,witness)=next(iter(interpretations.items()))
    try:
        result=float(op(values))
        if not math.isfinite(result) or not admissible(result,role.domain):
            return ()
        choice=_choice(choices,result,role,display)
    except (ArithmeticError,ValueError,TypeError):
        return ()
    if choice is None:
        return ()
    trace=("complete natural-language physical or abstract-scientific witness",
           *(f"observed {k}={raw} = {value:.17g} {unit}" for k,raw,value,unit in witness),
           f"law={law}",f"derived {key}={result:.17g} {role.si}")
    return ((choice,f"natural_r31:{name}:{key}",result,role.si,trace),)
