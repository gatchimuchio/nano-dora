# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.observed_record_relations import prove,inline_proof

class ObservedRecordRelations(unittest.TestCase):
    def check(self,q,choices,body,index,kind="choice"):
        refs=(("synthetic",body),)
        result=prove(q,tuple(choices),refs,kind)
        self.assertIsNotNone(result,(q,body))
        self.assertEqual(result[0],index)
        self.assertEqual(prove(q,tuple(reversed(choices)),refs,kind),(len(choices)-1-index,result[1]))
    def test_scalar_and_units(self):
        body="**Width:** 4 m\nLength: 500 cm\nStatus: ready\nItems: 9"
        for q,choices,index in (
            ("What is the width?",("400 cm","5 m"),0),
            ("What is the sum of width and length?",("9 m","1 m"),0),
            ("What is the difference between width and length?",("1 m","9 m"),0),
            ("What is the average of width and length?",("4.5 m","5 m"),0),
            ("What is the ratio of width to length?",("0.8","1.25"),0),
            ("What percentage of length is width?",("80%","125%"),0),
            ("What is the percentage change from width to length?",("25%","80%"),0),
            ("What is the maximum of width and length?",("4 m","5 m"),1),
            ("What is the minimum of width and length?",("4 m","5 m"),0),
            ("What is the signed difference between width and length?",("-1 m","1 m"),0),
            ("What is the status?",("ready","waiting"),0),
            ("Which is greater, width or length?",("width","length"),1),
            ("Which is lower, width or length?",("width","length"),0),
        ):
            with self.subTest(q=q):self.check(q,choices,body,index)
    def test_boolean_dates_and_list(self):
        body='First day: 2025-03-01\nLast day: 2025-03-05\nAmount: $120\nMembers: ["Ava","Noah","Lia"]'
        for q,choices,index in (
            ("Is the amount at least $100?",("True: yes","False: no"),0),
            ("Is the amount less than $100?",("True: yes","False: no"),1),
            ("Is the first day before last day?",("True: yes","False: no"),0),
            ("Is the amount between $100 and $140 inclusive?",("True: yes","False: no"),0),
            ("Does members contain Ava?",("True: yes","False: no"),0),
            ("Does members contain Mia?",("True: yes","False: no"),1),
        ):
            with self.subTest(q=q):self.check(q,choices,body,index,"noul")
        self.check("How many items are in members?",("3","4"),body,0)
        self.check("What is the elapsed days between first day and last day?",("4","5"),body,0)
    def test_conflict_unknown_and_rejection(self):
        for q,body,choices in (
            ("What is the width?","Width: 5 m\nWidth: 6 m",("5 m","6 m")),
            ("What is the width?","Width: unknown",("5 m","6 m")),
            ("What is the sum of width and mass?","Width: 5 m\nMass: 2 kg",("7 m","7 kg")),
            ("Does members contain Mia?","Members: Ava and Noah",("True","False")),
            ("What is the width?","Forecast width: 5 m",("5 m","6 m")),
            ("What is the width?","Width: 5 m",("5 m","500 cm")),
            ("What is the ratio of width to length?","Width: 5 m\nLength: 0 m",("1","2")),
        ):
            with self.subTest(q=q):self.assertIsNone(prove(q,choices,(("s",body),)))
    def test_inline(self):
        self.assertEqual(inline_proof("Initial value: 20\nFinal value: 30\nWhat is the percentage change from initial value to final value?",("50%","30%"))[0],0)
