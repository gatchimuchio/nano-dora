# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from fractions import Fraction as F
from math import pi
from mmlu_integral_geometry import (poly,partial,substitute,integrate,box_integral,
    line_integral,segment,area,divergence,curl,disk_flux,ball_sector_integral,
    rectangular_flux,infer)
from mmlu_pro_proof import find_proof,verify_proof

class GeometryIntegration(unittest.TestCase):
    def test_fundamental_operations(self):
        p=poly("3x^2*y-2xz+5","xyz")
        self.assertEqual(partial(p,"x"),poly("6xy-2z","xyz"))
        self.assertEqual(substitute(p,{"z":poly("2x","x")}),poly("3x^2*y-4x^2+5","xy"))
        self.assertEqual(integrate(p,"x",0,2),poly("8y-4z+10","yz"))

    def test_oriented_path(self):
        f=(poly("2x+y","xy"),poly("x+3","xy"))
        a,b=(F(-1),F(2)),(F(3),F(4))
        self.assertEqual(line_integral(f,segment(a,b)),F(28))
        self.assertEqual(line_integral(f,segment(b,a)),F(-28))

    def test_area_bounds(self):
        self.assertEqual(area(poly("x^2","x"),{},F(-2),F(2)),F(16,3))
        self.assertEqual(area({},poly("x^2","x"),F(-2),F(2)),F(16,3))
        with self.assertRaises(ValueError):area(poly("x","x"),{},F(-1),F(1))

    def test_volume_and_flux(self):
        field=tuple(poly(v,"xyz") for v in ("x^2","2y","3z"))
        lim={"x":(F(1),F(2)),"y":(F(-1),F(1)),"z":(F(2),F(5))}
        self.assertEqual(sum(rectangular_flux(("x^2","2y","3z"),lim)),box_integral(divergence(field),lim))
        self.assertEqual(box_integral(divergence(field),lim),48)
        self.assertAlmostEqual(ball_sector_integral({"":F(1)},2,{"x":-1}),16*pi/3)
        self.assertEqual(ball_sector_integral({"xy":F(1)},2,{"x":-1}),0)
        self.assertAlmostEqual(ball_sector_integral({"x":F(1)},2,{"x":-1}),-4*pi)

    def test_stokes_orientation(self):
        field=tuple(poly(v,"xyz") for v in ("-y","x","3z"))
        self.assertEqual(disk_flux(curl(field),poly("8-x^2-y^2","xy"),F(4)),8)
        self.assertEqual(disk_flux(curl(field),poly("8-x^2-y^2","xy"),F(9)),18)

    def test_reordered_candidates_and_proof(self):
        q="Find the area of the region between the graphs of the functions f(x) = x^2 + 2, g(x) = 2x, 0 <= x <= 2."
        c=("2","8/3","5")
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p.index,1)
        self.assertTrue(verify_proof(q,c,p))
        rotated=c[1:]+c[:1]
        self.assertEqual(find_proof(q,rotated).index,0)
        self.assertIsNone(infer(q,("8/3","2.667","9")))
        self.assertIsNone(infer(q+" Exclude the right half.",c))
        self.assertIsNone(infer(q,("2","8","10")))

    def test_rectangular_inference(self):
        q="Compute the double integral of f(x,y)=2xy over [0,2] x [1,3]"
        self.assertEqual(infer(q,("8","16","24"))[0],1)
        self.assertIsNone(infer(q.replace("[0,2]","[2,0]"),("8","16","24")))
        self.assertIsNone(infer(q.replace("2xy","2xyz"),("8","16","24")))

if __name__=="__main__":unittest.main()
