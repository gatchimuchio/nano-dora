# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r44_finite_logic import infer


class R44FiniteLogic(unittest.TestCase):
    def check(self,q,choices,expected,numeric=False):
        result=infer(q,choices,numeric_only=numeric)
        self.assertIsNotNone(result,(q,choices))
        self.assertEqual(result[0],expected)
        self.assertEqual(infer(q,tuple(reversed(choices)),numeric_only=numeric),(len(choices)-1-expected,*result[1:]))
        return result[1]

    def test_categorical_universal_existential(self):
        cases=(
            ("All painters are artists. All artists are workers. Which conclusion necessarily follows?",("All painters are workers","Some painters are workers","No workers are painters"),0),
            ("All painters are artists. No artists are doctors. Which statement must be true?",("Some painters are doctors","No painters are doctors","Some painters are artists"),1),
            ("Some painters are artists. All artists are workers. Which statement must be true?",("No workers are painters","All workers are painters","Some painters are workers"),2),
            ("Some painters are not artists. All painters are workers. Which statement must be true?",("Some workers are not artists","All workers are artists","No workers are artists"),0),
            ("All painters are artists. Some workers are painters. Which statement must be false?",("Some workers are artists","No workers are artists","All workers are painters"),1),
            ("No painters are artists. Some workers are painters. Which statement could be true?",("All workers are artists","Some painters are artists","Some workers are artists"),2),
            ("Some painters are artists. Which statement is neither entailed nor contradicted?",("All painters are artists","Some painters are artists","No painters are artists"),0),
            ("Only workers are painters. Some painters are artists. Which statement must be true?",("No artists are workers","Some artists are workers","All artists are painters"),1),
            ("Not all painters are artists. All painters are workers. Which statement must be true?",("No painters are workers","All workers are artists","Some workers are not artists"),2),
            ("All painters are both artists and workers. Some painters are painters. Which statement must be true?",("Some artists are workers","No artists are workers","All workers are painters"),0),
            ("No painters are either artists or workers. Which statement must be true?",("Some workers are painters","No painters are workers","All artists are workers"),1),
            ("There exists at least one painter who is an artist. All artists are workers. Which statement must be true?",("All painters are workers","No painters are workers","Some painter is a worker"),2),
        )
        # Last case uses singular name consistently rather than guessing morphology.
        cases=cases[:-1]+(("There exists at least one painter who is an artist. All artist are worker. Which statement must be true?",("All painter are worker","No painter are worker","Some painter is a worker"),2),)
        for q,options,i in cases:
            with self.subTest(q=q):self.check(q,options,i)

    def test_propositional_models(self):
        cases=(
            ("Let P, Q and R be propositions. If P then Q. If Q then R. P. Which statement must be true?",("Not R","Q and R","Not Q"),1),
            ("The propositions are P, Q, R. P only if Q. Not Q. Which statement must be true?",("P","R","Not P"),2),
            ("Let P and Q be boolean variables. P if and only if Q. P is false. Which statement must be true?",("Not Q","Q"),0),
            ("The propositions are P, Q. Either P or Q, but not both. P. Which statement must be true?",("Q","Not Q"),1),
            ("The propositions are P, Q, R. Neither P nor Q. R. Which statement must be true?",("P","Q","R"),2),
            ("The propositions are P, Q, R. Exactly 2 of P, Q, R are true. P. Q. Which statement must be true?",("Not R","R"),0),
            ("The propositions are P, Q, R. At most 1 of P, Q, R is true. Q. Which statement must be true?",("R","Not P and not R","P"),1),
            ("The propositions are P, Q, R. At least 2 of P, Q, R are true. Not P. Which statement must be true?",("P","Not Q","Both Q and R"),2),
            ("If the valve is open, the lamp is on. The valve is open. What is the truth value of the lamp is on?",("true","false","undetermined"),0),
            ("If the valve is open, the lamp is on. The lamp is not on. What is the truth value of the valve is open?",("true","false","undetermined"),1),
            ("The propositions are P, Q, R. P implies Q.",(),None),
            ("The propositions are P, Q, R. If P then Q. R. What is the truth value of Q?",("true","false","undetermined"),2),
            ("The propositions are P, Q. P or Q. Which statement must be false?",("Neither P nor Q","P","Q"),0),
            ("The propositions are P, Q. P and Q. Which statement could be true?",("Not P","P","Not Q"),1),
            ("The propositions are P, Q, R. P. Which statement is neither entailed nor contradicted?",("P","Not P","Q"),2),
            ("The propositions are P, Q. P if Q. Q. Which statement must be true?",("Not P","P"),1),
        )
        for q,options,i in cases:
            if i is None:continue
            with self.subTest(q=q):self.check(q,options,i)

    def test_proposition_model_counts(self):
        for premise,expected in (("P or Q",6),("P and Q",2),("P if and only if Q",4),("Exactly 1 of P, Q, R is true",3),("At most 1 of P, Q, R is true",4)):
            q=f"The propositions are P, Q, R. {premise}. How many truth assignments satisfy all the premises?"
            with self.subTest(q=q):self.check(q,(str(expected+1),str(expected),str(expected-1)),1,True)

    def test_arrangements(self):
        cases=(
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Bo is immediately before Cy. Who is at position 2?",("Ava","Bo","Cy"),1,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is first. Bo is not next to Ava. What position does Bo occupy?",("1","2","3"),2,True),
            ("Ava, Bo, Cy, Dee are arranged in a row from left to right. Ava is first. Dee is exactly 2 positions after Ava. Bo is immediately to the left of Dee. Who must be last?",("Cy","Dee","Ava"),0,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is strictly between Bo and Cy. What position does Ava occupy?",("1","2","3"),1,True),
            ("Ava, Bo, Cy, Dee occupy distinct positions 1 through 4. There are exactly 2 people between Ava and Dee. Ava is before Dee. Cy is before Bo. Which arrangement is possible?",("Dee, Ava, Bo, Cy","Ava, Bo, Dee, Cy","Ava, Cy, Bo, Dee"),2,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Which arrangement is impossible?",("Bo, Cy, Ava","Ava, Cy, Bo","Cy, Ava, Bo"),0,False),
            ("Ava, Bo, Cy are arranged in a row from left to right. Ava is ahead of Bo. Who is first?",("Ava","Bo","Cy"),None,False),
            ("Ava, Bo, Cy, Dee occupy distinct positions 1 through 4. Ava is immediately before Bo. How many valid arrangements are possible?",("4","6","8"),1,True),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is not at position 1. Ava is immediately after Bo. Cy is last. Which statement must be true?",("Ava is first","Bo is last","Bo is first"),2,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Cy is after Ava. Which statement cannot be true?",("Bo is first","Cy is last","Bo is last"),0,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is not immediately before Bo. Bo is last. Which statement must be true?",("Cy is first","Ava is first","Ava is last"),1,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Which statement could be true?",("Ava is last","Bo is first","Cy is first"),2,False),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Which statement is neither entailed nor contradicted?",("Bo is last","Ava is before Bo","Bo is before Ava"),0,False),
        )
        for q,options,i,num in cases:
            with self.subTest(q=q):
                if i is None:self.assertIsNone(infer(q,options))
                else:self.check(q,options,i,num)

    def test_sampling(self):
        setup="An urn contains 2 red balls and 3 blue balls."
        cases=(
            ("2 balls are drawn uniformly at random without replacement.","What is the probability of drawing exactly 1 red ball?",("3/5","2/5","1/2"),0),
            ("2 balls are drawn uniformly at random with replacement.","What is the probability of drawing exactly 1 red ball?",("3/5","12/25","1/2"),1),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability of drawing at least 1 red ball?",("3/5","2/5","7/10"),2),
            ("2 balls are drawn uniformly at random with replacement.","What is the probability of drawing at most 1 red ball?",("21/25","12/25","4/25"),0),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability of drawing only red balls?",("1/5","1/10","2/5"),1),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability of drawing no red balls?",("1/5","2/5","3/10"),2),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability that all draws have the same color?",("2/5","3/5","1/5"),0),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability that all draws have different colors?",("2/5","3/5","1/5"),1),
            ("2 balls are drawn uniformly at random with replacement.","What is the probability that the first draw is blue?",("2/5","1/5","3/5"),2),
            ("2 balls are drawn uniformly at random with replacement.","What is the probability of drawing red, blue in that order?",("6/25","12/25","9/25"),0),
            ("2 balls are drawn uniformly at random without replacement.","What is the probability of drawing red, red in that order?",("2/5","1/10","3/10"),1),
            ("2 balls are drawn uniformly at random with replacement.","What is the probability of drawing exactly 1 red ball and 1 blue ball?",("6/25","9/25","12/25"),2),
        )
        for experiment,q,choices,i in cases:
            with self.subTest(q=q):self.check(f"{setup} {experiment} {q}",choices,i,True)

    def test_rejections(self):
        cases=(
            ("All makers are miners. No makers are miners. Some makers are makers. Which statement must be true?",("Some makers are miners","No makers are miners")),
            ("All makers are miners. Which statement must be true?",("Some makers are miners","No makers are miners")),
            ("All makers are miners. Which statement must be true?",("All makers are miners","Only miners are makers")),
            ("All makers are miners. Which statement must be true?",("All makers are miners","No makers are nurses")),
            ("The propositions are P, Q. P. Not P. Which statement must be true?",("P","Q")),
            ("The propositions are P, Q. P. Which statement must be true?",("P","R")),
            ("The propositions are P, Q, R. P and Q or R. Which statement must be true?",("P","Q")),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Bo is before Ava. Who is first?",("Ava","Bo","Cy")),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Who is first?",("Ava","Bo","Cy")),
            ("Ava, Bo, Cy occupy distinct positions 1 through 3. Ava is before Bo. Which arrangement is possible?",("Ava, Bo, Cy","Ava, Cy, Bo")),
            ("An urn contains 2 red balls and 3 blue balls. 2 balls are drawn. What is the probability of drawing exactly 1 red ball?",("3/5","12/25")),
            ("An urn contains 2 red balls and 3 blue balls. 2 balls are drawn uniformly at random without replacement. What is the probability of drawing exactly 1 red ball?",("3/5","60%")),
            ("An urn contains 2 red balls and 3 blue balls. 6 balls are drawn uniformly at random without replacement. What is the probability of drawing exactly 1 red ball?",("3/5","60%")),
        )
        for q,c in cases:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
        self.assertIsNone(infer("Let P and Q be propositions. P. Which statement must be true?",("P","Not P"),numeric_only=True))


if __name__=="__main__":unittest.main()
