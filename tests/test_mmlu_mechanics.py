"""Independent inputs for dimensional and algebraic evidence."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_mechanics import infer


class EquationUnitTests(unittest.TestCase):
    def choose(self, q, answer, *others):
        trace = None
        for options in permutations((answer, *others)):
            proof = infer(q, options)
            self.assertIsNotNone(proof, q)
            self.assertEqual(options[proof[0]], answer)
            self.assertTrue(proof[1].startswith("mechanics_"))
            trace = trace or proof[1:]
            self.assertEqual(proof[1:], trace)

    def test_affine_roles(self):
        self.choose("Solve the equation 2z + 9 = 5z - 3.", "4", "6", "-4")
        self.choose("What is the value of w in w / 3 = −2?", "w = -6", "w = 6", "w = 3")
        self.choose("Solve 5 over 4 = n over 2.", "2 and 1 over 2", "2", "none of these")
        self.choose("Solve the equation −0.012 = 0.03v.", "-0.4", "0.4")
        self.choose("Evaluate -4(a + 2) for a = 3.", "-20", "-4", "20")
        for q in ("Solve the equation x = x.", "Solve 0x = 5.", "Solve x = y.",
                  "Solve 1 0 = 2u.", "What is the value of x in y = 5?",
                  "Solve 1 / 0 = 2x.", "Evaluate -2(y+1) for z=4.", "Solve 2x = 8 unless x>0."):
            self.assertIsNone(infer(q, ("4", "5")), q)
        self.assertIsNone(infer("Solve 2y = 8.", ("4", "4.00", "5")))
        self.assertIsNone(infer("Solve 2y = 8.", ("x = 4", "y = 5")))
        self.assertIsNone(infer("Solve 2y = 8.", ("Y = 4", "y = 5")))
        self.assertIsNone(infer("What is the value of a in 2A = 8?", ("4", "5")))

    def test_affine_inputs_generated(self):
        for slope in (-7, -3, 2, 9):
            for offset in (0, 3, 11):
                for solution in range(-6, 7):
                    q = f"Solve {slope}t+{offset}={slope*solution + offset}."
                    self.choose(q, str(solution), str(solution+1))

    def test_both_roots_required(self):
        question = "Solve 2x^2 + 5x - 3 = 0."
        self.choose(question, "-3, 1/2", "-3, 0", "-3/2, 1")
        self.assertIsNone(infer(question, ("1/2,-3", "-3,1/2")))
        self.assertIsNone(infer("Solve x^2 + 2x + 1 = 0.", ("-1,-1", "0,1")))

    def test_ratios_and_representation(self):
        self.choose("Which ratio can form a proportion with 5 over 7?", "10 over 14", "14 over 10")
        self.choose("Which ratio cannot form a proportion with 5 over 7?", "14 over 10", "10 over 14")
        self.choose("Which ratios are equal to 6:9?", "4:6;8:12", "4:6;6:8")
        self.choose("Write 4 and 3 over 6 as an improper fraction in simplest form.", "9 over 2", "27 over 6")
        self.choose("Write 18 over 24 in simplest form.", "3 over 4", "6 over 8")
        self.choose("Write 2 over 11 as a decimal.", "0.18 repeating", "0.1818")
        self.choose("What is 34 / 7?", "4 remainder 6", "5 remainder 1")
        self.assertIsNone(infer("Write 1 over 3 as a decimal.", ("0.3 repeating", "0.33 repeating")))

    def test_prime_bases_and_logarithms(self):
        self.choose("Write the prime factorization of 72.", "2^3 • 3^2", "8 • 9", "2^2 • 3^3")
        self.choose("Write 12 • 12 • 12 using exponents.", "12^3", "3^12")
        self.choose(r"Evaluate $\log_9 3$.", "1/2", "2", "1")
        self.assertIsNone(infer("Write the prime factorization of 24.", ("8 • 3", "6 • 4")))

    def test_si_dimensions(self):
        self.choose("A force of 1 N acts on a mass of 250 g. What is the acceleration?", "4 m/s^2", "250 m/s^2")
        self.choose("A train travels a distance of 75 m in 5 s. Determine the speed of the train.",
                    "15 m/s", "5 m/s")
        self.choose("What is the volume in liters of a rectangular tank that measures 10 cm by 2 m by 500 mm?",
                    "100 L", "10 L")
        self.choose("What is the complement of a 25° angle?", "65°", "155°")
        self.choose("What is the supplement of a 25° angle?", "155°", "65°")
        self.assertIsNone(infer("A car travels a distance of 10 m in 2 s. Determine the speed of the car.",
                                ("5 km/h", "3 km/h")))

    def test_network_duality(self):
        stem = "Three capacitors each of 6 µF are connected in "
        tail = ", the equivalent capacitance of the system will be"
        self.choose(stem+"parallel"+tail, "18 µF", "2 µF", "6 µF")
        self.choose(stem+"series"+tail, "2 µF", "18 µF", "6 µF")
        self.choose("Three resistors each of 6 ohms are connected in series, "
                    "the equivalent resistance of the system will be", "18 ohms", "2 ohms")
        self.assertIsNone(infer(stem+"series"+tail, ("2 ohms", "18 ohms")))
        self.choose("An electric heater takes 2 amperes from a 100-volt line. What is its power rating?",
                    "200 W", "50 W")
        self.choose("When 80 J are put into a device that puts out 20 J of useful work, "
                    "the efficiency of the device is", "25%", "75%")


    def test_discount_composition(self):
        self.choose("A lamp is list-priced at $1,500. It is discounted at 25% and 20%. What is the net price?",
                    "$900", "$825", "$1,125")
        self.choose("What is the net cost of a $5.25 bag discounted at 10%?", "$4.73", "$4.72")
        self.choose("How can you express the discount series 50-50% as a single discount?",
                    "75%", "25%", "100%")
        q = "If the list price of a box is $25 and the net price is $20, what is the "
        self.choose(q+"percentage discount?", "20%", "25%")
        self.choose(q+"amount of discount?", "$5", "$20")
        for condition in ("10% or 15%", "15% plus tax", "110%", "-50%", "10% unless returned"):
            self.assertIsNone(infer(f"What is the net cost of a $10 bag discounted at {condition}?",
                                    ("$9", "$8.50", "$15")))
        self.assertIsNone(infer(q+"amount of discount?", ("$5", "$5.00", "$20")))
        self.assertIsNone(infer(q+"percentage discount?", ("20%", "$20")))

    def test_denominator_roles(self):
        fact = "A kite sells for $10. It costs the retailer $8. "
        ask = "Find the percent markup based on the "
        self.choose(fact+ask+"selling price.", "20%", "25%")
        self.choose(fact+ask+"cost.", "25%", "20%")
        self.choose(fact+"Find the dollar markup.", "$2", "$8")
        self.choose("The markup on a cup is 50% based on the cost. "+ask+"selling price.",
                    "33(1/3)%", "50%")
        for basis, price in (("selling price", "$9"), ("cost", "$9.60")):
            self.choose(f"A jar sells for $12. The markup is 25% based on the {basis}. Find the cost.",
                        price, "$12", "$3")
        self.choose("Find the markup in dollars on $800 worth of stock at retail if the cost is "
                    "60% of selling price.", "$320", "$480")
        self.choose("The selling price of a car which cost $5,000 is $4,000. "
                    "What percent is the selling price of the cost?", "80%", "125%")
        self.assertIsNone(infer("A jar sells for $12. The markup is 25%. Find the cost.",
                                ("$9", "$9.60")))

    def test_scales(self):
        self.choose("What is the measure of an angle that turns through 1/6 of a complete circle?",
                    "60°", "30°")
        self.choose("A map uses a scale of 2 inches equals 9 miles. How many miles are represented by "
                    "6 inches on this map?", "27", "54")
        self.choose("A truck gets 16 miles per gallon of gasoline. How many gallons of gasoline would "
                    "the truck need to travel 40 miles?", "2.5 gallons", "640 gallons")
        q = "Each story of a building is 3 meters tall. If the height of the building is {} meters, "
        q += "how many floors does the building have?"
        self.choose(q.format(30), "10", "9")
        self.assertIsNone(infer(q.format(29), ("10", "9")))
