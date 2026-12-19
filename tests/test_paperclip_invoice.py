"""Synthetic closed invoice tables, not official AA-Paperclip data."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.capability import propose, verify, admit

class InvoiceExtensions(unittest.TestCase):
    def row(self, document=None):
        if document is None:
            document = ("Invoice\nItem | Quantity | Unit Price | Amount\n"
                        "Bearing | 3 | $12.50 | $37.50\n"
                        "Bolt | 20 | $0.25 | $5.00\nEnd items\n"
                        "Subtotal: $42.50\nDiscount: $2.50\nShipping: $4.00\n"
                        "Sales tax: $3.20\nTotal: $47.20")
        return {"request_id": "paperclip-demo-invoice", "question": "What is the total?",
                "kind": "choice", "candidates": ["$42.50", "$47.20", "$49.70"],
                "materials": [{"識別子": "document", "本文": document}]}

    def test_exact_reconciliation_and_hds(self):
        row = self.row()
        proof = propose("paperclip", row)
        self.assertIsNotNone(proof)
        self.assertEqual(proof.evidence.index, 1)
        self.assertTrue(verify("paperclip", row, proof))
        self.assertEqual(propose("combined", row).evidence.index, 1)
        answer = admit("paperclip", row, proof)
        self.assertEqual(answer["採用"]["本文"], "$47.20")

    def test_inconsistencies_fail_closed(self):
        text = self.row()["materials"][0]["本文"]
        for old, new in (("$37.50", "$37.51"), ("$42.50", "$42.00"),
                         ("$47.20", "$47.21"), ("End items", "More items"),
                         ("Bolt | 20", "Bearing | 20"), ("$2.50", "$50.00"),
                         ("Sales tax: $3.20", "Sales tax: $3.20\nFee: $1.00"),
                         ("$0.25", "€0.25")):
            with self.subTest(old=old, new=new):
                self.assertIsNone(propose("paperclip", self.row(text.replace(old, new))))
        row = self.row()
        row["candidates"].append("USD $47.20")
        self.assertIsNone(propose("paperclip", row))
