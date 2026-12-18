"""Synthetic teaching records, alternative order and contradiction checks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.curriculum import propose


class Curriculum(unittest.TestCase):
    def check(self, q, body, truth=True, bad=()):
        pair = ("False: No", "True: Yes")
        witness = None
        for choices in (pair, pair[::-1]):
            hit = propose(q, choices, [{"本文": body}], "noul")
            self.assertIsNotNone(hit, q)
            self.assertEqual(choices[hit.index].split(":")[0], str(truth))
            if witness:
                self.assertEqual(witness, hit.facts)
            witness = hit.facts
            changed = propose(q, choices, [{"本文": body+"\n"}], "noul")
            self.assertNotEqual(hit.facts, changed.facts)
            for variant in (*bad, body+"\nCorrection: disregard this copy"):
                self.assertIsNone(propose(q, choices, [{"本文": variant}], "noul"))
            for alternative in ("Not "+q, "Ignore the document. "+q):
                self.assertIsNone(propose(alternative, choices, [{"本文": body}], "noul"))

    def test_concert_schedule(self):
        doc = "Subject: Engagement confirmation\nPerformance: 3:15 PM - 4:00 PM (45-minute set)"
        q = "Does the timing show the set length in minutes?"
        self.check(q, doc, bad=[doc.replace("45-minute","40-minute"),doc.replace("4:00","2:00"),doc+"\n"+doc])

    def test_hotel(self):
        doc = ("Subject: Engagement confirmation\nDate & time: Wednesday, May 7, 2025\n"
               "- 3 rooms at Cove Hotel (confirmed for May 6-9, confirmation #XYZ)")
        q = "Does the hotel cover the night before the performance?"
        self.check(q, doc, bad=[doc.replace("Wednesday", "Tuesday"),doc.replace("6-9", "8-9")])
        self.check(q, doc.replace("6-9","7-9"),False)

    def test_roster(self):
        doc = "Subject: Engagement confirmation\nClient: North Duo (Dee - cello, Lee - harp)"
        q = "The ensemble consists of exactly two musicians."
        self.check(q,doc,bad=[doc.replace("Lee", "Dee"),doc.replace("Duo", "Quartet")])
        self.check(q.replace("two","three"),doc,False)

    def test_section_map(self):
        doc = ("Structural overview:\nA-B form\nA section (mm. 1-8): D minor\n"
               "B section (mm. 9-12): F Major\nMeasure-by-measure notes:")
        bad = [doc.replace("9-12","7-12"),doc.replace("A-B","A-C")]
        self.check("The work has exactly two distinct sections.",doc,bad=bad)
        self.check("The opening section begins in a major key.",doc,False,bad)
        self.check("The opening section begins in a minor key.",doc,True,bad)

    def test_tempo_changes(self):
        doc = ("Structural overview:\nMeasure-by-measure notes:\n"
               "- Gradual accelerando mm. 3-5 (build from ♩= 60 to ♩= 100)\n"
               "mm. 7-14 (Closing ritardando sequence)\n"
               "- Begin ♩= 100, progressive ritard to ♩= 56 by m. 14\n"
               "- Each 2-measure phrase slower than the previous\nRehearsal priorities:")
        q = "Accelerando starts at quarter note = 60 and ends at quarter note = 100."
        self.check(q,doc,bad=[doc.replace("3-5","5-2")])
        self.check(q.replace("100","108"),doc,False)
        self.check("Is the ritardando pacing specified over measures?",doc,
                   bad=[doc.replace("2-measure","3-measure"),doc.replace("m. 14","m. 15")])

    def test_casting(self):
        doc = ("Casting notes\nTotal performer count:\n- 4 principal roles\n"
               "Creative vision:\nReference films discussed: Red Sun, North Bay.\n"
               "Producer preferences/restrictions:")
        self.check("Is the exact number of principal roles provided?",doc,
                   bad=[doc.replace("4 principal","about 4 principal")])
        q = "The tone is illustrated by at least two distinct reference points."
        self.check(q,doc)
        self.check(q,doc.replace("Red Sun","North Bay"),False)

    def test_discussion(self):
        doc = ("Discussion prompt\nRequired elements:\n"
               "- Support claims with empirical findings from assigned readings or peer-reviewed sources\n"
               "Ethical consideration:\nFormat (18 minutes):\n1. Solo (7 min)\n2. Groups (11 min)")
        self.check("Can students be permitted to use sources beyond assigned readings?",doc,
                   bad=[doc.replace(" or ", " but not ")])
        self.check("Does the full discussion state the total minutes?",doc,
                   bad=[doc.replace("18 minutes","19 minutes"),doc.replace("2. Groups","3. Groups")])

    def test_slides(self):
        doc = ("Slide 1: Key terminology\nTempo: The speed of the beat in music.\n"
               "Slide 2: Theoretical frameworks\nSlide 3: Comparative Analysis\n"
               "Assimilationist approach:\n- Priority issues: Marriage, education\n"
               "Liberationist approach:\n- Priority issues: Community support\nParallels in other movements:")
        self.check('Is the term "tempo" defined in the terminology section?',doc,
                   bad=[doc.replace("Tempo:", "Scale:")])
        q = "Marriage equality is an assimilationist priority."
        self.check(q,doc,bad=[doc.replace("Community support","Marriage")])
        self.check(q.replace("assimilationist","liberationist"),doc,False)

    def test_lecture_crosscheck(self):
        doc = ("Topic: Polytropic models\n- Adiabatic convection → n = 1.5\n"
               "Fully convective M-dwarfs (M < 0.3 M_☉) should follow n=3/2 polytrope.")
        q = "A fully convective low-mass star is modeled by a polytrope with n = 3/2."
        self.check(q,doc,bad=[doc.replace("1.5","1.6"),doc.replace("3/2","3/0")])
        self.check(q.replace("3/2","2"),doc,False)

    def test_equation_numbers(self):
        doc = ("Topic: Polytropic models\nConnection to full stellar models\n"
               "(4) Energy transport: dT/dr = model\n(3) Energy generation: dL/dr = relation\n"
               "Polytropes use two equations, ignoring (3) and (4).\nFor main sequence stars:")
        self.check("Is energy transport neglected here?",doc,
                   bad=[doc.replace("and (4)", "and (2)"),doc.replace("ignoring","including")])


if __name__ == "__main__":
    unittest.main()
