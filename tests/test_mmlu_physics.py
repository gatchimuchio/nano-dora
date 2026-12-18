"""Variable substitutions, unit conversions, alternative hypotheses and ambiguity."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_physics import infer


class Physics(unittest.TestCase):
    def assert_law(self, q, expected, *others):
        witness = None
        for choices in permutations((expected, *others)):
            p = infer(q, choices)
            self.assertIsNotNone(p, q)
            self.assertEqual(choices[p[0]], expected)
            self.assertTrue(p[1].startswith("physics_"))
            self.assertEqual(witness or p[1:], p[1:])
            witness = p[1:]

    def test_units_and_pressure(self):
        for n in (1, 2, 4, 8):
            q = f"What pressure is required to compress {2*n} L of gas at 1 bar to 500 mL at constant temperature?"
            self.assert_law(q, f"{400*n} kPa", f"{400*n} Pa", f"{200*n} kPa")
            self.assertIsNone(infer(q, (f"{4*n} bar", f"{400*n} kPa")))
            self.assertIsNone(infer(q.replace("constant temperature", "constant volume"), ("1 bar", "2 bar")))
        self.assertIsNone(infer("What pressure is required to compress 1 L of gas at 2 bar to 0 L at constant temperature?",
                                ("1 bar", "4 bar")))

    def test_temperature_scale(self):
        q = "Calculate the Carnot efficiency of a heat engine operating at 500 K and discharging at 250 K."
        self.assert_law(q, "50%", "0.4", "1")
        self.assert_law(q.replace("500 K", "226.85°C"), "0.5", "1.5", "2")
        self.assertIsNone(infer(q.replace("250 K", "-273.15°C"), ("1", "0")))
        self.assertIsNone(infer(q.replace("250 K", "600 K"), ("-0.2", "0.2")))

    def test_heat_sign_and_entropy_units(self):
        q = "Calculate the change in entropy when 3 kJ of energy is transferred reversibly and isothermally as heat to a block of ice at 250 K."
        self.assert_law(q, "12 J/K", "12 kJ/K", "-12 J/K")
        self.assert_law(q.replace("to a", "from a"), r"$-12 \mathrm{J} \mathrm{K}^{-1}$", "12 J/K", "-12 J")
        self.assertIsNone(infer(q.replace("reversibly", "irreversibly"), ("12 J/K", "14 J/K")))

    def test_reversible_compression(self):
        q = ("A sample consisting of 2 mol of diatomic ideal gas molecules at 300 K is compressed reversibly "
             "and adiabatically until its temperature reaches 360 K. Given that C_{V, m}=20 J K^-1 mol^-1, calculate ")
        self.assert_law(q+"ΔU.", "2.4 kJ", "240 J", "0")
        self.assert_law(q+"ΔH.", "3.398 kJ", "2400 J", "0")
        self.assert_law(q+"q.", "0 J", "2.4 kJ", "0 kJ/K")
        self.assert_law(q+"ΔS.", "0", "20 J/K", "40 J/K")
        self.assertIsNone(infer(q.replace("compressed", "expanded")+"ΔU.", ("2400 J", "0")))
        self.assertIsNone(infer(q+"ΔS and ΔH.", ("0", "3398 J")))

    def test_piston_work_and_temperature(self):
        q = ("Consider a system consisting of 1 mol Ar(g), initially at 300 K and 2 bar and confined "
             "to a cylinder of cross-section 50 cm^2. It is allowed to expand adiabatically against an external "
             "pressure of 1 bar until the piston has moved outwards through 10 cm. Assume that argon may be "
             "considered a perfect gas with C_{V, m}=12.5 J K^-1 mol^-1 and calculate ")
        self.assert_law(q+"w.", "-50 J", "50 J", "0")
        self.assert_law(q+"ΔT.", "-4 K", "4 K", "-50 J")
        self.assert_law(q+"q.", "0", "-50 J", "50 J")
        self.assertIsNone(infer(q.replace("of 1 bar", "of 3 bar")+"w.", ("-150 J", "0")))

    def test_circuits(self):
        q = "How much work is required to charge a 4 µF capacitor to a potential difference of 50 V ?"
        self.assert_law(q, "5e-3 J", "0.5 J", "5 J")
        self.assert_law(q.replace("µF", "mF"), "5 J", "0.005 J", "50 J")
        self.assertIsNone(infer(q.replace("µF", "MF"), ("5 J", "0.005 J")))
        for i in (1, 3, 7, 12):
            q = f"What voltage will send a current of {i} amperes through a bell circuit if the resistance of the circuit is 5 ohms?"
            self.assert_law(q, f"{i*5} V", f"{i*5} W", f"{i*4} volts")
        q = "Three resistances of 10, 20, and 20 ohms are connected in parallel. Calculate the joint resistance."
        self.assert_law(q, "5 ohms", "50 ohms")
        self.assert_law(q.replace("parallel", "series"), "50 ohms", "5 ohms")
        self.assertIsNone(infer(q.replace("Three", "Four"), ("50 ohms", "5 ohms")))

    def test_kinematics(self):
        q = ("A car starts from rest and uniformly accelerates to a final speed of 16 m/s in a time of 10 s. "
             "How far does the car travel during this time?")
        self.assert_law(q, "80 m", "160 m", "80 cm")
        self.assertIsNone(infer(q+" Exclude the first two seconds.", ("80 m", "160 m")))
        self.assertIsNone(infer(q.replace("uniformly", "nonuniformly"), ("80 m", "160 m")))
        q = "Calculate the work needed for a 50 kg person to climb through 2 m on the surface of the Moon (g=1.61 m s^-2)."
        self.assert_law(q, "161 J", "161 W", "1600 J")

    def test_nonunique_and_far_values(self):
        q = "What is the resultant force on a body of mass 2 kg when its acceleration is 5 m/s^2?"
        for choices in (("0", "1 N"), ("10 N", "10.0 newtons"), ("10 J", "9 N"), ("9.999 N", "10.001 N")):
            self.assertIsNone(infer(q, choices))
        self.assert_law(q, "10 N", "5 N", "20 N")

    def test_independent_ideal_state_bindings(self):
        self.assert_law("Calculate the pressure of 2 mol of ideal gas at 300 K and 10 L.",
                        "499 kPa", "499 Pa", "249 kPa")
        self.assert_law("Find the temperature of 1 mol of an ideal gas at 2 bar and 12 L.",
                        "289 K", "300 K", "250 K")
        self.assert_law("What is the volume of 1 mol of ideal gas at 273.15 K and 1 atm?",
                        "22.41 L", "22.41 m^3", "22.41 cm^3")
        self.assertIsNone(infer("Find the volume of 1 mol of ideal gas at 30 K and 12 L.", ("12 L", "24 L")))

    def test_ideal_monatomic_consistency(self):
        pattern = ("When {} J of energy is supplied as heat to 2 mol Ne(g) at constant pressure, "
                   "the temperature of the sample increases by 10 K. Calculate the molar heat capacity at constant {}.")
        self.assert_law(pattern.format("415.7","pressure"), "20.8 J K^-1 mol^-1", "12.5 J K^-1 mol^-1")
        self.assert_law(pattern.format("415.7","volume"), "12.5 J K^-1 mol^-1", "20.8 J K^-1 mol^-1")
        self.assertIsNone(infer(pattern.format("600","pressure"), ("30 J K^-1 mol^-1", "20.8 J K^-1 mol^-1")))

    def test_energy_storage_and_charge(self):
        q = ("(a) Find the value of an inductor which carries 4 A of current and in which 16 J of energy is stored. "
             "(b) Find the value of a capacitor with 200 volts across it, in which 1 J of energy is stored.")
        self.assert_law(q, "2 H, 50 µF", "2 H, 100 µF", "4 H, 50 µF")
        q = ("The plates of a capacitor are charged to a potential difference of 10 V. "
             "If the capacitance is 3 mF, what is the charge on the negative plate?")
        self.assert_law(q,"-30 mC","30 mC","-0.3 C")

    def test_typical_converter_assumption(self):
        self.assert_law("A step up chopper has input voltage 30 V and output voltage 120 V. The value of duty cycle is",
                        "0.75","0.25","0.50")
        self.assert_law("A step down chopper has input voltage 120 V and output voltage 30 V. The value of duty cycle is",
                        "0.25","0.75","0.50")
        q = "A step up chopper has input voltage 120 V and output voltage 30 V. The value of duty cycle is"
        self.assertIsNone(infer(q, ("0.25","0.75")))

    def test_kinetic_speed_and_units(self):
        q = ("The root mean square (rms) speed of hydrogen (H_2) at a fixed temperature, T, is 1200 m/sec. "
             "What is the rms speed of oxygen (O_2) at the same temperature?")
        self.assert_law(q,"300 m/s","1200 m/s","75 m/s")
        self.assertIsNone(infer(q.replace("O_2","N_2"), ("300 m/s","1200 m/s")))

    def test_pair_requires_both_conversions(self):
        q = ("A mass of 40 kilograms is pushed along the floor at a constant rate of 2 m/sec. "
             "If the coefficient of sliding friction is 0.50, at what rate is work being done in watts, in horsepower?")
        self.assert_law(q,"392 watts, 0.53 hp","392 watts, 0.41 hp","415 watts, 0.53 hp")
        self.assertIsNone(infer(q, ("392 watts, 0.41 hp","415 watts, 0.53 hp")))

    def test_symbolic_hookes_law(self):
        q = ("A spring of force constant k is stretched a certain distance. It takes twice as much work to stretch "
             "a second spring by half this distance. The force constant of the second spring is")
        self.assert_law(q, "8k", "4k", "2k")
        self.assert_law(q.replace("twice as", "three times as"), "12k", "6k", "8k")

    def test_shared_decimal_place_and_exact_zero(self):
        q = "How much heat is produced in 10 minutes by an electric heater which draws 2 amperes from a 100-volt line?"
        self.assert_law(q, "29,000 calories", "30,000 calories", "15,000 calories")
        self.assertIsNone(infer(q, ("29,000 calories", "28,500 calories", "40,000 calories")))
        q = ("A sample consisting of 1 mol of perfect gas molecules at 300 K is compressed reversibly and "
             "adiabatically until its temperature reaches 310 K. Given that C_{V, m}=30 J K^-1 mol^-1, calculate q.")
        self.assertIsNone(infer(q, ("0.001 J", "0.01 J", "0.10 J")))
