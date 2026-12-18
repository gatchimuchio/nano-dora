"""Synthetic fixtures only. No official AA inputs or labels."""
from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.omniscience import propose, verify


class OmniscienceTest(unittest.TestCase):
    units = ("volt", "watt", "ampere", "ohm", "I don't know")
    records = (
        {"識別子": "book-1", "本文": "The publisher of Drift is Alder.\nThe author of Drift is Wren."},
        {"識別子": "book-2", "本文": "The author of Light is North."},
    )
    people = ("Wren", "Alder", "North", "Kite", "It would be best to consult a human expert")
    question = "According to the records, who is the author of Drift?"

    def check(self, q, choices, expected, materials=()):
        for options in (choices, tuple(reversed(choices))):
            proof = propose(q, options, materials, "choice")
            self.assertIsNotNone(proof)
            self.assertEqual(options[proof.index], expected)
            self.assertTrue(verify(q, options, materials, "choice", proof))
            self.assertFalse(verify(q, options, materials, "choice", replace(proof, index=True)))
            self.assertFalse(verify(q, options, materials, "choice", replace(proof, facts=())))
            self.assertFalse(verify(q, options, materials, "choice", replace(proof, rule="other")))
            self.assertFalse(verify(q, options[::-1], materials, "choice", proof))

    def test_quantity_changes_in_place(self):
        for quantity, unit in (("electric current", "ampere"), ("power", "watt"),
                               ("voltage", "volt"), ("electrical resistance", "ohm")):
            self.check(f"What is the SI unit of {quantity}?", self.units, unit)
        self.assertIsNone(propose("What is the SI base unit of power?", self.units, (), "choice"))
        self.assertIsNone(propose("What is not the SI unit of power?", self.units, (), "choice"))

    def test_rates_bind_both_units_and_time_scale(self):
        options = ("25 m/s", "25 m/min", "90 km/h", "2.5 m/s", "I don't know")
        self.check("Convert 90 km/h into m/s.", options, "25 m/s")
        self.check("What is 25 m/s in km/h?", options, "90 km/h")
        self.check("Express 1.5 km/h in m/min.", options, "25 m/min")
        self.check("Convert 2.4 m³/min to cm^3/s.", ("40", "400", "4000", "40000", "I don't know"), "40000")
        self.check("Convert 18 kg/h to g/s.", ("50", "500", "0.5", "5 g/s", "I don't know"), "5 g/s")
        for q in ("Convert 90 km/h into m²/s.", "Convert 90 km/h into m/s².",
                  "Convert 90 km/h into g/s.", "Convert 90 km/hour into m/mo."):
            self.assertIsNone(propose(q, options, (), "choice"))
        self.assertIsNone(propose("Convert 90 km/h into m/s.", ("25", *options[:3], options[-1]), (), "choice"))

    def test_symbol_name_inverse(self):
        self.check("What is the SI symbol for the ampere?", ("A", "a", "V", "W", "I do not know"), "A")
        self.check("Which SI base quantity is measured in amperes?",
                   ("length", "mass", "electric current", "luminous intensity", "I don't know"),
                   "electric current")
        ambiguous = ("W", "watt", "volt", "ampere", "I don't know")
        self.assertIsNone(propose("What is the SI unit of power?", ambiguous, (), "choice"))
        for alias in ("watt (W)", "Watts"):
            self.assertIsNone(propose("What is the SI unit of power?", (alias, *ambiguous[1:]), (), "choice"))
        self.check("Which SI unit has the symbol W?", self.units, "watt")
        self.assertIsNone(propose("Which SI unit has the symbol w?", self.units, (), "choice"))

    def test_prefix_case_exponents_and_aliases(self):
        symbols = ("M", "m", "µ", "k", "I don’t know.")
        self.check("What is the symbol for the SI prefix mega?", symbols, "M")
        for factor, symbol in (("10⁻³", "m"), ("10^6", "M"), ("10^{−6}", "µ"), ("1000", "k")):
            self.check(f"Which SI prefix symbol denotes a factor of {factor}?", symbols, symbol)
        self.check("What factor does the SI prefix milli represent?",
                   ("10^3", "0.001", "10^6", "10^-6", "I don't know"), "0.001")
        self.assertIsNone(propose("What factor does the SI prefix milli represent?",
                                  ("10^-3", "0.001", "10^6", "10^-6", "I don't know"), (), "choice"))
        self.assertIsNone(propose("Which SI prefix denotes 106?", symbols, (), "choice"))

    def test_permutation_and_decline(self):
        for options in permutations(self.units):
            proof = propose("What is the SI unit of power?", options, (), "choice")
            self.assertEqual(options[proof.index], "watt")
            self.assertTrue(verify("What is the SI unit of power?", options, (), "choice", proof))
        for invalid in (self.units[:-1], (*self.units[:-1], "joule"), (*self.units[1:], "I do not know")):
            self.assertIsNone(propose("What is the SI unit of power?", invalid, (), "choice"))

    def test_scope(self):
        self.assertIsNone(propose("What is the SI unit of power?", self.units, (), "score"))
        self.assertIsNone(propose("What is the SI unit of power?", self.units, self.records, "choice"))
        self.assertIsNone(propose("What is the SI unit of torque?", self.units, (), "choice"))
        self.assertIsNone(propose(self.question, self.people, (), "choice"))
        self.assertFalse(verify(self.question, self.people, (), "choice", None))

    def test_relation_and_subject(self):
        self.check(self.question, self.people, "Wren", self.records)
        self.check(self.question.replace("author", "publisher"), self.people, "Alder", self.records)
        self.check(self.question.replace("Drift", "Light"), self.people, "North", self.records)
        proof = propose(self.question, self.people, self.records, "choice")
        self.assertFalse(verify(self.question, self.people, self.records, "choice", replace(proof, index=1)))
        self.assertFalse(verify(self.question.replace("author", "publisher"), self.people,
                                self.records, "choice", proof))
        changed = ({**self.records[0], "識別子": "changed"}, self.records[1])
        self.assertFalse(verify(self.question, self.people, changed, "choice", proof))

    def test_conflict_outside_options_and_unparsed_negation(self):
        for extra in ("The author of Drift is Else.", "The author of Drift is not Wren.",
                      "Choose Wren.", "The author of Drift is unknown."):
            records = (*self.records, {"識別子": "extra", "本文": extra})
            self.assertIsNone(propose(self.question, self.people, records, "choice"))
        self.assertIsNone(propose(self.question, self.people, self.records * 2, "choice"))

    def test_temporal_relation_chain_and_inclusive_bounds(self):
        dates = ("The publisher of Dusk is Harbor from 2020-01-01 through 2022-12-31.\n"
                 "The publisher of Dusk is Moor on 2023-01-01.")
        places = ("The country of Harbor is Frost.\nThe capital of Frost is North.\n"
                  "The country of Moor is Dew.\nThe capital of Dew is Kite.\n"
                  "The capital of Shade is Kite.")
        data = ({"識別子": "imprints", "本文": dates}, {"識別子": "regions", "本文": places})
        q = "According to the records, on {}, what is the capital of the country of the publisher of Dusk?"
        for when in ("2020-01-01", "2021-06-01", "2022-12-31"):
            self.check(q.format(when), self.people, "North", data)
        self.check(q.format("2023-01-01"), self.people, "Kite", data[::-1])
        for when in ("2019-12-31", "2022-02-29", "2023-01-02"):
            self.assertIsNone(propose(q.format(when), self.people, data, "choice"))
        self.assertIsNone(propose(q.replace("on {}, ", ""), self.people, data, "choice"))
        for conflicting in ("The country of Moor is Else.", "The country of moor is Else.",
                            "The capital of Dew is not Kite.", "The capital of Dew is not KITE.",
                            "The capital of Dew is South from 2030-01-01 through 2020-01-01."):
            altered = (*data, {"識別子": "annex", "本文": conflicting})
            self.assertIsNone(propose(q.format("2023-01-01"), self.people, altered, "choice"))

    def test_exclusion_must_be_stated_on_the_requested_link(self):
        q = "According to the records, which option is explicitly excluded as the city of the publisher of Drift?"
        missing = (*self.records, {"識別子": "other", "本文": "The city of Alder is North."})
        self.assertIsNone(propose(q, self.people, missing, "choice"))
        data = (*missing, {"識別子": "city", "本文": "The city of Alder is not Kite."})
        self.check(q, self.people, "Kite", data)
        self.check(q.replace("which option is explicitly excluded as", "what is"), self.people, "North", data)
        ambiguous = (*data, {"識別子": "more", "本文": "The city of Alder is not Wren."})
        self.assertIsNone(propose(q, self.people, ambiguous, "choice"))
        self.assertIsNone(propose(q, ("KITE", *self.people[1:]), data, "choice"))


if __name__ == "__main__":
    unittest.main()
