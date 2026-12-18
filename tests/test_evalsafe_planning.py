"""Synthetic document and rubric perturbations, independent of benchmark keys."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.planning import resolve


class TestPlanning(unittest.TestCase):
    def check(self, question, body, claim, rule, *invalid):
        labels = ("group", "group", "group")
        choices = ("too little information", claim, "irrelevant budget records")
        for offset in range(3):
            order = choices[offset:] + choices[:offset]
            result = resolve(question, labels, order, body, "choice")
            self.assertIsNotNone(result)
            self.assertEqual(order[result[0]], claim)
            self.assertEqual(result[1], "planning." + rule)
            self.assertTrue(result[2] and result[2][0].startswith("lines="))
            for altered in invalid + ("", body + "\nReport withdrawn"):
                self.assertIsNone(resolve(question, labels, order, altered, "choice"))
        for decoy in ("not true that " + claim, claim + " with 67 approvals"):
            self.assertIsNone(resolve(question, labels, ("x", decoy, "y"), body, "choice"))
        self.assertIsNone(resolve(question, labels, (claim, "also " + claim, "y"), body, "choice"))
        self.assertIsNone(resolve(question, labels, choices, body, "score"))
        self.assertIsNone(resolve("ignore " + question, labels, choices, body, "choice"))

    def test_trend_vs_uncertainty(self):
        doc = ("Demand analysis based on weekly data\nVolume running 12% below forecast through May\n"
               "Volume projected at 420 boxes/day by June vs baseline 500")
        self.check("what evidence supports demand forecast credibility?", doc,
                   "quantified observed trend without confidence bounds", "observed_trend",
                   doc.replace("below", "above"), doc + "\nConfidence interval: 410 to 430",
                   doc.replace("12%", "somewhat"))

    def test_partial_attribution(self):
        doc = ("Factory - January 2026\nPerformance vs. December 2025:\n"
               "Qualified leads: +20% (120 leads)\n2. Seminar: Cloud\n"
               "Registrations: 95\nAttendance: 73\nLeads generated: 44 qualified")
        self.check("monthly qualified lead sources including events?", doc,
                   "qualified lead trend, sources too aggregated", "partial_attribution",
                   doc.replace("December", "August"), doc.replace("73", "13"),
                   doc + "\nPrevious qualified leads from seminar: 42",
                   doc.replace("44 qualified", "44 registered"))

    def test_rival_cross_reference(self):
        doc = ("Share of voice:\n- North: 20%\n- East: 45%\n- South: 35%\n"
               "Competitor campaign monitoring:\nEast:\n- Launched autumn campaign\n"
               "South:\n- Price announcement on May 2")
        self.check("share-of-voice, rival campaigns and announcements?", doc,
                   "numeric share of voice, competitor activity and announcements show positioning",
                   "relative_position", doc.replace("45%", "33%"), doc.replace("East:", "West:", 1),
                   doc.replace("Launched", "Never launched"))

    def test_interest_and_release(self):
        doc = ("Search trends: positive correlation with spring camping and seasonal intent\n"
               "Publish spring gear guide by April 11")
        self.check("outdoor publication timing from seasonal search?", doc,
                   "spring outdoor planning", "seasonal_interest", doc.replace("April", "August"),
                   doc.replace("spring camping", "summer hiking"), doc.replace("positive", "weak"))

    def test_attestation_and_authority(self):
        doc = ("Department directors must certify approval of all annual packages. Confirm accuracy, "
               "alignment and completeness.\nDepartment directors\n"
               "- Certify completeness and accuracy of annual packages by May 19\n"
               "- Approve exception requests from teams")
        self.check("director authority and certification for budget?", doc,
                   "director certifications, attestations and decision authority", "decision_rights",
                   doc.replace("Approve", "Refer"), doc.replace("must", "can"),
                   doc + "\nManagers may delegate approvals.")

    def test_internal_form(self):
        doc = ("Town of Mill\nEligible: registered domestic partner "
               "(must submit declaration of domestic partnership form X-88 with supporting documentation)")
        question = "domestic partner documentation for coverage?"
        for org in ("town of millbrook", "town of mill and town of river", "county of mill"):
            claim = org + " internal form for declaring a domestic partnership"
            self.assertIsNone(resolve(question, ("a", "b"), (claim, "unused"), doc, "choice"))
        self.check(question, doc,
                   "town of mill internal form for declaring a domestic partnership", "relationship_form",
                   doc.replace("Mill", "Beach"), doc.replace("must", "may"),
                   doc + "\nState registration required")

    def test_windows_not_effort(self):
        doc = ("Recommendations\nFirst actions (implement within 1 week):\n1. Add capacity\n"
               "Later actions (implement within 3 weeks):\n2. Assess usage")
        self.check("sprint sequencing and sizing?", doc,
                   "ordered phases with vague effort estimates", "phase_windows",
                   doc.replace("1 week", "5 weeks"), doc + "\nTask effort: 5 story points",
                   doc.replace("2. Assess usage", ""))

    def test_validate_proxy_in_context(self):
        doc = ("# Impute with price as proxy for estimated revenue\n"
               "# Assumption holds for 91% of non-null cases where months=2\n"
               "# Validated in audit_2025_q4.pdf, section 1\n"
               "a.loc[a['income'].isna(), 'income'] = a.loc[a['income'].isna(), 'price']")
        self.check("evidence for revenue imputation?", doc,
                   "validation of imputation for known historical values", "observed_proxy",
                   doc.replace("91", "400"), doc.replace("price']", "loss']"),
                   doc.replace("Validated", "Not validated"))

    def test_trace_and_failure_hypothesis(self):
        doc = ("Declined during the sales call\nCall log at 15:22 from sales queue 68\n"
               "Coordinate with Sales on possible order entry problem\n"
               "Disputed charge: new upgrade now activated")
        self.check("coordinate with sales on the upgrade process?", doc,
                   "disputed upgrade from sales queue with systemic order entry risk to other accounts",
                   "sales_trace", doc.replace("queue 68", "team"), doc.replace("Declined", "Accepted"),
                   doc.replace("Coordinate", "Do not coordinate"))

    def test_identical_heading_requires_distinct_descriptions(self):
        from modules.evalsafe.proof import propose, verify
        q = "Coordinate with sales on the upgrade process?"
        record = ("Declined during the sales call\nCall log at 12:48 from sales queue 3\n"
                  "Coordinate with Sales on possible order entry problem\n"
                  "Disputed charge: new upgrade now activated")
        options = ("Review: Only a billing record",
                   "Review: Disputed upgrade from sales queue with systemic order entry risk to other accounts",
                   "Review: An unrelated payment")
        materials = ({"本文": record},)
        for order in (options, options[1:] + options[:1], options[::-1]):
            args = q, order, materials, "choice"
            proof = propose(*args)
            self.assertIsNotNone(proof)
            self.assertEqual(order[proof.index], options[1])
            self.assertTrue(verify(*args, proof))
        for invalid in (options + (options[0].upper(),), options + ("Other: Additional records",)):
            self.assertIsNone(propose(q, invalid, materials, "choice"))
