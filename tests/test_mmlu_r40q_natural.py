# SPDX-License-Identifier: Apache-2.0
"""Independent natural-language known values for every R40 algebraic family."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_r40q_registry import FAMILIES,infer

# No evaluation questions/options are used. Every expected result is specified
# separately from the equation implementation, with units where applicable.
ROWS=(
("newtonian_object","A 5 kg block accelerates at 3 m/s^2. What is the net force?","15 N"),
("uniform_acceleration","A car with constant acceleration starts from rest and accelerates at 2 m/s^2 for 4 s. What is its final velocity?","8 m/s"),
("ideal_hooke_spring","An ideal linear spring has stiffness 8 N/m and extension 0.5 m. What is stored energy?","1 J"),
("constant_parallel_work","A constant force in the direction of displacement has force magnitude 3 N and distance 4 m. What is the work done?","12 J"),
("rotating_shaft","A rotating shaft has torque 3 N*m, angular speed 10 rad/s and efficiency 80%. What is output power?","24 W"),
("small_angle_pendulum","A small angle simple pendulum has length 2 m and gravity 8 m/s^2. What is its oscillation period?","3.14159 s"),
("circular_motion","An object in uniform circular motion has radius 2 m and speed 4 m/s. What is centripetal acceleration?","8 m/s^2"),
("linear_elastic_rod","A uniform linearly elastic rod under axial load has axial load 100 N and area 10 mm^2 and elastic modulus 2 GPa. What is axial strain?","0.005"),
("uniform_axial_column","A uniform column with pinned ends has length 2 m and elastic modulus 1 Pa and area moment of inertia 4 m^4. Find critical buckling load.","9.86960 N"),
("cantilever_tip","A uniform cantilever beam with point load at its free end has tip force 6 N and length 2 m and Young's modulus 4 Pa and second moment of area 2 m^4. What is the tip deflection?","2 m"),
("ohmic_resistor","A 10 ohm resistor is connected across 20 V. How much power does it dissipate?","40 W"),
("dc_source_load","A dc source with series internal resistance and a resistive load has source voltage 12 V and internal resistance 2 ohm and load resistance 4 ohm. What is delivered power?","16 W"),
("series_resistor_pair","What is the equivalent resistance of two resistors in series with first resistance 20 ohm and second resistance 10 ohm?","30 ohm"),
("parallel_resistor_pair","Two resistors in parallel have first resistance 6 ohm and second resistance 3 ohm. What is total resistance?","2 ohm"),
("ideal_capacitor","An ideal capacitor has capacitance 2 F and voltage 3 V. What is its stored energy?","9 J"),
("ideal_inductor","An ideal inductor has inductance 2 H and current 3 A. Find stored energy.","9 J"),
("rc_filter","A first-order RC low-pass filter has resistance 10 kohm and capacitance 100 uF. What is its time constant?","1 s"),
("ideal_transformer","An ideal transformer has primary turns 200 and secondary turns 50 and primary voltage 120 V. What is secondary voltage?","30 V"),
("sinusoidal_inductive_reactance","An ideal inductor under sinusoidal steady state has inductance 2 H and frequency 1 Hz. What is reactance magnitude?","12.56637 ohm"),
("sinusoidal_capacitive_reactance","An ideal capacitor under sinusoidal steady state has capacitance 1 F and frequency 1 Hz. What is capacitive reactance?","0.159155 ohm"),
("steady_electric_charge","A constant electric current has current 2 A and duration 4 s and voltage 3 V. Find electrical energy transferred.","24 J"),
("sensible_heating","A sample heated without phase change has mass 2 kg and specific heat 4 J/(kg*K) and temperature difference 5 K. Find heat transferred.","40 J"),
("latent_heat","Complete melting at constant temperature has mass 2 kg and specific latent heat 50 J/kg. What is the required heat?","100 J"),
("ideal_gas","An ideal gas has a pressure of 100 kPa and a volume of 2 L and absolute temperature of 300 K. Find gas amount in mol.","0.08018"),
("isothermal_ideal_gas","A fixed amount of ideal gas compressed isothermally has initial pressure 100 kPa, initial volume 4 L and final volume 2 L. Find final pressure.","200 kPa"),
("isobaric_ideal_gas","A closed ideal gas heated at constant pressure has initial temperature 200 K, final temperature 300 K and initial volume 2 L. Find final volume.","3 L"),
("hydrostatic_uniform_liquid","A static uniform liquid has density 1000 kg/m^3 and gravity 10 m/s^2 and depth 2 m and surface pressure 100 kPa. What is absolute pressure?","120 kPa"),
("archimedes_displacement","An immersed object has fluid density 1000 kg/m^3 and gravitational acceleration 10 m/s^2 and displaced volume 2 L. Find buoyant force.","20 N"),
("steady_incompressible_flow","Steady incompressible pipe flow has inlet area 4 m^2 and inlet speed 2 m/s and outlet area 2 m^2. What is outlet speed?","4 m/s"),
("plane_wall_conduction","Steady conduction through a homogeneous flat wall has thermal conductivity 2 W/(m*K) and area 4 m^2 and thickness 0.5 m and temperature difference 10 K. What is heat transfer rate?","160 W"),
("wave_propagation","A traveling wave has speed 10 m/s and frequency 2 Hz. What is wavelength?","5 m"),
("photon_vacuum","A photon in vacuum has frequency 1e15 Hz. Find wavelength.","299.792458 nm"),
("positive_thin_lens_real","A thin converging lens producing a real image has object distance 3 m and focal length 2 m. Find image distance.","6 m"),
("solution_molarity","An aqueous solution has solute amount 0.2 mol and volume 500 mL. Find molarity.","0.4 mol/L"),
("solute_conservation","A dilution with no solute loss has initial molarity 2 M and initial volume 1 L and final volume 4 L. Find final concentration.","0.5 M"),
("ideal_binary_raoult","An ideal binary solution following Raoult's law has component one liquid mole fraction 25% and pure component one vapor pressure 200 kPa and pure component two vapor pressure 100 kPa. Find total vapor pressure.","125 kPa"),
("mass_fraction_mixture","A binary mass mixture has first component mass 3 kg and second component mass 1 kg. Find first component mass fraction.","75%"),
("first_order_half_life","A first-order decay process has decay constant 0.1 1/s. What is the half-life?","6.93147 s"),
("single_beer_lambert","An ideal Beer-Lambert law has molar absorptivity 5 L/(mol*m) and path length 2 m and molar concentration 0.1 M. Find absorbance.","1"),
("hardy_weinberg_diploid","A population in Hardy-Weinberg equilibrium has recessive homozygote frequency 9%. What is heterozygote frequency?","42%"),
("allele_count_diploid","A diploid biallelic sample has first homozygote count 10, heterozygote count 20 and second homozygote count 10. Find first allele frequency.","50%"),
("ecosystem_productivity","An ecosystem with measured productivity has gross primary production 100 and respiration 30. Find net primary production.","70"),
("single_generation_population","A closed population over one census interval has initial population 100, births 30 and deaths 10. Find final population.","120"),
("complete_cohort","An abstract closed cohort with complete follow up has cohort size 100 and new cases 20. What is cumulative incidence?","20%"),
("binary_diagnostic_confusion","A hypothetical binary classification confusion matrix has true positives 40 and false positives 10 and true negatives 30 and false negatives 20. What is accuracy?","70%"),
("risk_ratio_cohorts","Two cohorts with complete incidence observations have first cohort size 100, first cohort cases 30, second cohort size 100 and second cohort cases 15. What is relative risk?","2"),
("right_triangle","A right triangle has first leg 3 m and second leg 4 m. What is hypotenuse?","5 m"),
("rectangle","A rectangle has length 3 and width 4. What is diagonal?","5"),
("circle","A circle has diameter 4. What is area?","12.56637"),
("arithmetic_progression","An arithmetic sequence has first term 2 and common difference 3 and number of terms 4. What is sum of terms?","26"),
("positive_quadratic_root","A quadratic equation with exactly one positive real root has quadratic coefficient 1, linear coefficient 1 and constant coefficient -6. Find positive root.","2"),
("independent_event_pair","Two independent events have first event probability 50% and second event probability 25%. What is probability at least one event occurs?","62.5%"),
("bayesian_binary_partition","A binary hypothesis and evidence model has prior hypothesis probability 20%, true hypothesis likelihood 90% and alternative likelihood 10%. What is posterior hypothesis probability?","9/13"),
("standardized_score","A standardized test score has raw score 14, mean score 10 and standard deviation 2. Find z-score.","2"),
("weighted_two_value_mean","A combined sample mean of two groups has first group mean 10 and second group mean 20 and first group count 3 and second group count 1. What is combined mean?","12.5"),
("single_product_business","A single product firm with constant unit variable cost has quantity sold 50 and unit selling price $12 and unit variable cost $8 and fixed cost $100. What is profit?","$100"),
("single_product_breakeven","A single-product company at break even has unit price $20 and unit variable cost $10 and fixed cost $100. What is break-even quantity?","10"),
("linear_supply_demand_equilibrium","A competitive market in equilibrium with linear supply and demand has demand intercept 100, demand slope magnitude 2, supply intercept 10 and supply slope 1. What is equilibrium quantity?","40"),
("expenditure_identity","An economy using expenditure GDP accounting has consumption 100, investment 20, government purchases 30, exports 15 and imports 5. Find GDP.","160"),
("gdp_price_deflator","An economy with nominal and real output measured for the same period has nominal output 120 and real output 100. Find GDP deflator.","120"),
("simple_interest","A hypothetical loan with simple interest has initial principal $100, periodic interest rate 10% and period count 2. What is final amount?","$120"),
("balance_sheet","A balanced balance sheet has total assets $150 and total liabilities $70. Find equity.","$80"),
("inventory_balance","An inventory with no shrinkage or other unrecorded stock movements has opening inventory 100, units purchased 20 and units sold 50. Find closing inventory.","70"),
("straight_line_depreciation","An asset using straight-line depreciation has acquisition cost $100, salvage value $20, useful life 4 and elapsed periods 2. Find book value.","$60"),
("cpu_execution","A CPU executing one workload has instruction count 200000 and CPI 2 and clock rate 2 MHz. What is execution time?","0.2 s"),
("cache_latency","A single-level cache with additive miss penalty has hit time 1 ms, miss penalty 10 ms and miss rate 10%. What is AMAT?","2 ms"),
("amdahl_processor","A parallel workload following Amdahl's law has parallel fraction 80% and number of processors 4. What is speedup?","2.5"),
("constant_data_link","A data link with constant effective transfer rate has transferred data size 10 MB and effective transfer rate 20 Mbps. What is transfer time?","4 s"),
("little_queue","A steady-state queue with stationary long run averages has arrival rate 2 1/s and mean time in system 3 s. What is mean system occupancy?","6"),
("stipulated_proportional_award","A hypothetical award allocated in direct proportion to fixed shares has total award $100 and claimant share 25%. What is claimant award?","$25"),
("stipulated_day_interest","A stipulated judgment with simple interest on an explicitly supplied day count basis has principal $120 and annual simple interest rate 10% and elapsed days 30 and day count denominator 360. What is interest?","$1"),
("parallel_test_reliability","A parallel test reliability model has original reliability 50% and test length multiplier 3. What is predicted reliability?","75%"),
("experimental_effect_size","Two experimental groups with common standard deviation have first group mean 20 and second group mean 10 and common standard deviation 5. Find Cohen's d.","2"),
("historical_year_interval","A historical interval within a single numbered era has starting year 100 and ending year 103. What is inclusive year count?","4"),
("hypothetical_two_outcome_utility","A stipulated expected utility model with two exhaustive outcomes has first outcome utility 4, second outcome utility 10 and first outcome probability 50%. What is expected utility?","7"),
("representative_fraction_map","A map with representative fraction scale has scale denominator 100000 and map distance 2 cm. What is ground distance?","2 km"),
("image_aspect_ratio","A rectangular image with square pixels has pixel width 600 and pixel height 300. What is aspect ratio?","2"),
("equal_share_score","A stipulated scoring rule giving equal points per correct response and no other gains or deductions has correct response count 12 and points per correct response 2. What is score?","24"),
("right_triangle_unitless","A right triangle has first leg 3 and second leg 4. What is hypotenuse?","5"),
("rectangle_physical","A rectangle has length 3 m and width 4 m. What is area?","12 m^2"),
("circle_physical","A circle has diameter 4 m. What is area?","12.56637 m^2"),
)
class R40Natural(unittest.TestCase):
    def test_every_family_natural_and_reverse(self):
        self.assertEqual({f.name for f in FAMILIES},{r[0] for r in ROWS})
        for family,q,v in ROWS:
            cs=(v,"-999999","999999")
            with self.subTest(family=family):
                p=infer(q,cs)
                self.assertIsNotNone(p,q)
                self.assertEqual(p[0],0,p)
                self.assertEqual(p[1],"r40_closure_"+family,p)
                self.assertEqual(infer(q,cs[::-1])[0],2)
                self.assertIsNone(infer(q,(v,*cs)))
    def test_inverses_and_multi_law_closure(self):
        rows=(
            ("An object has net force 48 N and mass 12 kg. Find acceleration in m/s^2.",("4","5","6")),
            ("An object has mass 2 kg and kinetic energy 16 J. What is speed?",("4 m/s","8 m/s","2 m/s")),
            ("A car with constant acceleration starts from rest and has acceleration 2 m/s^2 and displacement 16 m. What is elapsed time?",("4 s","8 s","2 s")),
            ("A capacitor has charge 12 C and stored energy 18 J. Find voltage.",("3 V","6 V","9 V")),
            ("An ideal transformer has primary turns 20 and secondary turns 5 and secondary current 8 A. Find primary current.",("2 A","4 A","16 A")),
            ("A population in Hardy-Weinberg equilibrium has heterozygote frequency 0 and dominant homozygote frequency 1. What is second allele frequency?",("0","0.5","1")),
            ("A right triangle has hypotenuse 13 and first leg 5. Find area.",("30","60","65")),
            ("A historical interval within a single numbered era has starting year 103 and ending year 100. What is inclusive year count?",("4","3","5")),
            ("Arithmetic progression has first term 2 and last term 14 and common difference 3. Find sum.",("40","30","20")),
            ("A processor executing one workload has instruction count 1000000 and clock frequency 2 MHz and execution time 1 s. Find cycles per instruction.",("2","1","0.5")),
        )
        for q,cs in rows:
            with self.subTest(q=q):
                p=infer(q,cs);self.assertIsNotNone(p,q);self.assertEqual(p[0],0,p)
    def test_scope_missing_duplicate_contradiction_and_ambiguous_root_abstain(self):
        qs=(
          ("A block has mass 5 kg. Find net force.",("15 N","10 N")),
          ("A block has mass 5 kg and acceleration 3 m/s^2 and mass 6 kg. Find net force.",("15 N","18 N")),
          ("A block has mass 5 kg and acceleration 3 kg. Find net force.",("15 N","10 N")),
          ("A block has mass 5 kg and acceleration 3 m/s^2 and unrelated force 8 N. Find net force.",("15 N","18 N")),
          ("A resistor has resistance 10 ohm and voltage 20 V and current 5 A. Find power.",("40 W","100 W")),
          ("A capacitor has capacitance 2 F and stored energy 9 J. Find voltage.",("3 V","-3 V")),
          ("A triangular polygon has first leg 3 and second leg 4. Find hypotenuse.",("5","7")),
          ("An object in uniform circular motion has radius 2 m and speed 4 m/s and centripetal acceleration 5 m/s^2. Find period.",("3.14 s","2 s")),
          ("A solution has volume 0 L and amount 2 mol. Find molarity.",("0 M","2 M")),
          ("A binary hypothesis and evidence model has prior hypothesis probability 20%, true hypothesis likelihood 0 and alternative likelihood 0. What is posterior hypothesis probability?",("0","1")),
          ("A single-level cache with additive miss penalty has hit time 1 ms, miss penalty 10 ms and miss rate 10% and hit probability 50%. Find AMAT.",("2 ms","6 ms")),
          ("An asset using straight-line depreciation has acquisition cost $100, salvage value $20, useful life 4 and elapsed periods 5. Find book value.",("$0","$20")),
          ("A quadratic equation with exactly one positive real root has quadratic coefficient 1, linear coefficient -3 and constant coefficient 2. Find positive root.",("1","2")),
          ("A hypothetical award allocated in direct proportion to fixed shares has total award $100 and claimant share 125%. Find claimant award.",("$125","$25")),
          ("A resistor has 10 ohm and 20 V. Find power in euros.",("40","50")),
        )
        for q,cs in qs:
            with self.subTest(q=q):self.assertIsNone(infer(q,cs))
    def test_prose_role_order_and_unit_identity(self):
        qs=(
          "A resistor has 20 volts as its voltage and 10 ohms as its resistance. Find power.",
          "A resistor has resistance 10 ohm. Its voltage is 20 V. Find power.",
          "A resistor has voltage 20 V and resistance 10 ohm. Find power.",
          "What is power of a resistor with 10 ohm resistance and 20 V voltage?",
        )
        for q in qs:
            with self.subTest(q=q):
                p=infer(q,("40 W","4 W","2 W"));self.assertIsNotNone(p,q);self.assertEqual(p[0],0)
if __name__=="__main__":unittest.main()
