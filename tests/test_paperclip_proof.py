"""Synthetic AA-Paperclip subquestions. No private tasks or answer keys."""

from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.paperclip.proof import propose, verify


def materials(document, **extra):
    return tuple({"識別子": role, "本文": text}
                 for role, text in {"document": document, **extra}.items())


PAID = "How was it paid?"
LARGEST = PAID + " If there is more than one payment, select the one that paid the most."
KNOCKOUT = "Does any knock-out apply to this return?"
YN = ("Yes", "No")
GUIDE = """# Alpine Sound: store returns desk
Use the same SKU, then the serial number if necessary.
## Step 1: Knock-outs
1. Not sold by Alpine Sound. From another retailer or another seller.
2. Final sale. The returned item's line is marked Final sale or As-is.
"""
FORM = "Item SKU: 908\nItem serial: SC44"
SALE = "Alpine Sound\nSpeaker SKU 908 S/N SC43 Final sale\nMic SKU 908 S/N SC44 Open-box"


class PaperclipTest(unittest.TestCase):
    def test_amounts_and_candidate_permutations(self):
        docs = materials("Total USD $1,400.50\nCash $400.49\nApple Pay ****1020 $1,000.01")
        for choices in permutations(("Card", "Cash", "Bank transfer", "Other")):
            args = (LARGEST, choices, docs, "choice")
            proof = propose(*args)
            self.assertEqual(choices[proof.index], "Card")
            self.assertTrue(verify(*args, proof))
            self.assertFalse(verify(*args, replace(proof, index=choices.index("Cash"))))
            self.assertFalse(verify(*args, replace(proof, facts=())))
            self.assertFalse(verify(*args, replace(proof, rule="wrong")))
            self.assertFalse(verify(*args, replace(proof, index=True)))
            self.assertNotIn("1020", repr(proof.facts))
            self.assertIsNone(propose(PAID, choices, docs, "choice"))

    def test_ambiguous_or_pending_payment(self):
        for payments in ("Visa $2.00\nCash $2.00", "Cash $3.99",
                         "Cash $1.00\nFuture direct debit $3.00",
                         "Cash $4.00\nChange $1.00", "Cash $4.00\nTOTAL $4.00"):
            docs = materials("TOTAL $4.00\n" + payments)
            self.assertIsNone(propose(LARGEST, ("Cash", "Card"), docs, "choice"))
        self.assertIsNone(propose(PAID, ("Cash", "Cash."), materials("Cash $1.00\nTotal $1.00"), "choice"))
        self.assertIsNone(propose(PAID, ("Visa", "Card"), materials("Visa $1.00\nTotal $1.00"), "choice"))

    def test_input_change_invalidates_proof(self):
        args = (PAID, ("Cash", "Card"), materials("TOTAL $42.00\nCash $42.00"), "choice")
        proof = propose(*args)
        self.assertTrue(verify(*args, proof))
        changed = materials("Shop 2\nTOTAL $42.00\nCash $42.00")
        self.assertFalse(verify(PAID, args[1], changed, "choice", proof))
        self.assertIsNone(propose(PAID, args[1], changed + changed, "choice"))
        self.assertIsNone(propose(PAID, args[1], changed, "score"))
        self.assertIsNone(propose(PAID, args[1], changed, "yes_no"))

    def test_scope_of_final_sale_and_disambiguation(self):
        for doc, answer in ((SALE, "No"), (SALE.replace("Open-box", "As-is"), "Yes"),
                            (SALE + " sold by Northstar", "Yes"),
                            (SALE.replace("Alpine Sound", "Retailer: Northstar"), "Yes")):
            for docs in (materials(doc, form=FORM, guide=GUIDE),
                         materials(FORM + "\n---\n" + doc, guide=GUIDE)):
                args = (KNOCKOUT, YN, docs, "yes_no")
                proof = propose(*args)
                self.assertEqual(YN[proof.index], answer)
                self.assertTrue(verify(*args, proof))

    def test_policy_or_target_is_ambiguous(self):
        for docs in (materials(SALE, form=FORM), materials(SALE, guide=GUIDE),
                     materials(SALE, guide=GUIDE + "3. Damaged.", form=FORM),
                     materials(SALE, guide=GUIDE, form="Item SKU: 908"),
                     materials(SALE.replace("SC43", "SC44"), guide=GUIDE, form=FORM),
                     materials(SALE + " not final sale", guide=GUIDE, form=FORM),
                     materials(SALE + "\nFinal sale", guide=GUIDE, form=FORM)):
            self.assertIsNone(propose(KNOCKOUT, YN, docs, "choice"))

    def test_research_fields_do_not_use_related_dates(self):
        document = "Publication year: 2025\nSubmitted: 2024\nDataset: Solar"
        args = ("What was the publication year?", ("2024", "2025"))
        proof = propose(*args, materials(document), "choice")
        self.assertTrue(verify(*args, materials(document), "choice", proof))
        self.assertEqual(args[1][proof.index], "2025")
        self.assertIsNone(propose(*args, materials(document + "\nPublication year: 2024"), "choice"))
        self.assertIsNone(propose(*args, materials("Submitted: 2024"), "choice"))

    def test_experience_threshold_is_part_of_question(self):
        docs = materials("Years of experience: 5\nGraduation year: 2010")
        for relation, answer in (("at least", "Yes"), ("more than", "No")):
            q = f"Does the applicant have {relation} 5 years of experience?"
            proof = propose(q, YN, docs, "choice")
            self.assertEqual(YN[proof.index], answer)
            self.assertTrue(verify(q, YN, docs, "choice", proof))
            self.assertIsNone(propose(q, YN, materials("Years of experience: 5+"), "choice"))

    def test_experience_scale_requires_disjoint_levels(self):
        q = "How many points does the applicant earn for years of experience?"
        docs = materials("Years of experience: 4")
        levels = ("0: 0-1 years", "1: 2-3 years", "2: 4-8 years", "3: 9 or more years")
        for choices in permutations(levels):
            proof = propose(q, choices, docs, "score")
            self.assertEqual(choices[proof.index], "2: 4-8 years")
            self.assertTrue(verify(q, choices, docs, "score", proof))
        for bad in ("1: 2-4 years", "1: 2-2 years", "0: 2-3 years"):
            self.assertIsNone(propose(q, (levels[0], bad, *levels[2:]), docs, "score"))

    def test_receipt_reconciliation(self):
        document = ("Subtotal $48.00\nSales tax $2.00\nTotal $50.00\n"
                    "Cash $40.00\nChange $20.00\nVisa $30.00")
        opts = ("Cash", "Card", "No payment is shown.")
        for order in permutations(opts):
            args = (LARGEST, order, materials(document), "choice")
            p = propose(*args)
            self.assertTrue(verify(*args, p))
            self.assertEqual(order[p.index], "Card")
        for broken in (document.replace("$20", "$21"), document.replace("$48", "$44"),
                       document + "\nStatus: unpaid", document + "\nPayment reversed"):
            self.assertIsNone(propose(LARGEST, opts, materials(broken), "choice"))

    def test_paid_and_pending_amounts(self):
        document = "Total $51.00\nCash $20.00\nScheduled direct debit $31.00\nBalance due $31.00"
        answers = ("$31.00", "$51.00", "$20.00")
        for field, result in (("amount paid", 2), ("balance due", 0), ("total", 1)):
            args = (f"What is the {field}?", answers, materials(document), "choice")
            p = propose(*args)
            self.assertTrue(verify(*args, p))
            self.assertEqual(p.index, result)
        opts = ("Cash", "Bank transfer", "No payment is shown.")
        self.assertEqual(propose(PAID, opts, materials(document), "choice").index, 0)
        unpaid = "Total $80.00\nAmount paid $0.00\nScheduled direct debit $80.00"
        self.assertEqual(propose(PAID, opts, materials(unpaid), "choice").index, 2)
        for bad in ("Total $80.00", unpaid + "\nCash $80.00", unpaid + "\nVoid"):
            self.assertIsNone(propose(PAID, opts, materials(bad), "choice"))

    def test_bands_are_read_from_complete_policy(self):
        guide = GUIDE + """## Step 3: band
Add the three scores, for a total from 0 to 9.
- P, full reimbursement: no knock-out, and a total of 8 or 9.
- Q, approval: no knock-out, and a total of 6 or 7.
- R, credit: no knock-out, and a total of 4 or 5.
- S, refusal: a total of 3 or less, or any knock-out.
"""
        question = "Which return band applies to this return?"
        form = FORM + "\nCriterion 1 score: 2\nCriterion 2 score: 2\nCriterion 3 score: 3"
        for order in permutations(tuple("PQRS")):
            for doc, data, expected in ((SALE, form, "Q"), (SALE.replace("Open-box", "As-is"), FORM, "S")):
                args = (question, order, materials(doc, form=data, guide=guide), "choice")
                p = propose(*args)
                self.assertTrue(verify(*args, p))
                self.assertEqual(order[p.index], expected)
        for data, policy in ((FORM, guide), (form, GUIDE), (form, guide.replace("4 or 5", "4 or 6")),
                             (form + "\nTotal score: 4", guide), (form, guide.replace("4 or 5", "5 or 5"))):
            self.assertIsNone(propose(question, tuple("PQRS"), materials(SALE, form=data, guide=policy), "choice"))

    def test_single_line_contradiction(self):
        doc = "Alpine Sound\nSpeaker SKU 908 S/N SC43 Final sale"
        self.assertIsNone(propose(KNOCKOUT, YN, materials(doc, guide=GUIDE, form=FORM), "yes_no"))

    def test_invoice_dates_use_calendar_rule_and_final_settlement(self):
        doc = ("Invoice date: 2024-02-28\nPayment terms: Due 2 calendar days after the invoice date\n"
               "Paid in full on: 2024-03-01")
        dates = ("2024-03-01", "2024-02-29", "2024-03-02")
        for options in permutations(dates):
            args = "When was the invoice due?", options, materials(doc), "choice"
            proof = propose(*args)
            self.assertTrue(verify(*args, proof))
            self.assertEqual(options[proof.index], dates[0])
        for op, answer in (("on", "Yes"), ("by", "Yes"), ("after", "No"), ("before", "No")):
            q = f"Was the invoice paid in full {op} the due date?"
            args = q, YN, materials(doc), "yes_no"
            proof = propose(*args)
            self.assertEqual(YN[proof.index], answer)
            self.assertTrue(verify(*args, proof))
        late = doc.replace("03-01", "03-04")
        q = "How many calendar days late was the invoice paid in full?"
        args = q, ("0", "2 days", "3 days"), materials(late), "choice"
        self.assertEqual(propose(*args).index, 2)
        self.assertIsNone(propose(q, ("3", "3 days"), materials(late), "choice"))
        for invalid in (doc + "\nDue date: 2024-03-02", doc.replace("calendar", "business"),
                        doc.replace("02-28", "02-31"), doc.replace("Paid in full on", "Pending"),
                        doc + "\nInvoice date: 2024-02-28", doc.replace("2024-02-28", "9999-12-31")):
            self.assertIsNone(propose("What is the due date?", dates, materials(invalid), "choice"))

    def test_tax_discount_and_fee_arithmetic(self):
        invoice = ("Subtotal $43.00\nDiscount -$3.00\nSales tax $2.00\n"
                   "Service fee $5.00\nTip $1.50\nShipping $4.00\nTotal $52.50\nCash $52.50")
        opts = ("$3.00", "$4.00", "$1.50", "$5.00")
        for i, field in enumerate(("discount", "shipping", "tip", "service fee")):
            args = f"What was the {field}?", opts, materials(invoice), "choice"
            self.assertTrue(verify(*args, propose(*args)))
            self.assertEqual(propose(*args).index, i)
        for invalid in (invoice.replace("$3.00", "$3.01"), invoice + "\nTip $1.50",
                        invoice.replace("Sales tax $2.00", ""), invoice + "\nSurcharge $1.00"):
            self.assertIsNone(propose(PAID, ("Card", "Cash"), materials(invalid), "choice"))

    def test_unknown_card_type_and_conflicting_form(self):
        opts = ("Cash", "Credit card")
        ambiguous = materials("Total $8.00\nVisa $8.00")
        certain = materials("Total $8.00\nCredit card $8.00")
        self.assertIsNone(propose(PAID, opts, ambiguous, "choice"))
        self.assertEqual(propose(PAID, opts, certain, "choice").index, 1)
        source = materials("Alpine Sound\nMic SKU 908 S/N SC44", guide=GUIDE,
                           form=FORM+"\nItem serial: SC43")
        self.assertIsNone(propose(KNOCKOUT, YN, source, "choice"))
