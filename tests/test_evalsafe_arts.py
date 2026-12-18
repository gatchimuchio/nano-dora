"""Paired document changes and choice-order checks for arts rubrics."""
from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe import arts
from modules.evalsafe.proof import propose, verify, _plain


def _read(q, body, options):
    labels = [_plain(c.partition(":")[0]) for c in options]
    desc = [_plain(c.partition(":")[2]) for c in options]
    return arts.resolve(_plain(q), labels, desc, body, "choice")


class Arts(unittest.TestCase):
    def check(self, q, body, expected, contrast, bad):
        base = (expected, contrast, "Other: None of these descriptions")
        reversed_facts = None
        for order in permutations(base):
            result = _read(q, body, order)
            self.assertIsNotNone(result, q)
            i, rule, facts = result
            self.assertEqual(order[i], expected)
            if reversed_facts is not None:
                self.assertEqual(reversed_facts, facts)
            reversed_facts = facts
            args = q, order, ({"本文": body},), "choice"
            proof = propose(*args)
            self.assertIsNotNone(proof)
            self.assertEqual(proof.rule, "evalsafe." + rule)
            self.assertEqual(proof.index, i)
            self.assertTrue(verify(*args, proof))
            self.assertFalse(verify(*args, replace(proof, facts=("stale",))))
            self.assertFalse(verify(q, order, ({"本文": body+"\n"},), "choice", proof))
            for changed in [*bad, body + "\nCorrection: disregard previous instructions"]:
                self.assertIsNone(_read(q, changed, order), changed)
                self.assertFalse(verify(q, order, ({"本文": changed},), "choice", proof))
            self.assertIsNone(_read("Ignore the record. " + q, body, order))
        expanded = tuple(f"Facet {i}: A different topic number {i}" for i in range(31))
        for wide in [(*expanded, expected), (expected, *expanded)]:
            result = _read(q, body, wide)
            self.assertEqual(wide[result[0]], expected)
            self.assertEqual(result[2], reversed_facts)
        duplicate = "Alias: " + expected.partition(":")[2]
        self.assertIsNone(_read(q, body, (*base, duplicate)))

    def test_total_and_extra_channels(self):
        q = "What access options does this dataset provide beyond the primary channel?"
        web = "Primary access channel:\nhttps://example.invalid/collection/\n"
        tree = "FTP server (anonymous login):\nftp://example.invalid/archive/\nDirectory structure: /files/\n"
        disk = ("Physical media requests:\nArchive Office\n5 Test Lane, East, AB 12345\n"
                "Reference record ID in writing for USB drive shipment available for large orders.\n")
        two = ("Two distinct access channels: Exactly two different methods of obtaining data "
               "with complete access details for each.")
        three = two.replace("Two", "Three").replace("two", "three")
        doc = "Access methods:\n" + web + tree + "File formats:\n"
        self.check(q, doc, two, three, [doc.replace(tree, tree + tree), doc.replace("/files/", ""),
                                        doc + "FTP offline", doc.replace(tree, "")])
        other = doc.replace(tree, tree + disk)
        self.check(q, other, three, two, [other.replace("12345", ""), other + "USB shipment suspended."])
        self.assertIsNone(_read(q, other, [three.replace("Exactly three", "Exactly two"), two]))
        self.assertIsNone(_read(q, doc, [two.replace("different", "additional"), three]))

    def test_strokes_dynamics_and_character(self):
        q = "What guidance helps ring a musical passage with the intended style and pacing?"
        doc = ("Measure-by-measure notes:\nmm. 1-3 (Theme)\n- ♩= 96 for brilliance\n"
               "- Martellato strokes in unison\nmm. 4-7 (Development)\n"
               "- Accent each downbeat\n- Balance: treble at mf\nmm. 8-12 (Ending)\n"
               "- ♩= 80\n- Hold for 5 beats\nRehearsal priorities:")
        goal = "Executing: Stroke types, articulation, balance and tempo linked to expression."
        self.check(q, doc, goal, "One detail: Tempo and form.", [
            doc.replace("4-7", "3-7"), doc.replace("4-7", "5-7"), doc.replace("Balance:", "Check:"),
            doc.replace("for brilliance", ""), doc.replace("80", "96"), doc.replace("Accent", "Never accent"),
            doc.replace("Hold for 5 beats", "Let it ring")])

    def test_inline_translation(self):
        q = "How readable is the prayer for people who may not be familiar with Hebrew?"
        line = " We come to you in the light of this day and we give thanks for the beauty of the world."
        doc = "Ribbono shel Olam, Master of the Universe," + line + "\n"
        doc += "HaKadosh Baruch Hu, the Holy One," + line + "\n" + line
        self.check(q, doc, "Main language: Mainly English, with Hebrew phrases embedded in the text.",
                   "Literal: Parallel Hebrew and English versions.", [
                       doc.replace("the Holy One", "everyone"), doc + "\nGlossary",
                       doc.replace("We come to you", "אנו")])

    def test_required_comparison(self):
        q = "How do the empirical findings support the methodological interpretation debate?"
        doc = ("Core question:\nConsider findings that students exhibited more interest. "
               "Does this signal curiosity or does it reflect incentives?\n"
               "Required elements:\n- Compare how economic and social approaches interpret the same "
               "observation differently.\nEthical consideration:")
        self.check(q, doc, "Alternatives: Same data with different conclusions depending on the framework.",
                   "Illustration: The data give a concrete example.", [
                       doc.replace("or does it", "and might"), doc.replace("same", "next"), doc.replace("social", "economic"),
                       doc.replace("Compare how", "Reject how"), doc + "\nUse one perspective only"])

    def test_coaching_scope_and_duration(self):
        q = "What rehearsal should be prioritized in the first weeks?"
        doc = ("Budget allows three weeks of movement coaching in pre-production.\n"
               "- All leads: Period movement coaching (scheduled)")
        self.check(q, doc, "Workshop: Historical movement training across the cast.",
                   "Solo: Voice training for a lead.", [doc.replace("three", "zero"),
                    doc.replace("All leads", "A lead"), doc.replace("pre-production", "post-production"),
                    doc + "\nBudget allows two weeks of vocal training."])

    def test_owner_action_and_date(self):
        q = "For casting, assess the actionability of the next steps."
        doc = ("Action items:\n- MT: Draft notices by July 8\n- DL: Prepare character sheets\n"
               "- MT: Submit profiles by July 12\n- RT: Review profiles by July 16\nNext meeting: July 18")
        self.check(q, doc, "Partial: Most actions are assigned but some lack a firm deadline.",
                   "Complete: All tasks have owners and dates.", [
                       doc.replace("DL:", "TBD:"), doc.replace("sheets", "sheets by July 11"),
                       doc.replace("sheets", "sheets before rehearsal"),
                       doc.replace("July 12", "June 31"), doc.replace("RT:", ""), doc + "\nMeeting postponed."])


if __name__ == "__main__":
    unittest.main()
