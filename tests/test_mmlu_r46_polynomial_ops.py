# SPDX-License-Identifier: Apache-2.0
"""Independent original exact algebra/calc cases."""
from pathlib import Path
import sys
import unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r46_polynomial_ops import infer,expression,Poly

S="Polynomial f(x) = 2*x^3 - 5*x + 1. "
T="Polynomial f(x) = x^2 -5*x +6. "
U="Polynomial f(x) = x^2 -5*x +6. Polynomial g(x) = x-2. "
M="Polynomial f(x,y) = 2*x^2 + x*y + y^2. "
CASES=(
(S,"value of f at x=2","7","8"),
(S,"degree of f","3","4"),
(S,"degree of f in x","3","2"),
(S,"term count of f","3","2"),
(S,"constant term of f","1","-1"),
(S,"leading coefficient of f","2","-5"),
(S,"leading monomial of f","x^3","2*x^3"),
(S,"sum of coefficients of f","-2","2"),
(S,"sum of absolute coefficients of f","8","6"),
(S,"coefficient norm squared of f","30","29"),
(S,"coefficient of x^2 in f","0","2"),
(S,"coefficient of x^3 in f","2","3"),
(S,"homogeneous part of degree 1 of f","-5*x","5*x"),
(S,"even part of f","1","2*x^3"),
(S,"odd part of f","2*x^3-5*x","2*x^3-5*x+1"),
(S,"derivative of f","6*x^2-5","6*x^2"),
(S,"second derivative of f","12*x","6*x"),
(S,"third derivative of f","12","6"),
(S,"fourth derivative of f","0","12"),
(S,"derivative of f at x=2","19","14"),
(S,"second derivative of f at x=2","24","12"),
(S,"antiderivative of f with zero integration constant","x^4/2-5*x^2/2+x","x^4-5*x^2+x"),
(S,"definite integral of f from 0 to 2","0","2"),
(S,"definite integral of f from 2 to 0","0","2"),
(S,"definite integral of f from 0 to 1","-1","1"),
(S,"taylor polynomial of order 1 of f about x=1","x-3","x+3"),
(S,"taylor coefficient of order 2 of f about x=1","6","3"),
(S,"taylor coefficient of order 3 of f about x=1","2","6"),
(S,"tangent line to f at x=1","x-3","x+3"),
(S,"normal line to f at x=1","-x-1","x-3"),
(S,"slope of tangent to f at x=1","1","-1"),
(S,"square of f","4*x^6-20*x^4+4*x^3+25*x^2-10*x+1","4*x^6+1"),
(T,"real roots of f","[2,3]","[2,4]"),
(T,"rational roots of f","{3,2}","{2,4}"),
(T,"number of real roots of f","2","1"),
(T,"number of distinct rational roots of f","2","1"),
(T,"stationary x values of f","[5/2]","[2]"),
(T,"number of stationary points of f","1","2"),
(T,"discriminant of f","1","25"),
(T,"minimum value of f","-1/4","1/4"),
(T,"minimizer of f","5/2","-5/2"),
(T,"axis of symmetry of f","5/2","2"),
(T,"vertex x coordinate of f","5/2","2"),
(T,"vertex y coordinate of f","-1/4","1/4"),
(T,"multiplicity of root 2 in f","1","2"),
(T,"multiplicity of root 1 in f","0","1"),
(T,"monic form of f","x^2-5*x+6","2*x^2-5*x+6"),
(U,"sum of f and g","x^2-4*x+4","x^2+4"),
(U,"difference of f and g","x^2-6*x+8","x^2-4*x+4"),
(U,"product of f and g","x^3-7*x^2+16*x-12","x^3+1"),
(U,"quotient of f and g","x-3","x+3"),
(U,"remainder of f and g","0","1"),
(U,"gcd of f and g","x-2","x-3"),
(U,"resultant of f and g","0","1"),
(U,"composition of f and g","x^2-9*x+20","x^2-5*x+4"),
(M,"total degree of f","2","3"),
(M,"degree of f in y","2","3"),
(M,"value of f at x=1,y=2","8","6"),
(M,"coefficient of x*y in f","1","2"),
(M,"partial derivative of f with respect to x","4*x+y","2*x+y"),
(M,"partial derivative of f with respect to y","x+2*y","2*x+y"),
(M,"mixed partial derivative of f with respect to x,y","1","2"),
(M,"mixed partial derivative of f with respect to x,y at (1,2)","1","2"),
(M,"gradient of f","[4*x+y,x+2*y]","[x+2*y,4*x+y]"),
(M,"gradient of f at (1,2)","[6,5]","[5,6]"),
(M,"laplacian of f","6","5"),
(M,"hessian trace of f at (1,2)","6","7"),
(M,"directional derivative along (3/5,4/5) of f","16*x/5+11*y/5","4*x+y"),
(M,"directional derivative along (3/5,4/5) of f at (1,2)","38/5","6"),
(M,"antiderivative of f with respect to x with zero integration constant","2*x^3/3+x^2*y/2+x*y^2","2*x^3/3+x*y"),
(M,"definite integral of f with respect to x from 0 to 1","y^2+y/2+2/3","y^2+y"),
("Polynomial f(x) = x^4-2*x^2+1. ","square free part of f","x^2-1","x^4-2*x^2+1"),
("Polynomial f(x) = x^4-2*x^2+1. ","rational roots of f","[-1,1]","[-1,0]"),
("Polynomial f(x) = x^4-2*x^2+1. ","multiplicity of root 1 in f","2","1"),
("Polynomial f(x) = x^3-6*x^2+11*x-6. ","rational roots of f","{3,1,2}","{1,2,4}"),
("Polynomial f(x) = x^3-6*x^2+11*x-6. ","discriminant of f","4","36"),
("Polynomial f(x) = 2*x^2+1. Polynomial g(x)=x-1. ","resultant of f and g","3","2"),
("Polynomial f(x)=x+1. ","cube of f","x^3+3*x^2+3*x+1","x^3+1"),
("Polynomial f(x)=x+1. ","power of f to power 4","x^4+4*x^3+6*x^2+4*x+1","x^4+1"),
("Polynomial f(x)=x^2-2. ","f an even polynomial","yes","no"),
("Polynomial f(x)=x^3-x. ","f an odd polynomial","yes","no"),
("Polynomial f(x,y)=x^2+2*x*y+y^2. ","f a homogeneous polynomial","yes","no"),
("Polynomial f(x)=3. ","f a constant polynomial","yes","no"),
("Polynomial f(x)=x^2. ","f a monic polynomial","yes","no"),
("Polynomial f(x)=0. ","f a zero polynomial","yes","no"),
("Polynomial f(x)=x^2-1. ","f a square free polynomial","yes","no"),
("Polynomial f(x)=x^2-1. ","f an odd polynomial","no","yes"),
("Polynomial f(x)=-x^2+4*x+1. ","maximum value of f","5","4"),
("Polynomial f(x)=-x^2+4*x+1. ","maximizer of f","2","-2"),
("Polynomial f(x)=0.10000000000000001*x. ","coefficient of x in f","10000000000000001/100000000000000000","1/10"),
)
class PolynomialOps(unittest.TestCase):
    def test_rejections(self):
        bad=(
            ("Polynomial f(x)=x^2-2. What are the real roots of f?",("[1,2]","[0,1]")),
            ("Polynomial f(x)=x^2-5*x+6. What are the real roots of f?",("[2,3]","[3,2]")),
            ("Polynomial f(x)=x^2-2. What is the maximum value of f?",("1","2")),
            ("Polynomial f(x)=0. What is the degree of f?",("0","-1")),
            ("Polynomial f(x)=x^-1. What is the degree of f?",("1","-1")),
            ("Polynomial f(x)=x^200. What is the degree of f?",("24","200")),
            ("Polynomial f(x)=x*y. What is the degree of f?",("2","1")),
            ("Polynomial f(x,y)=x*y. What is the derivative of f?",("x","y")),
            ("Polynomial f(x,y)=x*y. What is the directional derivative along (2,1) of f?",("2*y+x","y+x")),
            ("Polynomial f(x)=x^2-1. What is the value of f at y=1?",("0","1")),
            ("Polynomial f(x)=x^2-1. What is the derivative of f?",("2*x","x+x")),
            ("Polynomial f(x)=open(1). What is the degree of f?",("0","1")),
        )
        for q,c in bad:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
    def test_exact_algebra_identities(self):
        for a,b in ((1,2),(2,-3),(-4,5),(0,4),(F(1,2),F(2,3))):
            # independent product and integration/derivative laws.
            x=expression("x",("x",));p=x.add(Poly.constant(("x",),a));q=x.add(Poly.constant(("x",),b))
            mul=p.mul(q)
            self.assertEqual(mul.terms,{e:v for e,v in { (2,):F(1),(1,):F(a+b),(0,):F(a*b)}.items() if v})
            self.assertEqual(mul.antiderivative("x").derivative("x"),mul)
            self.assertEqual(mul.division(p),(q,Poly.constant(("x",),0)))
def attach():
    for j,(stem,question,answer,wrong) in enumerate(CASES):
        def case(self,stem=stem,question=question,answer=answer,wrong=wrong):
            prefix="Is " if " polynomial" in question and question.startswith("f ") else "What is "
            q=stem+prefix+question+"?"
            c=(answer,wrong);p=infer(q,c)
            self.assertIsNotNone(p,(q,c));self.assertEqual(p[0],0)
            self.assertEqual(infer(q,c[::-1]),(1,*p[1:]))
            self.assertIsNone(infer(q,(answer,answer)))
        setattr(PolynomialOps,"test_operation_%03d"%j,case)
attach()
if __name__=="__main__":unittest.main()
