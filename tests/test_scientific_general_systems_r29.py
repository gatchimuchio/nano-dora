# SPDX-License-Identifier: Apache-2.0
"""Original, synthetic scientific systems; independent of evaluation items."""
from fractions import Fraction as F
from itertools import permutations
import unittest
from nanodora.dimensional_system_r29 import find_dimensional_system_r29 as dims, _dimension_rank, _unique_targets
from nanodora.comparative_physical_r29 import find_comparative_physical_r29 as compare

D1="Dimensional system: F is force; a is acceleration; x and y have unknown dimensions; F=x*y; y=a. What are the dimensions of x?"
D2="Buckingham pi analysis: rho is density; v is speed; L is length; F is force. How many independent dimensionless groups can be formed?"
D3="Dimensional scaling: rho is density; v is speed; L is length; F is force. Find exponents (a,b,c) in F = rho^a * v^b * L^c."
D4="Dimensional analysis: rho is density; v is speed; L is length; F is force. Which expression is dimensionless?"
D5="Dimensional system: v is speed; t is time; x, y, z have unknown dimensions; x=v*t; y=z/t. What are the dimensions of x?"
D6="Dimensional system: F is force; a is acceleration; x and y have unknown dimensions; F=x*y; y=a; x+y=x. What are the dimensions of x?"
S="Compare two states under ideal dilute solution freezing point depression: A: Kf=2 K kg/mol, m=0.5 mol/kg, i=2; B: Kf=2 K kg/mol, m=1 mol/kg, i=2. "
C1=S+"Find the ratio of freezing point depression in B to A."
C2=S+"Find the relative change in freezing point depression from A to B."
C3=S+"Find the percentage change in freezing point depression from A to B."
C4=S+"Find the signed difference in freezing point depression between B and A in K."
C5=S+"Find the signed change in freezing point depression from A to B in K."
CASES=(
    (dims,D1,("mass","length","time"),"M^1"),
    (dims,D2,("1","2","3"),"1"),
    (dims,D3,("(1,2,2)","(1,1,1)","(2,1,2)"),"(1, 2, 2)"),
    (dims,D4,("F/(rho*v^2*L^2)","F/v","rho/L"),"dimensionless"),
    (dims,D5,("length","time","mass"),"L^1"),
    (dims,"Buckingham pi analysis: x is length; y is length; z is area. How many independent dimensionless groups can be formed?",("2","1","3"),"2"),
    (dims,"Dimensional scaling: v is speed; a is acceleration; t is time. Find exponents (b,c) in v = a^b * t^c.",("(1,1)","(2,1)","(1,2)"),"(1, 1)"),
    (compare,C1,("2","1","3"),2.0),
    (compare,C2,("1","2","3"),1.0),
    (compare,C3,("100%","200%","25%"),100.0),
    (compare,C4,("2 K","-2 K","3 K"),2.0),
    (compare,C5,("2 K","-2 K","3 K"),2.0),
)
class DimensionalAndComparativeSystems(unittest.TestCase):
    def test_all_operations_and_permutations(self):
        for fn,q,options,value in CASES:
            for order in permutations(range(len(options))):
                with self.subTest(q=q,order=order):
                    c=tuple(options[i] for i in order)
                    p=fn(q,c)
                    self.assertEqual(len(p),1,(q,c,p))
                    self.assertEqual(p[0][0],order.index(0))
                    self.assertEqual(p[0][2],value)
            self.assertEqual(fn(q,(*options,options[0])),())
    def test_nonunique_or_inconsistent_systems(self):
        bad=(
            D1.replace("; y=a",""),
            D6,
            D1.replace("F=x*y","F=x*w"),
            D1.replace("; F=x*y","; x is length; F=x*y"),
            D1.replace("y=a","y=a; y=x"),
            D1.replace("y=a","y=a; unrelated facts ignored"),
            D3.replace("L is length","L is length; s is length").replace("L^c","L^c * s^b"),
            D3.replace("F = rho^a * v^b * L^c","F = rho^a * v^b"),
        )
        for q in bad:
            with self.subTest(q=q):
                self.assertEqual(dims(q,("mass","length","time")),())
        self.assertEqual(dims(D4,("F/(rho*v^2*L^2)","v/v","rho/L")),())
        self.assertEqual(dims(D5.replace("dimensions of x","dimensions of y"),("length","time","mass")),())
    def test_comparison_boundaries(self):
        for q in (C1.replace("m=0.5 mol/kg","m=0.5 mol"),C1.replace("Kf=2 K kg/mol, m=1 mol/kg, i=2","m=1 mol/kg, i=2"),
                  C1.replace("m=0.5 mol/kg","m=0 mol/kg"),C1.replace("m=1 mol/kg","m=1 mol/kg, m=2 mol/kg"),
                  C1.replace("i=2. Find","i=2, pressure=1 Pa. Find"),C1.replace("B to A","C to A")):
            with self.subTest(q=q): self.assertEqual(compare(q,("2","1","3")),())
    def test_exact_elimination(self):
        self.assertEqual(_unique_targets(((1,1,4),(1,-1,2)),2),{0:(F(3),),1:(F(1),)})
        self.assertEqual(_unique_targets(((1,0,1,2),(0,1,-1,0)),3),{})
        self.assertEqual(_unique_targets(((1,0,0,2),(0,1,-1,0)),3),{0:(F(2),)})
        with self.assertRaises(ValueError):_unique_targets(((1,1,2),(2,2,6)),2)
        self.assertEqual(_dimension_rank({"x":(1,0,0,0,0,0),"y":(2,0,0,0,0,0),"z":(0,1,0,0,0,0)}),2)
if __name__=="__main__":unittest.main()
