# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r44_series_records import infer


class SeriesRecords(unittest.TestCase):
    def check(self,prefix,q,choices,i=0,num=True):
        source=f"{prefix}. {q}?"
        result=infer(source,choices,numeric_only=num)
        self.assertIsNotNone(result,(source,choices))
        self.assertEqual(result[0],i,(source,result))
        self.assertEqual(infer(source,tuple(reversed(choices)),numeric_only=num),(len(choices)-1-i,*result[1:]))
        return result[1]

    def test_sequence_aggregate(self):
        seq="The recorded sequence is 1, 3, 2, 2, 5"
        cases=(
            ("sum",("13","12"),0),
            ("count",("4","5"),1),
            ("distinct count",("4","5"),0),
            ("mean",("2","13/5"),1),
            ("median",("2","3"),0),
            ("mode",("3","2"),1),
            ("minimum",("1","2"),0),
            ("maximum",("4","5"),1),
            ("range",("3","4"),1),
            ("population variance",("46/25","2"),0),
            ("sample variance",("2","23/10"),1),
            ("mean absolute deviation from the mean",("28/25","6/5"),0),
            ("sum of squares",("42","43"),1),
            ("sum of absolute values",("13","12"),0),
            ("interquartile range using median of halves",("2","5/2"),1),
        )
        for op,choices,i in cases:
            with self.subTest(op=op):self.check(seq,"What is the "+op+" of the sequence",choices,i)
        self.check(seq,"What is the sum of the first 3 values",("6","5"))
        self.check(seq,"What is the mean of the last 2 values",("3","7/2"),1)

    def test_sequence_steps_and_positions(self):
        seq="The complete sequence is 1, 3, 2, 2, 5"
        cases=(
            ("What is the value at position 2 in the sequence",("3","1"),0),
            ("What is the position of the first occurrence of 2 in the sequence",("2","3"),1),
            ("What is the position of the last occurrence of 2 in the sequence",("4","3"),0),
            ("What is the 2nd largest distinct value in the sequence",("2","3"),1),
            ("What is the 3rd smallest value in the sequence",("2","3"),0),
            ("How many values in the sequence are at least 2",("3","4"),1),
            ("How many values in the sequence are below 3",("3","4"),0),
            ("How many values in the sequence are between 2 and 3 inclusive",("2","3"),1),
            ("How many values in the sequence are between 2 and 5 exclusive",("1","4"),0),
            ("How many values in the sequence are equal to 2",("1","2"),1),
            ("What is the number of increases in the sequence",("2","1"),0),
            ("What is the number of decreases in the sequence",("2","1"),1),
            ("What is the number of unchanged steps in the sequence",("1","3"),0),
            ("What is the number of nondecreasing steps in the sequence",("2","3"),1),
            ("What is the number of nonincreasing steps in the sequence",("2","4"),0),
            ("What is the number of strict direction changes in the sequence",("2","1"),1),
            ("What is the number of inversions in the sequence",("2","3"),0),
            ("What is the number of strict local peaks in the sequence",("2","1"),1),
            ("What is the number of strict local valleys in the sequence",("0","1"),0),
            ("What is the length of the longest strictly increasing run in the sequence",("3","2"),1),
            ("What is the length of the longest strictly decreasing run in the sequence",("2","3"),0),
            ("What is the length of the longest nondecreasing run in the sequence",("2","3"),1),
            ("What is the length of the longest nonincreasing run in the sequence",("3","2"),0),
            ("What is the length of the longest constant run in the sequence",("1","2"),1),
            ("What is the length of the longest alternating run in the sequence",("3","4"),0),
            ("What is the length of the longest contiguous run of values at least 2 in the sequence",("2","4"),1),
            ("What is the net change in the sequence",("4","6"),0),
            ("What is the total absolute change in the sequence",("5","6"),1),
            ("What is the sum of positive changes in the sequence",("5","6"),0),
            ("What is the sum of magnitudes of negative changes in the sequence",("2","1"),1),
            ("What is the mean signed step in the sequence",("1","3/2"),0),
            ("What is the mean absolute step in the sequence",("1","3/2"),1),
            ("What is the largest one-step increase in the sequence",("3","2"),0),
            ("What is the largest one-step decrease in the sequence",("3","1"),1),
            ("What is the largest absolute one-step change in the sequence",("3","2"),0),
            ("What is the largest absolute decrease from an earlier to a later value in the sequence",("2","1"),1),
            ("What is the largest absolute increase from an earlier to a later value in the sequence",("4","3"),0),
            ("What is the maximum sum of any 2 consecutive values in the sequence",("5","7"),1),
            ("What is the minimum sum of any 2 consecutive values in the sequence",("4","5"),0),
            ("What is the maximum mean of any 3 consecutive values in the sequence",("2","3"),1),
            ("What is the sum of all lag-2 products in the sequence",("18","19"),0),
            ("What is the sum of absolute lag-2 differences in the sequence",("4","5"),1),
        )
        for q,choices,i in cases:
            with self.subTest(q=q):self.check(seq,q,choices,i)
        self.check("The sequence is -1, 2, -3, 0, 4","What is the number of strict adjacent sign crossings in the sequence",("1","2"),1)

    def test_sequence_properties(self):
        for seq,prop,i in (
            ("1, 2, 3","strictly increasing",0),("4, 4, 5","strictly increasing",1),
            ("4, 3, 1","strictly decreasing",0),("4, 3, 3","strictly decreasing",1),
            ("1, 1, 3","nondecreasing",0),("1, 2, 1","nondecreasing",1),
            ("4, 4, 3","nonincreasing",0),("4, 3, 4","nonincreasing",1),
            ("5, 5, 5","constant",0),("5, 5, 6","constant",1),
            ("1, 2, 2, 1","palindromic",0),("1, 2, 3, 1","palindromic",1),
            ("1, 3, 5","arithmetic",0),("1, 3, 9","arithmetic",1),
            ("1, 3, 9","geometric",0),("1, 3, 5","geometric",1)):
            with self.subTest(prop=prop,seq=seq):self.check("The sequence is "+seq,"Is the sequence "+prop,("Yes","No"),i,False)

    def test_paired_operations(self):
        prefix="The paired observations are (1, 2), (2, 4), (3, 3)"
        cases=(
            ("population covariance",("1/3","1/2"),0),
            ("sample covariance",("1/3","1/2"),1),
            ("squared Pearson correlation",("1/4","1/2"),0),
            ("least squares slope of y on x",("3/2","1/2"),1),
            ("least squares intercept of y on x",("2","3"),0),
            ("dot product",("18","19"),1),
            ("sum of squared differences",("5","6"),0),
            ("mean squared difference",("5/2","5/3"),1),
            ("mean absolute difference",("1","2"),0),
            ("mean signed difference y minus x",("2","1"),1),
            ("maximum absolute difference",("2","3"),0),
            ("Manhattan distance",("2","3"),1),
            ("squared Euclidean distance",("5","6"),0),
            ("number of equal pairs",("2","1"),1),
            ("number of pairs with y greater than x",("2","1"),0),
            ("number of pairs with y less than x",("1","0"),1),
            ("sum of row products",("19","18"),0),
            ("sum of row ratios y to x",("4","5"),1),
        )
        for op,choices,i in cases:
            with self.subTest(op=op):self.check(prefix,"What is the "+op+" of the paired observations",choices,i)
        self.check(prefix,"What is the least squares predicted y at x = 4",("4","5"))
        self.check(prefix,"What is the sign of the covariance of x and y",("positive","negative","zero"),0,False)

    def test_records(self):
        prefix=("The complete records are Alpha, Beta, Gamma, Delta. "
                "Alpha has team=red and sales=10 and cost=5 and weight=1. "
                "Beta has team=red and sales=20 and cost=7 and weight=2. "
                "Gamma has team=blue and sales=15 and cost=8 and weight=1. "
                "Delta has team=blue and sales=2 and cost=1 and weight=3")
        cases=(
            ("How many records have team is red",("2","3"),0,True),
            ("How many records satisfy sales is greater than 8 and cost is at least 7",("3","2"),1,True),
            ("How many records satisfy sales is greater than 15 or team is blue",("3","2"),0,True),
            ("How many records satisfy sales is greater than the value of cost",("3","4"),1,True),
            ("What fraction of records have sales is at least 10",("3/4","1/4"),0,True),
            ("What percentage of records satisfy team is blue",("0.5","50%"),1,True),
            ("What is the total of sales across records where team is red",("30","17"),0,True),
            ("What is the mean of sales across records where team is blue",("17","17/2"),1,True),
            ("What is the population variance of sales across records where team is red",("25","50"),0,True),
            ("How many distinct combinations of team and weight occur across records",("3","4"),1,True),
            ("How many distinct team values occur across records where sales is at least 10",("2","1"),0,True),
            ("What is the weighted mean of sales using weight across records where team is blue",("5","21/4"),1,True),
            ("What is the sum of row products of sales and weight across records",("71","70"),0,True),
            ("What is the sum of row ratios of sales and cost across records where team is blue",("31/8","32/8"),0,True),
            ("What is the maximum of row differences of sales and cost across records",("13","12"),0,True),
            ("What is the mean of row absolute differences of sales and cost across records where team is red",("8","9"),1,True),
            ("What is the sum of row sums of sales and cost across records where team is blue",("26","25"),0,True),
            ("What is the ratio of total sales to total cost across records where team is red",("2","5/2"),1,True),
            ("Which team has the highest total sales across records",("red","blue"),0,False),
            ("Which team has the lowest average sales across records",("red","blue"),1,False),
            ("Which team has the highest population variance sales across records",("blue","red"),0,False),
            ("Which team has the most records where sales is at least 10",("blue","red"),1,False),
            ("How many distinct team values occur in exactly 2 records",("2","1"),0,True),
            ("What is the largest group size by team across records where sales is at least 10",("1","2"),1,True),
            ("Which record has the largest row product of sales and weight across records",("Beta","Alpha","Gamma","Delta"),0,False),
            ("Which record has the smallest ratio of sales and cost across records",("Delta","Gamma","Beta","Alpha"),1,False),
            ("Which record has the largest difference of sales and cost across records",("Beta","Alpha","Gamma","Delta"),0,False),
            ("Do all records satisfy sales is greater than the value of cost",("No","Yes"),1,False),
            ("Do any records satisfy sales is at least 20",("Yes","No"),0,False),
            ("Do no records satisfy cost is less than 0",("No","Yes"),1,False),
        )
        for q,choices,i,num in cases:
            with self.subTest(q=q):self.check(prefix,q,choices,i,num)

    def test_rejections(self):
        cases=(
            ("The sequence is 1, 2, ...", "What is the sum of the sequence",("6","7")),
            ("The sequence is 1, 2, 3","What is the next value",("4","5")),
            ("The sequence is 1, 1, 2, 2","What is the mode of the sequence",("1","2")),
            ("The sequence is 1, 2, 3","What is the sum of the first 4 values",("6","7")),
            ("The sequence is 1, 2, 3","What is the mean of the sequence",("2","2.0")),
            ("The sequence is 3, 2, 1","What is the largest one-step increase in the sequence",("0","1")),
            ("The sequence is 0, 0, 0","Is the sequence geometric",("Yes","No")),
            ("The paired observations are (1, 2), (1, 4)","What is the least squares slope of y on x of the paired observations",("1","2")),
            ("The paired observations are (1, 2), (1, 4)","What is the squared Pearson correlation of the paired observations",("0","1")),
            ("The complete records are Alpha, Beta. Alpha has team=red and score=4","What is the sum of score across records",("4","5")),
            ("The complete records are Alpha, Beta. Alpha has team=red and score=4. Beta has team=blue","What is the sum of score across records where team is red",("4","5")),
            ("The complete records are Alpha, Beta. Alpha has team=red and score=4. Beta has team=blue and score=3","How many records satisfy score is at least 3 and team is red or team is blue",("1","2")),
            ("The complete records are Alpha, Beta. Alpha has team=red and score=4. Beta has team=blue and score=4","Which team has the highest sum score across records",("red","blue")),
            ("The complete records are Alpha, Beta. Alpha has score=4 and weight=0. Beta has score=3 and weight=0","What is the weighted mean of score using weight across records",("3","4")),
            ("The complete records are Alpha, Beta. Alpha has score=4 and weight=0. Beta has score=3 and weight=0","What is the sum of row ratios of score and weight across records",("3","4")),
            ("The complete records are Alpha, Beta. Alpha has score=4. Beta has score=3","Do all records satisfy the conditions",("Yes","No")),
        )
        for prefix,q,c in cases:
            with self.subTest(q=q):self.assertIsNone(infer(prefix+". "+q+"?",c))


if __name__=="__main__":unittest.main()
